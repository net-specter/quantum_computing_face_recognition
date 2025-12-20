import base64
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import cv2
import numpy as np
from app.services.pose_service import PoseService
from app.services.face_service import FaceService
from app.services.hand_service import HandService
from app.utils.json_utils import clean_json
from app.models.keypoints import KeypointsResponse

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        pose_service = PoseService()
        face_service = FaceService()
        hand_service = HandService()

        while True:
            # Receive text data (base64 string)
            data_url = await ws.receive_text()
            try:
                # Decode the base64 string
                header, encoded = data_url.split(",", 1)
                np_arr = np.frombuffer(base64.b64decode(encoded), np.uint8)
                frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
                if frame is None:
                    print("⚠️ Frame decode failed")
                    await ws.send_json({"error": "Frame decode failed"})
                    continue

                # Convert to RGB
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Run Mediapipe inference
                pose_results = pose_service.process(rgb)
                face_results = face_service.process(rgb)
                hand_results = hand_service.process(rgb)

                pose_kp = pose_service.extract_keypoints(pose_results)
                face_kp = face_service.extract_keypoints(face_results)
                finger_kp = hand_service.extract_keypoints(hand_results)

                # Collect keypoints
                response = KeypointsResponse(
                    pose=pose_kp,
                    face=face_kp,
                    finger=finger_kp,
                )

                # Send results as JSON
                await ws.send_json(clean_json(response.dict()))
            except Exception as e:
                print("❌ Inner error:", e)
                await ws.send_json({"error": str(e)})

    except WebSocketDisconnect:
        print("🔌 Client disconnected")
    except Exception as e:
        print("❌ Error:", e)
        try:
            await ws.send_json({"error": str(e)})
        except:
            pass
    finally:
        await ws.close()
