import argparse
import os
import shutil
import subprocess
from pathlib import Path

from tqdm import tqdm


def find_executable(override: str | None) -> Path:
    name = "realesrgan-ncnn-vulkan"
    if override:
        path = Path(override).expanduser()
    elif found := shutil.which(name):
        path = Path(found)
    elif os.name == "nt":
        path = Path(r"C:\Apps\realesrgan\realesrgan-ncnn-vulkan.exe")
    else:
        raise SystemExit(f"{name} が見つかりません。--exe または REALESRGAN_EXE で指定してください。")

    if not path.is_file() or not os.access(path, os.X_OK):
        raise SystemExit(f"Real-ESRGAN を実行できません: {path}。パスと実行権限を確認してください。")
    return path.resolve()


def parse_args():
    parser = argparse.ArgumentParser(description="Real-ESRGANによる一括アップスケール処理")
    parser.add_argument("-i", "--input-dir", type=Path, required=True, help="入力画像フォルダのパス")
    parser.add_argument("-o", "--output-dir", type=Path, required=True, help="出力画像フォルダのパス")
    parser.add_argument("-n", "--model", default="realesrgan-x4plus", help="使用するモデル名")
    parser.add_argument("-s", "--scale", default="4", help="アップスケール倍率")
    parser.add_argument("-g", "--gpu", default="0", help="使用GPU番号")
    parser.add_argument("--exe", default=os.getenv("REALESRGAN_EXE"), help="Real-ESRGAN 実行ファイルのパス")
    return parser.parse_args()


def main():
    args = parse_args()
    input_dir = args.input_dir.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    if not input_dir.is_dir():
        raise SystemExit(f"入力フォルダが見つかりません: {input_dir}")
    executable = find_executable(args.exe)
    output_dir.mkdir(parents=True, exist_ok=True)

    valid_ext = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    image_files = [p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in valid_ext]
    failed = 0
    for image in tqdm(image_files, desc="アップスケール進行中", unit="file"):
        output = output_dir / image.name
        if output.exists():
            continue

        cmd = [
            executable,
            "-i", image,
            "-o", output,
            "-n", args.model,
            "-s", args.scale,
            "-g", args.gpu,
        ]
        try:
            # 配布物の models フォルダを実行ファイルの場所から参照する。
            subprocess.run(cmd, cwd=executable.parent, check=True)
        except subprocess.CalledProcessError:
            print(f"エラー発生: {image.name} をスキップします。")
            failed += 1
        except OSError as exc:
            raise SystemExit(f"Real-ESRGAN を起動できません: {exc}") from exc

    if failed:
        raise SystemExit(f"{failed} 件のアップスケールに失敗しました。")
    print("すべての処理が終了しました。")


if __name__ == "__main__":
    main()
