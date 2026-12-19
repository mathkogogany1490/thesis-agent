import json
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "data" / "images"
LABELS = ROOT / "data" / "labels"
NAMES = ROOT / "data" / "labels.json"
OUT = ROOT / "data" / "yolo"


def main():
    names = json.loads(NAMES.read_text(encoding="utf-8"))
    pairs = []
    for image in sorted(IMAGES.glob("*.jpg")):
        label = LABELS / f"{image.stem}.txt"
        if label.exists() and label.read_text(encoding="utf-8").strip():
            pairs.append((image, label))
    if len(pairs) < 2:
        raise SystemExit("라벨이 있는 사진이 2장 미만입니다.")
    random.seed(1)
    random.shuffle(pairs)
    val_count = max(1, len(pairs) // 5)
    val_pairs = pairs[:val_count]
    train_pairs = pairs[val_count:]
    if OUT.exists():
        shutil.rmtree(OUT)
    for split, items in (("train", train_pairs), ("val", val_pairs)):
        (OUT / "images" / split).mkdir(parents=True)
        (OUT / "labels" / split).mkdir(parents=True)
        for image, label in items:
            shutil.copy(image, OUT / "images" / split / image.name)
            shutil.copy(label, OUT / "labels" / split / f"{image.stem}.txt")
    lines = [f"path: {OUT}", "train: images/train", "val: images/val", "names:"]
    lines.extend(f"  {index}: {name}" for index, name in enumerate(names))
    (OUT / "data.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"train={len(train_pairs)} val={len(val_pairs)}")


if __name__ == "__main__":
    main()