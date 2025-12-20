import torch
import torch.nn as nn
import cv2
import joblib
import os
import numpy as np
import warnings
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1
import base64
import io

# 1️⃣ Silence warnings
warnings.filterwarnings("ignore")

# =========================================================
# 2️⃣ Configuration
# =========================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.abspath(os.path.join(SCRIPT_DIR, "../models"))
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# =========================================================
# 3️⃣ Model Definition
# =========================================================
class FaceClassifier(nn.Module):
    def __init__(self, num_classes):
        super(FaceClassifier, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes)
        )
    def forward(self, x):
        return self.net(x)

# =========================================================
# 4️⃣ Prediction Function
# =========================================================
def predict_with_accuracy(img_path):
    """
    Predict face identity and return JSON-like dict
    """
    result = {"status": "error", "message": "", "prediction": None, "confidence": None}

    # 1️⃣ Check if image exists
    if not os.path.exists(img_path):
        result["message"] = f"File not found: {img_path}"
        return result
    
    with open(img_path, "rb") as f:
            face_base64 = base64.b64encode(f.read()).decode("utf-8")

    # 2️⃣ Load assets
    try:
        le = joblib.load(os.path.join(OUTPUT_PATH, 'label_encoder.pkl'))
        labels_to_names = joblib.load(os.path.join(OUTPUT_PATH, 'labels_to_names.pkl'))
        scaler = joblib.load(os.path.join(OUTPUT_PATH, 'scaler.pkl'))
        
        metrics_path = os.path.join(OUTPUT_PATH, 'metrics.pkl')
        if os.path.exists(metrics_path):
            metrics = joblib.load(metrics_path)
            model_accuracy = f"{metrics['best_acc']:.2f}%"
        else:
            model_accuracy = None

    except Exception as e:
        result["message"] = f"Error loading training files: {e}"
        return result

    # 3️⃣ Initialize model
    try:
        num_classes = len(le.classes_)
        model = FaceClassifier(num_classes).to(DEVICE)
        model.load_state_dict(torch.load(
            os.path.join(OUTPUT_PATH, 'face_model.pth'),
            map_location=DEVICE
        ))
        model.eval()
    except Exception as e:
        result["message"] = f"Error loading model: {e}"
        return result

    # 4️⃣ Initialize extractors
    try:
        mtcnn = MTCNN(device=DEVICE)
        resnet = InceptionResnetV1(pretrained='vggface2').eval().to(DEVICE)
    except Exception as e:
        result["message"] = f"Error initializing extractors: {e}"
        return result

    # 5️⃣ Process image
    try:
        img = cv2.imread(img_path)
        if img is None:
            result["message"] = "Cannot read image file"
            return result

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        face = mtcnn(Image.fromarray(img_rgb))

        if face is None:
            result["message"] = "No face detected"
            return result
        
        # Convert preprocessed face to base64
        face_img = face.cpu().numpy().transpose(1,2,0)  # CHW -> HWC
        face_img = (face_img * 255).astype(np.uint8)
        pil_face = Image.fromarray(face_img)
        buffered = io.BytesIO()
        pil_face.save(buffered, format="PNG")
        face_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

        with torch.no_grad():
            face = face.unsqueeze(0).to(DEVICE)
            embedding = resnet(face).cpu().numpy()
            embedding_scaled = scaler.transform(embedding)
            
            output = model(torch.Tensor(embedding_scaled).to(DEVICE))
            probs = torch.nn.functional.softmax(output, dim=1)
            conf, pred = torch.max(probs, 1)
            
            label_id = le.inverse_transform([pred.item()])[0]
            name = labels_to_names[label_id]

            result["status"] = "success"
            result["prediction"] = name if conf.item() > 0.85 else f"Unknown (Closest Match: {name})"
            result["confidence"] = float(conf.item())
            result["message"] = "Prediction successful"
            result["image"] = face_base64
            # result["model_accuracy"] = model_accuracy

            return result

    except Exception as e:
        result["prediction"] = f"No Face detected"
        result["message"] = f"Prediction error: {e}"
        result["image"] = face_base64
        return result
