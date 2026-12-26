import argparse

from misc_proc.onedrive import onedrive_root
from misc_proc.rename import rename_timestamps


def main():
    parser = argparse.ArgumentParser(description="UNIXミリ秒のファイル名を日時に変換")
    parser.add_argument("-v", "--verbose", action="store_true", help="エラー内容表示")
    args = parser.parse_args()
    rename_timestamps(onedrive_root() / "8_upload", verbose=args.verbose)


if __name__ == "__main__":
    main()
