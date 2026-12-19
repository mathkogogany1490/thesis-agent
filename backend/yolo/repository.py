import subprocess
from pathlib import Path

from ultralytics import YOLO

from yolo.model import Analysis


class YoloRepository:
    def __init__(self, model_path: Path):
        self.model_path = model_path
        self.model = None

    def load(self):
        if self.model is None:
            self.model = YOLO(str(self.model_path))
        return self.model

    def predict(self, source: Path, project: Path) -> Analysis:
        self.load().predict(source=str(source), save=True, project=str(project), name="pred")
        saved = next((project / "pred").glob("*.*"))
        playable = project / "result.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(saved),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                str(playable),
            ],
            check=True,
        )
        return Analysis(path=playable)