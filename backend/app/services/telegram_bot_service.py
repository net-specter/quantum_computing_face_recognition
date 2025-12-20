import uuid
import threading
import logging
import asyncio
from typing import List
from fastapi import UploadFile
import requests
import io
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
from datetime import datetime
from supabase import create_client, Client
import mimetypes
import base64

logger = logging.getLogger(__name__)

class TelegramBotService:
    def __init__(self, token: str, username: str, supabase_url: str, supabase_key: str, supabase_bucket_uploads: str):
        self.token = token
        self.username = username
        self.supabase_url = supabase_url
        self.supabase_key = supabase_key
        self.supabase_bucket_uploads = supabase_bucket_uploads
        self.supabase_client: Client = create_client(self.supabase_url, self.supabase_key)
        
        self.app = ApplicationBuilder().token(self.token).build()
        # register handlers
        self.app.add_handler(CommandHandler("start", self.start))
        # add help command handler
        self.app.add_handler(CommandHandler("help", self.help))
        # add image command and incoming-image handler
        self.app.add_handler(CommandHandler("image", self.image_command))
        # add done command to finish multi-image upload session
        self.app.add_handler(CommandHandler("done", self.image_done))
        self.app.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, self._handle_incoming_image))
        self._thread: threading.Thread | None = None

        # new: pending chats awaiting image after /image
        self._pending_image_chats: set[int] = set()
        # count images received per pending chat
        self._pending_image_counts: dict[int, int] = {}

        # new: thread-safe in-memory user store
        self._users_lock = threading.Lock()
        self._users: list[dict] = []

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        # gather user info safely
        user = update.effective_user
        if not user:
            # Fallback simple reply
            try:
                if update.message:
                    await update.message.reply_text("Hi! I'm your AI assistant. Ask me anything!")
            except Exception:
                logger.exception("Failed to send fallback start reply")
            return

        # gather user info
        username = getattr(user, "username", None)
        first_name = getattr(user, "first_name", None)
        last_name = getattr(user, "last_name", None)
        user_id = getattr(user, "id", None)
        lang = getattr(user, "language_code", None)

        # build reply
        parts = ["Hi! I'm your AI assistant. Ask me anything!"]
        info_parts = []
        if username:
            info_parts.append(f"@{username}")
        if first_name or last_name:
            name = " ".join(p for p in (first_name, last_name) if p)
            info_parts.append(name)
        if user_id is not None:
            info_parts.append(f"id:{user_id}")
        if lang:
            info_parts.append(f"lang:{lang}")

        if info_parts:
            parts.append("You're logged in as: " + ", ".join(info_parts))

        reply = "\n".join(parts)

        try:
            if update.message:
                await update.message.reply_text(reply)
            else:
                chat = getattr(update, "effective_chat", None)
                if chat and getattr(chat, "id", None):
                    self.autoBackupUsers(user_id)
                    await context.bot.send_message(chat_id=chat.id, text=reply)
        except Exception as e:
            logger.exception("Failed to send start reply: %s", e)

        # record user in thread-safe store
        try:
            user_record = {
                "id": user_id,
                "username": username,
                "name": " ".join(p for p in (first_name, last_name) if p),
                "language": lang,
                "first_seen": datetime.utcnow().isoformat() + "Z",
            }
            with self._users_lock:
                # replace existing record for same id or append
                existing = next((u for u in self._users if u.get("id") == user_id), None)
                if existing:
                    existing.update(user_record)
                else:
                    self._users.append(user_record)
        except Exception:
            logger.exception("Failed to record user info")

        # --- CHANGED: schedule autoBackupUsers after saving user (non-blocking) ---
        try:
            # run blocking DB/network backup in a thread so this handler stays responsive
            if user_id is not None:
                asyncio.create_task(asyncio.to_thread(self.autoBackupUsers, user_id))
        except Exception:
            logger.exception("Failed to schedule autoBackupUsers")

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Reply with a short help message listing available commands.
        """
        help_text = (
            "Available bot commands:\n"
            "/start - See your information\n"
            "/image - Send an image to database (you can send multiple). After sending all images, use /done\n"
            "/done - Finish the upload session and get a summary\n"
            "/help - Show this help message\n\n"
            "Notes:\n"
            "- Use /start to register your chat with the bot so the web UI can send images to you.\n"
            "- Provide your Telegram username (with or without @) and numeric ID in the web UI when exporting images.\n"
        )
        try:
            if update.message:
                await update.message.reply_text(help_text)
            else:
                chat = getattr(update, "effective_chat", None)
                if chat and getattr(chat, "id", None):
                    await context.bot.send_message(chat_id=chat.id, text=help_text)
        except Exception:
            logger.exception("Failed to send help reply")

    def get_users(self) -> list:
        """Return a shallow copy of tracked users."""
        with self._users_lock:
            return list(self._users)

    def autoBackupUsers(self, userID: str | None = None) -> dict:
        """
        Save tracked users to Supabase table 'telegram_backup'.
        If userID is provided, only attempt to back up that user.
        Only inserts users whose chat_id is not already present in the table.
        """
        # take a snapshot of current users
        with self._users_lock:
            users_copy = list(self._users)

        if not users_copy:
            return {"message": "No users to back up."}

        # optionally filter to single user
        if userID is not None:
            users_copy = [u for u in users_copy if str(u.get("id")) == str(userID)]
            if not users_copy:
                return {"message": f"No matching user with id {userID} to back up."}

        try:
            # fetch existing chat_ids from DB
            res = self.supabase_client.table("telegram_backup").select("chat_id").execute()
            # handle different client return shapes
            existing_rows = getattr(res, "data", None) if hasattr(res, "data") else (res.get("data") if isinstance(res, dict) else None)
            if existing_rows is None:
                # if no data returned, treat as empty set
                existing_chat_ids = set()
            else:
                existing_chat_ids = {int(r.get("chat_id")) for r in existing_rows if r.get("chat_id") is not None}

            # prepare rows that are not already in DB
            rows_to_insert = []
            for u in users_copy:
                chat_id = u.get("id")
                if chat_id is None:
                    # skip users without id
                    continue
                if int(chat_id) in existing_chat_ids:
                    # already stored
                    continue

                # derive name parts from stored "name" if available
                full_name = u.get("name") or ""
                parts = [p for p in full_name.split(" ") if p]
                first_name = parts[0] if parts else ""
                last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

                row = {
                    "username": u.get("username"),
                    "first_name": first_name or "",
                    "last_name": last_name or "",
                    "language_code": u.get("language"),
                    "is_bot": False,
                    "chat_id": int(chat_id),
                    "first_seen": u.get("first_seen") or datetime.utcnow().isoformat() + "Z",
                }
                rows_to_insert.append(row)

            if not rows_to_insert:
                return {"message": "No new users to back up."}

            # insert new rows
            insert = self.supabase_client.table("telegram_backup").insert(rows_to_insert).execute()

            # Check insert result and errors
            insert_data = getattr(insert, "data", None) if hasattr(insert, "data") else (insert.get("data") if isinstance(insert, dict) else None)
            insert_error = getattr(insert, "error", None) if hasattr(insert, "error") else (insert.get("error") if isinstance(insert, dict) else None)

            if insert_error:
                logger.error("Supabase insert error: %s", insert_error)
                return {"error": str(insert_error)}

            return {"inserted": len(insert_data) if insert_data else len(rows_to_insert)}
        except Exception as e:
            logger.exception("Failed to back up users: %s", e)
            return {"error": str(e)}
    
    def send_message_to_username(self, username: str, text: str = "Hello Test") -> bool:
        """
        Find tracked user by username or id (accepts with or without '@') and send text via Telegram Bot API.
        Returns True on success, False otherwise.
        """
        if not username:
            return False
        target = username.lstrip("@").lower()
        with self._users_lock:
            user = next(
                (u for u in self._users if u.get("username") and u.get("username").lower() == target),
                None,
            )
        if not user:
            # no such tracked user
            return False
        chat_id = user.get("id")
        if not chat_id:
            return False
        try:
            url = f"https://api.telegram.org/bot{self.token}/sendMessage"
            payload = {"chat_id": chat_id, "text": text}
            resp = requests.post(url, json=payload, timeout=10)
            if resp.ok:
                return True
            else:
                logger.warning("Telegram API returned non-ok: %s %s", resp.status_code, resp.text)
                return False
        except Exception:
            logger.exception("Failed to send message to %s", username)
            return False

    def send_photo_to_user(
        self,
        user: str,
        photo_path: str | Path | None = None,
        photo_bytes: bytes | None = None,
        filename: str | None = None,
        content_type: str | None = None,
        caption: str | None = None,
    ) -> bool:
        if not user:
            return False

        u = user.strip()
        target_user = None
        # find the user record according to rules
        with self._users_lock:
            if u.startswith("@"):
                target = u.lstrip("@").lower()
                target_user = next(
                    (usr for usr in self._users if usr.get("username") and usr.get("username").lstrip("@").lower() == target),
                    None,
                )
            elif u.isdigit():
                target_user = next(
                    (usr for usr in self._users if usr.get("id") is not None and str(usr.get("id")) == u),
                    None,
                )
            else:
                # try username first
                target = u.lower()
                target_user = next(
                    (usr for usr in self._users if usr.get("username") and usr.get("username").lstrip("@").lower() == target),
                    None,
                )
                # fallback to id match
                if not target_user:
                    target_user = next(
                        (usr for usr in self._users if usr.get("id") is not None and str(usr.get("id")) == u),
                        None,
                    )

        if not target_user:
            return False

        chat_id = target_user.get("id")
        if not chat_id:
            return False

        try:
            url = f"https://api.telegram.org/bot{self.token}/sendPhoto"
            files = {}
            data = {"chat_id": chat_id}
            if caption:
                data["caption"] = caption

            # prefer bytes (from UploadFile) if provided
            if photo_bytes is not None:
                name = filename or "image.jpg"
                mtype = content_type or "image/jpeg"
                files["photo"] = (name, io.BytesIO(photo_bytes), mtype)
            elif photo_path is not None:
                p = Path(photo_path)
                if not p.exists():
                    logger.warning("Photo path not found: %s", photo_path)
                    return False
                files["photo"] = (p.name, p.open("rb"), "image/jpeg")
            else:
                logger.warning("No photo provided to send_photo_to_user")
                return False

            resp = requests.post(url, data=data, files=files, timeout=15)

            # close file handle if opened
            if "photo" in files and hasattr(files["photo"][1], "close"):
                try:
                    files["photo"][1].close()
                except Exception:
                    pass

            if resp.ok:
                return True

            logger.warning("Telegram sendPhoto failed: %s %s", resp.status_code, resp.text)
            return False
        except Exception:
            logger.exception("Failed to send photo to %s", user)
            return False
    
    def checkUserExist(self, user: str) -> bool:
        if not user:
            return False

        u = user.strip()
        # normalize username for comparisons
        target = u.lstrip("@").lower()

        # in-memory checks (fast)
        with self._users_lock:
            # starts with @ -> check username only
            if u.startswith("@"):
                if any((usr.get("username") and usr.get("username").lstrip("@").lower() == target) for usr in self._users):
                    return True
            # all digits -> check id
            if u.isdigit():
                if any(str(usr.get("id")) == u for usr in self._users if usr.get("id") is not None):
                    return True
            # fallback: check username without @ (case-insensitive)
            if any((usr.get("username") and usr.get("username").lstrip("@").lower() == target) for usr in self._users):
                return True

        # fallback to DB (Supabase) if not found in memory
        try:
            # username search
            if u.startswith("@") or not u.isdigit():
                # try username match (without @)
                clean = target
                res = self.supabase_client.table("telegram_backup").select("chat_id").eq("username", clean).limit(1).execute()
                rows = getattr(res, "data", None) if hasattr(res, "data") else (res.get("data") if isinstance(res, dict) else None)
                if rows and len(rows):
                    return True

            # id search (digits)
            if u.isdigit():
                res = self.supabase_client.table("telegram_backup").select("chat_id").eq("chat_id", int(u)).limit(1).execute()
                rows = getattr(res, "data", None) if hasattr(res, "data") else (res.get("data") if isinstance(res, dict) else None)
                if rows and len(rows):
                    return True
        except Exception:
            # On DB errors, do not crash; treat as not found
            logger.exception("DB fallback checkUserExist failed for %s", user)

        return False

    def run(self):
        # avoid starting multiple threads
        if self._thread and self._thread.is_alive():
            return

        def _run_polling():
            try:
                self.app.run_polling()
            except asyncio.CancelledError:
                logger.info("Telegram polling cancelled.")
            except KeyboardInterrupt:
                logger.info("Telegram polling interrupted.")
            except Exception as e:
                logger.exception("Telegram polling failed: %s", e)
            finally:
                # best-effort shutdown
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.app.stop())
                    loop.run_until_complete(self.app.shutdown())
                    loop.close()
                except Exception:
                    pass

        self._thread = threading.Thread(target=_run_polling, daemon=True)
        self._thread.start()

    def process_update(self, update: dict):
        logger.debug("Received webhook update: %s", update)
        return None

    def save_image_telegram(self, images: List[UploadFile], username: str, userID: str) -> dict:
        uploaded_objects = []
        try:
            for img in images:
                imageUploadID = uuid.uuid4()
                orig_suffix = Path(getattr(img, "filename", "") or "").suffix
                ext = orig_suffix if orig_suffix else ".jpg"
                object_name = f"{imageUploadID}{ext}"
                try:
                    img.file.seek(0)
                except Exception:
                    pass
                try:
                    content = img.file.read()
                except Exception as e:
                    logger.exception("Failed to read uploaded image bytes: %s", e)
                    return {"error": f"Failed to read uploaded image: {e}"}
                try:
                    clean_username = username.lstrip("@")
                    data = {
                        "image_path": f"{object_name}",
                        "image_name": img.filename,
                        "username": clean_username,
                        "userID": userID,
                    }
                    insert = self.supabase_client.table("telegram_image").insert(data).execute()
                    if not insert.data:
                        raise Exception("Database insert failed")
                    res = self.supabase_client.storage.from_(self.supabase_bucket_uploads).upload(
                        object_name,
                        content
                    )
                except Exception as e:
                    logger.exception("Supabase upload exception: %s", e)
                    return {"error": f"Supabase upload failed: {e}"}
                if isinstance(res, dict) and res.get("error"):
                    logger.error("Supabase upload error: %s", res["error"])
                    return {"error": f"Failed to upload to storage: {res['error']}"}
                uploaded_objects.append(object_name)

            return {"uploaded": uploaded_objects}
        except Exception as e:
            logger.exception("Failed to save/upload images: %s", e)
            return {"error": str(e)}

    def checkUserShowImage(self, username: str, userID: str) -> dict:
        """
        Return all images uploaded by the given username and userID as base64 data-URLs.
        Returns {"images": [dataUrl, ...]} on success or {"error": "..."} on failure.
        """
        clean_username = username.lstrip("@").strip()
        try:
            # Query rows matching username and userID
            q = self.supabase_client.table("telegram_image").select("image_path").eq("username", clean_username).eq("userID", str(userID)).execute()
            rows = getattr(q, "data", None) if hasattr(q, "data") else (q.get("data") if isinstance(q, dict) else None)

            if not rows:
                return {"error": "No images found for user"}

            result_images = []
            for row in rows:
                object_path = row.get("image_path")
                if not object_path:
                    continue
                try:
                    # download object from storage
                    download_res = self.supabase_client.storage.from_(self.supabase_bucket_uploads).download(object_path)
                    # download_res might be bytes, a file-like, or a response-like object
                    img_bytes = None
                    if download_res is None:
                        continue
                    # file-like
                    if hasattr(download_res, "read"):
                        try:
                            download_res.seek(0)
                        except Exception:
                            pass
                        img_bytes = download_res.read()
                    # bytes
                    elif isinstance(download_res, (bytes, bytearray)):
                        img_bytes = bytes(download_res)
                    # supabase client may return dict with "arrayBuffer" or similar - try common keys
                    elif isinstance(download_res, dict) and download_res.get("data") and isinstance(download_res.get("data"), (bytes, bytearray)):
                        img_bytes = bytes(download_res.get("data"))
                    else:
                        # last-resort: try to cast to bytes
                        try:
                            img_bytes = bytes(download_res)
                        except Exception:
                            continue

                    if not img_bytes:
                        continue

                    # Build data URL
                    mime = mimetypes.guess_type(object_path)[0] or "application/octet-stream"
                    b64 = base64.b64encode(img_bytes).decode("utf-8")
                    data_url = f"data:{mime};base64,{b64}"
                    result_images.append(data_url)
                except Exception as e:
                    logger.exception("Failed to download or encode image %s: %s", object_path, e)
                    # continue to next image rather than failing everything
                    continue

            if not result_images:
                return {"error": "No downloadable images found for user"}

            return {"images": result_images}
        except Exception as e:
            logger.exception("Failed to check user images: %s", e)
            return {"error": str(e)}

    # new: load users persisted in Supabase into in-memory store
    def load_users_from_db(self) -> dict:
        """
        Load users from the 'telegram_backup' table into the in-memory store.
        Returns {"loaded": n} or {"error": "..."}.
        """
        try:
            res = self.supabase_client.table("telegram_backup").select("*").execute()
            rows = getattr(res, "data", None) if hasattr(res, "data") else (res.get("data") if isinstance(res, dict) else None)
            if not rows:
                return {"loaded": 0}

            loaded = []
            for r in rows:
                try:
                    chat_id = r.get("chat_id")
                    username = r.get("username")
                    first = r.get("first_name") or ""
                    last = r.get("last_name") or ""
                    language = r.get("language_code")
                    first_seen = r.get("first_seen") or (r.get("created_at") or None)
                    loaded.append({
                        "id": int(chat_id) if chat_id is not None else None,
                        "username": username,
                        "name": (first + " " + last).strip(),
                        "language": language,
                        "first_seen": first_seen,
                    })
                except Exception:
                    continue

            with self._users_lock:
                self._users = loaded
            return {"loaded": len(loaded)}
        except Exception as e:
            logger.exception("Failed to load users from DB: %s", e)
            return {"error": str(e)}

    def find_user_by_username_and_userid(self, username: str, userID: str) -> dict | None:
        """
        Return the user record if a user exists with BOTH username (case-insensitive, without @)
        and chat_id == userID. Search in-memory first, then fall back to 'telegram_backup' table.
        Returns the user dict or None.
        """
        if not username or not userID:
            return None

        clean_username = username.lstrip("@").lower()
        try:
            uid_int = int(userID)
        except Exception:
            # not an integer id -> no match by id
            uid_int = None

        # check in-memory
        with self._users_lock:
            for usr in self._users:
                u_name = (usr.get("username") or "")
                if u_name.lstrip("@").lower() == clean_username and uid_int is not None and usr.get("id") is not None and int(usr.get("id")) == uid_int:
                    return usr

        # fallback to DB: try to find matching row
        try:
            # prefer searching by both fields if possible
            if uid_int is not None:
                res = self.supabase_client.table("telegram_backup").select("*").eq("username", clean_username).eq("chat_id", uid_int).limit(1).execute()
            else:
                res = self.supabase_client.table("telegram_backup").select("*").eq("username", clean_username).limit(1).execute()
            rows = getattr(res, "data", None) if hasattr(res, "data") else (res.get("data") if isinstance(res, dict) else None)
            if rows and len(rows) > 0:
                r = rows[0]
                # normalize into internal user shape
                user_record = {
                    "id": int(r.get("chat_id")) if r.get("chat_id") is not None else None,
                    "username": r.get("username"),
                    "name": " ".join(p for p in ((r.get("first_name") or ""), (r.get("last_name") or "")) if p).strip(),
                    "language": r.get("language_code"),
                    "first_seen": r.get("first_seen") or r.get("created_at"),
                }
                # Optionally add to in-memory store for faster future lookups
                try:
                    with self._users_lock:
                        existing = next((u for u in self._users if u.get("id") == user_record["id"]), None)
                        if existing:
                            existing.update(user_record)
                        else:
                            self._users.append(user_record)
                except Exception:
                    pass
                return user_record
        except Exception:
            logger.exception("DB lookup failed in find_user_by_username_and_userid for %s %s", username, userID)

        return None

    async def image_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Prompt user to send an image to be saved."""
        try:
            chat = update.effective_chat
            if not chat:
                return
            # mark chat as pending and reset count
            self._pending_image_chats.add(chat.id)
            self._pending_image_counts[chat.id] = 0
            await context.bot.send_message(
                chat_id=chat.id,
                text="Please send the image(s) you want to store. You can send multiple images. When finished send /done."
            )
        except Exception:
            logger.exception("Failed to handle /image command")

    async def _handle_incoming_image(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Handle incoming photo or image document when the chat is pending (user used /image).
        Downloads file bytes, wraps into a simple UploadFile-like object and calls save_image_telegram.
        """
        chat = update.effective_chat
        if not chat:
            return

        # only process if this chat is waiting for an image
        if chat.id not in self._pending_image_chats:
            return

        user = update.effective_user
        username = getattr(user, "username", "") or ""
        user_id = getattr(user, "id", None)
        if user_id is None:
            try:
                await context.bot.send_message(chat_id=chat.id, text="Unable to determine your user ID.")
            except Exception:
                pass
            # do not leave pending state here; user may try again, but remove pending to avoid stuck sessions
            self._pending_image_chats.discard(chat.id)
            self._pending_image_counts.pop(chat.id, None)
            return

        try:
            # pick a file_id from photo or document
            file_id = None
            filename = "telegram_image.jpg"
            if update.message and update.message.photo:
                file_id = update.message.photo[-1].file_id
            elif update.message and update.message.document and (update.message.document.mime_type or "").startswith("image"):
                file_id = update.message.document.file_id
                filename = update.message.document.file_name or filename

            if not file_id:
                await context.bot.send_message(chat_id=chat.id, text="Please send a valid image file.")
                # keep pending so user can resend
                return

            # download bytes
            file_obj = await context.bot.get_file(file_id)
            file_bytes = await file_obj.download_as_bytearray()

            # minimal UploadFile-like wrapper
            class SimpleUpload:
                def __init__(self, name: str, data: bytes):
                    self.filename = name
                    self.file = io.BytesIO(data)

            simple = SimpleUpload(filename, bytes(file_bytes))

            # call save_image_telegram in background thread
            result = await asyncio.to_thread(self.save_image_telegram, [simple], username or "", str(user_id))

            # reply to user
            if isinstance(result, dict) and result.get("error"):
                await context.bot.send_message(chat_id=chat.id, text=f"❌ Upload failed: {result['error']}")
            else:
                # increment count and acknowledge; keep pending to allow more images
                self._pending_image_counts[chat.id] = self._pending_image_counts.get(chat.id, 0) + 1
                await context.bot.send_message(chat_id=chat.id, text=f"✅ Image received and stored. (Total so far: {self._pending_image_counts[chat.id]})")
        except Exception as e:
            logger.exception("Failed to process incoming image: %s", e)
            try:
                await context.bot.send_message(chat_id=chat.id, text="❌ Failed to upload image. Please try again.")
            except Exception:
                pass
        # do not clear pending here; user will call /done when finished

    async def image_done(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Finish an image upload session started by /image and return a summary."""
        try:
            chat = update.effective_chat
            if not chat:
                return
            if chat.id not in self._pending_image_chats:
                await context.bot.send_message(chat_id=chat.id, text="No active upload session. Use /image to start.")
                return
            count = self._pending_image_counts.get(chat.id, 0)
            # clear pending state
            self._pending_image_chats.discard(chat.id)
            self._pending_image_counts.pop(chat.id, None)
            await context.bot.send_message(chat_id=chat.id, text=f"Upload session finished. {count} image(s) stored. ✅")
        except Exception:
            logger.exception("Failed to handle /done command")