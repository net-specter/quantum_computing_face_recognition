from fastapi.params import Form
from app.services.trendingImageGeneratorService import TrendingImageGeneratorService
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.config.settings import settings
import asyncio

router = APIRouter()

# create service with API key from settings
service = TrendingImageGeneratorService(api_key=getattr(settings, "google_api_key", "generative_model"))

@router.post("/generate-trending-image")
async def generate_trending_image(prompt: str = Form(...), file: UploadFile = File(...)):
    try:
        # run possible blocking API call in a thread to avoid blocking event loop
        result = await asyncio.to_thread(service.generateImage, prompt, file)
        return {"generated": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))