import os
from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse

from yolo.repository import YoloRepository
from yolo.schema import Health
from yolo.service import AnalyzeService

app = FastAPI()
repository = YoloRepository(Path(os.environ.get("MODEL_PATH", "/model/best.pt")))
service = AnalyzeService(repository)


@app.get("/health", response_model=Health)
def health():
    return Health(status="ok")


@app.post("/analyze")
async def analyze(video: UploadFile = File(...)):
    result = await service.analyze(video)
    return FileResponse(result.path, media_type="video/mp4", filename="result.mp4")