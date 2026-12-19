from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG


ROOT = Path(__file__).resolve().parents[2]

PYTHON = "./.venv-train/Scripts/python.exe"
YOLO = "./.venv-train/Scripts/yolo.exe"

S3_BUCKET = "thesis-agent-s3"
AWS_REGION = "ap-northeast-2"


with DAG(
    dag_id="yolo_train",
    start_date=datetime(
        2026, 12, 18,
        tzinfo=ZoneInfo("Asia/Seoul")
    ),
    schedule="0 9 * * *",
    catchup=False,
    max_active_runs=1,
) as dag:

    # Task 1: 학습 데이터 준비
    prepare = BashOperator(
        task_id="prepare",
        bash_command=f"{PYTHON} train_prepare.py",
        cwd=str(ROOT),
    )

    # Task 2: YOLO 학습
    train = BashOperator(
        task_id="train",
        bash_command=(
            "set -euo pipefail\n"
            f"DEVICE=$({PYTHON} -c "
            "'import torch; "
            'print("0" if torch.cuda.is_available() '
            'else "cpu")\')\n'
            "DEVICE=$(echo \"$DEVICE\" | tr -d '\\r')\n"
            "echo device=$DEVICE\n"
            'PROJECT=$(wslpath -w "$PWD/runs")\n'
            f"{YOLO} detect train "
            "model=yolo11n.pt "
            "data=data/yolo/data.yaml "
            "epochs=5 imgsz=320 batch=2 workers=0 "
            "device=$DEVICE "
            'project="$PROJECT" '
            "name=airflow_{{ ts_nodash }} "
            "exist_ok=True\n"
        ),
        cwd=str(ROOT),
    )

    # Task 3: 모델 S3 업로드
    upload = BashOperator(
        task_id="upload",
        bash_command=(
            "set -euo pipefail\n"
            'MODEL="runs/airflow_{{ ts_nodash }}/weights/best.pt"\n'
            'test -f "$MODEL"\n'
            'WIN_MODEL=$(wslpath -w "$PWD/$MODEL")\n'
            'aws.exe s3 cp "$WIN_MODEL" '
            f"s3://{S3_BUCKET}/models/best.pt "
            f"--region {AWS_REGION}"
        ),
        cwd=str(ROOT),
    )

    prepare >> train >> upload