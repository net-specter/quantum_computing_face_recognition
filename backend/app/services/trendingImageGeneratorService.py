import base64
from fastapi import UploadFile
from google import genai
from google.genai import types
from typing import Optional
from PIL import Image
from io import BytesIO


class TrendingImageGeneratorService:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = "gemini-2.5-flash-image"):
        self.api_key = api_key
        self.model = model

    def generateImage(self, prompt: str, file: UploadFile):
        """
        1. Open the uploaded file as PIL Image (in memory)
        2. Call Google GenAI to generate new image using the uploaded image as reference
        3. Return the generated image as base64 (no file saved to disk)
        """
        # Open uploaded file as PIL Image directly from UploadFile
        pil_image = Image.open(BytesIO(file.file.read()))

        # Construct GenAI client
        client = genai.Client(api_key=self.api_key) if self.api_key else genai.Client()

        # Generate image
        response = client.models.generate_content(
            model=self.model,
            contents=[prompt, pil_image],
            config=types.GenerateContentConfig(response_modalities=["TEXT", "IMAGE"])
        )

        # Parse response
        images_b64 = []
        texts = []
        for cand in response.candidates:
            for part in getattr(cand.content, "parts", []):
                if getattr(part, "text", None):
                    texts.append(part.text)
                elif getattr(part, "inline_data", None) and getattr(part.inline_data, "data", None):
                    images_b64.append(part.inline_data.data)
                elif getattr(part, "image", None) and getattr(part.image, "data", None):
                    images_b64.append(part.image.data)

        result = {
            "texts": texts,
            "images_count": len(images_b64),
        }

        if images_b64:
            result["image_base64"] = images_b64[0]

        return result
