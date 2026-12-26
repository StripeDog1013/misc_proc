import argparse
from pathlib import Path

import cv2


def camera_id(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError(f"カメラIDは0以上の整数で指定してください: {value}")
    return number


def add_camera_argument(parser):
    parser.add_argument("-c", "--cam", type=camera_id, default=0, help="カメラ識別番号 (0以上)")


def show_camera(index, annotate=None):
    camera = cv2.VideoCapture(index)
    try:
        if not camera.isOpened():
            raise SystemExit(f"カメラ ID {index} に接続できません。カメラの使用権限を確認してください。")
        while True:
            ok, frame = camera.read()
            if not ok:
                raise SystemExit("フレームを取得できませんでした。")
            if annotate:
                frame = annotate(frame)
            cv2.imshow("YOLO Detection" if annotate else "Video", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


def select_device(device):
    import torch

    for name, backend in (("cuda", torch.cuda), ("mps", torch.backends.mps)):
        if device in ("auto", name) and backend.is_available():
            return name
    if device not in ("cpu", "auto"):
        raise SystemExit(f"{device.upper()} が利用できません。")
    return "cpu"


def run_yolo(directory: Path, family: str, *, confidence=0.5):
    parser = argparse.ArgumentParser(description="カメラIDを指定してYOLO検出")
    add_camera_argument(parser)
    modes = "nsml" if family == "yolov8" else "nsmlx"
    parser.add_argument("-m", "--mode", choices=list(modes), default="n", help="学習モデル")
    parser.add_argument("-d", "--device", choices=["auto", "cpu", "cuda", "mps"], default="auto")
    args = parser.parse_args()

    from ultralytics import YOLO

    device = select_device(args.device)
    model_dir = directory / ("yolo8" if family == "yolov8" else "yolo26")
    model_dir.mkdir(exist_ok=True)
    model_path = model_dir / f"{family}{args.mode}.pt"
    print(f"Using model : {model_path}")
    print(f"Using device: {device}")
    model = YOLO(str(model_path))

    def annotate(frame):
        results = model.predict(frame, imgsz=640, conf=confidence, device=device, verbose=False)
        return results[0].plot()

    show_camera(args.cam, annotate)
