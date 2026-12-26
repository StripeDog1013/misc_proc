from datetime import datetime
from pathlib import Path


def get_unique_path(base_path: Path) -> Path:
    counter = 1
    path = base_path
    while path.exists():
        path = base_path.with_name(f"{base_path.stem}_{counter}{base_path.suffix}")
        counter += 1
    return path


def rename_timestamps(directory: Path, *, verbose: bool):
    if not directory.is_dir():
        raise SystemExit(f"リネーム対象のフォルダが見つかりません: {directory}")

    renamed = skipped = failed = 0
    for file in list(directory.iterdir()):
        if not file.is_file() or file.name.startswith("."):
            continue
        try:
            dt = datetime.fromtimestamp(int(file.stem) / 1000)
        except (ValueError, OverflowError, OSError) as exc:
            if verbose:
                print(f"フォーマット形式対象外: {file.name} ({exc})")
            skipped += 1
            continue

        target = get_unique_path(file.with_name(dt.strftime("%Y-%m-%d-%H%M%S") + file.suffix))
        try:
            file.rename(target)
            print(f"{file.name} ===> {target.name}")
            renamed += 1
        except OSError as exc:
            print(f"リネーム失敗: {file.name} ({exc})")
            failed += 1

    print(f"成功: {renamed}｜失敗: {failed}｜除外: {skipped}｜合計: {renamed + failed + skipped}")
