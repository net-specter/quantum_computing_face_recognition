from fastapi import FastAPI
from app.routers import face_recognition_routes

app = FastAPI()

app.include_router(face_recognition_routes.router)

@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}