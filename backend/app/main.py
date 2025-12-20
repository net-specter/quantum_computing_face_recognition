from fastapi import FastAPI
from app.routers import face_recognition_routes
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.include_router(face_recognition_routes.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://quantum-computing-face-recognit-git-03cef9-kao-vichets-projects.vercel.app",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

@app.get("/")
def read_root():    
    return {"message": "Hello, FastAPI!"}