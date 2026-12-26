import shutil

from PIL import Image

from .onedrive import onedrive_root


def list_lowres_images(*, copy_images: bool):
    source = onedrive_root() / "0_Image/0_WallPaper/desktop"
    if not source.is_dir():
        raise SystemExit(f"壁紙フォルダが見つかりません: {source}")

    destination = source / "lowres_images"
    if copy_images:
        destination.mkdir(exist_ok=True)

    output = source / "low_resolution_images.txt"
    extensions = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp"}
    with output.open("w", encoding="utf-8") as listing:
        for path in source.iterdir():
            if not path.is_file() or path.suffix.lower() not in extensions:
                continue
            try:
                with Image.open(path) as image:
                    width, height = image.size
                if width <= 1920 or height <= 1080:
                    listing.write(f"{path.name} ({width}x{height})\n")
                    if copy_images:
                        shutil.copy2(path, destination / path.name)
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                print(f"画像処理失敗: {path} ({exc})")

    print(f"一覧を出力しました: {output}")
    if copy_images:
        print(f"コピー先: {destination}")
