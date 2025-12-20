import os
import torch
import torch.nn as nn
import pennylane as qml
import joblib
import numpy as np
from deepface import DeepFace
import base64

# =========================================================
# CONFIGURATION
# =========================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.abspath(os.path.join(SCRIPT_DIR, "../quantum"))
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

N_QUBITS = 8
N_LAYERS = 4
MODEL_NAME = "Facenet512"

# =========================================================
# QUANTUM MODEL DEFINITION
# =========================================================
dev = qml.device("lightning.qubit", wires=N_QUBITS)

@qml.qnode(dev, interface="torch", diff_method="adjoint")
def paper_quantum_net(inputs, weights):
    for i in range(N_LAYERS):
        qml.AngleEmbedding(inputs[:, :4], wires=range(0, 4), rotation="Y")
        qml.AngleEmbedding(inputs[:, 4:], wires=range(4, 8), rotation="X")
        qml.StronglyEntanglingLayers(weights[i:i+1], wires=range(N_QUBITS))
    return [qml.expval(qml.PauliZ(i)) for i in range(N_QUBITS)]

class PaperHybridClassifier(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        q_weight_shapes = {"weights": (N_LAYERS, N_QUBITS, 3)}
        self.quantum = qml.qnn.TorchLayer(paper_quantum_net, q_weight_shapes)
        self.classifier = nn.Sequential(
            nn.Linear(N_QUBITS, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes)
        )
    def forward(self, x):
        return self.classifier(self.quantum(x))

# =========================================================
# PREDICTION FUNCTION
# =========================================================
def predict_paper_style(img_path):
    result = {"status": "error", "message": "", "prediction": None, "confidence": None}
    with open(img_path, "rb") as f:
            face_base64 = base64.b64encode(f.read()).decode("utf-8")

    # 1️⃣ Check image exists
    if not os.path.exists(img_path):
        result["message"] = f"File not found: {img_path}"
        return result

    # 2️⃣ Load Assets
    try:
        std_scaler = joblib.load(os.path.join(OUTPUT_PATH, 'standardizer.pkl'))
        pca_model = joblib.load(os.path.join(OUTPUT_PATH, 'pca_model.pkl'))
        ica_model = joblib.load(os.path.join(OUTPUT_PATH, 'ica_model.pkl'))
        q_scaler = joblib.load(os.path.join(OUTPUT_PATH, 'quantum_scaler.pkl'))
        le = joblib.load(os.path.join(OUTPUT_PATH, 'label_encoder.pkl'))
        labels_to_names = joblib.load(os.path.join(OUTPUT_PATH, 'labels_to_names.pkl'))
    except Exception as e:
        result["message"] = f"Asset loading error: {e}"
        return result

    # 3️⃣ Load model
    try:
        model = PaperHybridClassifier(len(le.classes_)).to(DEVICE)
        model.load_state_dict(torch.load(os.path.join(OUTPUT_PATH, 'hybrid_qml_model.pth'), map_location=DEVICE))
        model.eval()
    except Exception as e:
        result["message"] = f"Model loading error: {e}"
        return result

    # 4️⃣ Extract embedding and predict
    try:
        objs = DeepFace.represent(img_path=img_path, model_name=MODEL_NAME, detector_backend="opencv")
        emb = np.array(objs[0]["embedding"]).reshape(1, -1)

        # Standardize + PCA + ICA
        emb_std = std_scaler.transform(emb)
        feat_pca = pca_model.transform(emb_std)
        feat_ica = ica_model.transform(emb_std)
        feat_combined = np.hstack((feat_pca, feat_ica))
        feat_q = q_scaler.transform(feat_combined)

        with open(img_path, "rb") as f:
            face_base64 = base64.b64encode(f.read()).decode("utf-8")
        
        # Quantum inference
        with torch.no_grad():
            output = model(torch.Tensor(feat_q).to(DEVICE))
            probs = torch.nn.functional.softmax(output, dim=1)
            conf, pred = torch.max(probs, 1)

        # Map back to name
        label_idx = pred.item()
        original_id = le.inverse_transform([label_idx])[0]
        name = labels_to_names[original_id]

        result["status"] = "success"
        result["prediction"] = name if conf.item() > 0.50 else f"Unknown (Closest Match: {name})"
        result["confidence"] = float(conf.item())
        result["message"] = "Prediction successful"
        result["image"] = face_base64

        return result

    except Exception as e:
        # result["message"] = f"Prediction error: {e}"
        result["prediction"] = f"No Face detected"
        result["message"] = "No face detected"
        result["image"] = face_base64
        return result
