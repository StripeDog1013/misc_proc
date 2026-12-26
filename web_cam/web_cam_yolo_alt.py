from pathlib import Path

from misc_proc.camera import run_yolo


if __name__ == "__main__":
    run_yolo(Path(__file__).resolve().parent, "yolov8", confidence=0.25)
