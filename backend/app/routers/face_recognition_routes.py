from fastapi import APIRouter, UploadFile, File
from app.services.quantum_services import predict_paper_style
from app.services.ml_services import predict_with_accuracy
import tempfile

router = APIRouter(prefix="/recognition", tags=["Recognition"])

@router.post("/fetch_recognition")
async def fetch_recognition_endpoint(file: UploadFile = File(...)):
    # Save the uploaded file to a temporary location
    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
        temp_file.write(await file.read())
        temp_file_path = temp_file.name

    # Run quantum service
    quantum_result = predict_paper_style(temp_file_path)

    # Run ML service
    ml_result = predict_with_accuracy(temp_file_path)

    return {"quantum_result": quantum_result, "ml_result": ml_result}
