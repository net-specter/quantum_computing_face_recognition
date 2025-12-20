import asyncio
from app.services.telegram_bot_service import TelegramBotService
from fastapi import APIRouter, HTTPException, Form, UploadFile, File, Body
from app.config.settings import settings
from pathlib import Path

router = APIRouter()

telegram_bot_service = TelegramBotService(
    supabase_url=settings.supabase_url,
    supabase_key=settings.supabase_key,
    supabase_bucket_uploads=settings.supabase_bucket_uploads,
    token=settings.telegram_bot_token,
    username=settings.telegram_bot_username
)

@router.on_event("startup")
async def startup_event():
    # load persisted users into memory (non-blocking)
    try:
        await asyncio.to_thread(telegram_bot_service.load_users_from_db)
    except Exception:
        # log but don't prevent startup
        pass

    # start the bot (non-blocking)
    telegram_bot_service.run()

@router.post("/webhook")
async def webhook(update: dict):
    telegram_bot_service.process_update(update)
    return {"ok": True}

@router.get("/getUserUsingBot")
async def get_users():
    """
    Return list of users who used the bot (in-memory).
    """
    users = telegram_bot_service.get_users()
    return {"users": users}

@router.post("/sendImageToUser")
async def send_image_to_user(
    user: str = Form(...),
    file: UploadFile | None = File(None),
):
    # validate input
    if not user:
        raise HTTPException(status_code=400, detail="username or ID is required")

    # check existence first
    if not telegram_bot_service.checkUserExist(user):
        raise HTTPException(
            status_code=404,
            detail="Username or ID not found. The user may not have started the bot yet.",
        )

    # if file provided -> send photo
    if file is not None:
        try:
            photo_bytes = await file.read()
            filename = file.filename
            content_type = file.content_type
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"failed to read uploaded file: {e}")

        ok = telegram_bot_service.send_photo_to_user(
            user,
            photo_bytes=photo_bytes,
            filename=filename,
            content_type=content_type,
        )
        if ok:
            return {"ok": True, "sent_to": user, "type": "photo"}
        raise HTTPException(status_code=500, detail="failed to send photo")

    text_to_send = "Failed to send image. No image file uploaded."
    ok = telegram_bot_service.send_message_to_username(user, text_to_send)
    if ok:
        return {"ok": True, "sent_to": user, "message": text_to_send}
    raise HTTPException(status_code=500, detail="failed to send message")

@router.post("/save_telegram_image")
async def save_telegram_image(file: UploadFile = File(...)):
    try:
        # run possible blocking API call in a thread to avoid blocking event loop
        result = await asyncio.to_thread(telegram_bot_service.save_telegram_image, file)
        return {"saved": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/save_image_telegram")
async def save_image_telegram(
    images: list[UploadFile] = File(...),
    username: str = Form(...),
    userID: str = Form(...),
):
    """
    Upload one or more images (multipart/form-data) and store them in Supabase bucket.
    Requires both username and userID to match the same tracked user.
    """
    if not images or len(images) == 0:
        raise HTTPException(status_code=400, detail="No files uploaded")

    # Validate that username + userID refer to the same user
    try:
        user_record = await asyncio.to_thread(telegram_bot_service.find_user_by_username_and_userid, username, userID)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"failed to validate user: {e}")

    if not user_record:
        raise HTTPException(status_code=404, detail="User not found or username/userID do not match")

    try:
        # run blocking upload in a thread
        result = await asyncio.to_thread(telegram_bot_service.save_image_telegram, images, username, userID)
        if isinstance(result, dict) and result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])
        return {"uploaded": result.get("uploaded") if isinstance(result, dict) else result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/get_telegram_images")
async def get_telegram_images(username: str = Form(...),
    userID: str = Form(...)):

    if not username or not userID:
        raise HTTPException(status_code=400, detail="username and userID are required")

    try:
        result = await asyncio.to_thread(telegram_bot_service.checkUserShowImage, username, userID)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if isinstance(result, dict) and result.get("error"):
        # map known cases to 404
        if "No images found" in result.get("error") or "No downloadable images" in result.get("error"):
            raise HTTPException(status_code=404, detail=result.get("error"))
        raise HTTPException(status_code=500, detail=result.get("error"))

    return result
