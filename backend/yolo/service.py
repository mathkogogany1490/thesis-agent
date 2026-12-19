import shutil
from pathlib import Path

from fastapi import UploadFile

from yolo.model import Analysis
from yolo.repository import YoloRepository


class AnalyzeService:
    def __init__(self, repository: YoloRepository):
        self.repository = repository

    async def analyze(self, video: UploadFile) -> Analysis:
        if not self.repository.model_path.exists():
            raise FileNotFoundError("모델 파일이 없습니다.")
        work = Path("/tmp/yolo-web")
        if work.exists():
            shutil.rmtree(work)
        work.mkdir()
        source = work / "input.mp4"
        source.write_bytes(await video.read())
        return self.repository.predict(source, work)