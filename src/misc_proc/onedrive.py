import os
from pathlib import Path


def onedrive_root() -> Path:
    override = os.getenv("MISC_PROC_ONEDRIVE")
    if override:
        path = Path(override).expanduser()
        if not path.is_dir():
            raise SystemExit(f"MISC_PROC_ONEDRIVE のフォルダが見つかりません: {path}")
        return path.resolve()

    home = Path.home()
    candidates = [home / "OneDrive"]
    for name in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        if value := os.getenv(name):
            candidates.append(Path(value).expanduser())

    storage = home / "Library/CloudStorage"
    candidates.extend(storage.glob("OneDrive-*"))
    candidates.append(storage / "OneDrive")

    # ホーム直下のリンクと CloudStorage の実体は同じアカウントとして扱う。
    roots = {path.resolve() for path in candidates if path.is_dir()}
    if len(roots) == 1:
        return roots.pop()
    reason = "複数あります" if roots else "見つかりません"
    raise SystemExit(f"OneDrive フォルダが{reason}。MISC_PROC_ONEDRIVE で対象を指定してください。")
