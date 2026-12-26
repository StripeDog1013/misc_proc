import shutil
from pathlib import Path

from misc_proc.onedrive import onedrive_root
from misc_proc.rename import rename_timestamps


def main():
    source = Path.home() / "Downloads/img"
    destination = onedrive_root() / "8_upload"
    destination.mkdir(exist_ok=True)

    moved = failed = 0
    for file in source.glob("*"):
        if not file.is_file() or file.name.startswith("."):
            continue
        try:
            shutil.move(file, destination)
            print(f"Moved: {file.name}")
            moved += 1
        except OSError as exc:
            print(f"移動失敗: {file.name} ({exc})")
            failed += 1

    print(f"成功: {moved}｜失敗: {failed}｜合計: {moved + failed}")
    rename_timestamps(destination, verbose=True)


if __name__ == "__main__":
    main()
