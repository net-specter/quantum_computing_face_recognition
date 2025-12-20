from fastapi import FastAPI, APIRouter
from app.routers import ws_pose
from app.config.settings import settings
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api/v1")

# Only including ws_pose now
api_router.include_router(ws_pose.router)

app.include_router(api_router)

@app.get("/")
async def root():
    return {"message": "Hello, this is the FastAPI server."}