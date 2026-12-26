# misc_proc

## Windows・macOS でのセットアップ

[uv](https://docs.astral.sh/uv/) をインストールし、リポジトリのルートで実行します。
Python 3.12、共通モジュール `misc_proc`、依存パッケージが `.venv` に入ります。

```sh
uv sync --locked
uv run python melco_stock/calc_incentive.py
```

| 環境 | VS Code のインタープリター | YOLO の推論デバイス |
| --- | --- | --- |
| Windows x64 | `.venv\Scripts\python.exe` | CUDA 12.6 対応の PyTorch、または CPU |
| macOS 14 以降（Apple Silicon） | `.venv/bin/python` | MPS または CPU |
| macOS 14 以降（Intel） | `.venv/bin/python` | PyTorch 2.2.2 と NumPy 1.x を使用。CPU で実行可能 |

OS ごとに `uv sync --locked` で環境を作成してください。既存の `web_cam/environment.yml` は旧 Windows 用の Conda 設定です。

カメラを使わない場合は、同期と実行の両方で `--no-group webcam` を指定すると PyTorch や OpenCV のインストールを省けます。

```sh
uv sync --locked --no-group webcam
uv run --no-group webcam python resolution_proc/run_realesrgan.py --help
```

## Real-ESRGAN

画像の拡大には、別途 [Real-ESRGAN の公式配布ページ](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) から OS に合う ncnn 版を入手し、同梱の `models` と一緒に展開してください。
実行ファイルは `--exe`、環境変数 `REALESRGAN_EXE`、`PATH` の順に探します。
Windows では従来の `C:\Apps\realesrgan\realesrgan-ncnn-vulkan.exe` も使用できます。

次の例では `input` の画像を既定の `realesrgan-x4plus` で 4 倍に拡大し、`output` に保存します。

```sh
uv run python resolution_proc/run_realesrgan.py -i ./input -o ./output
```

macOS でホームの `Apps/realesrgan` に展開した場合は、実行ファイルを直接指定できます。

```sh
uv run python resolution_proc/run_realesrgan.py -i ./input -o ./output --exe "$HOME/Apps/realesrgan/realesrgan-ncnn-vulkan"
```

## Web カメラ

```sh
uv run python web_cam/web_cam_test.py -c 0
uv run python web_cam/web_cam_yolo.py -c 0 -m n
uv run python web_cam/web_cam_yolo26.py -c 0 -m n
```

初回はターミナルまたは VS Code にカメラの使用を許可してください。表示ウィンドウで `q` を押すと終了します。
YOLO のモデルはスクリプトのある `web_cam` 配下の `yolo8` と `yolo26` に保存されます。未取得のモデルは初回にダウンロードされます。
デバイスを指定するには `-d cuda`、`-d mps`、`-d cpu` のいずれかを追加してください。

## OneDrive のファイル操作

`~/OneDrive`、Windows の環境変数（`OneDrive`、`OneDriveConsumer`、`OneDriveCommercial`）、macOS の `~/Library/CloudStorage/OneDrive*` から保存先を検出します。
複数ある場合や自動検出できない場合は、対象のルートを明示してください。

Windows（PowerShell）の例

```powershell
$env:MISC_PROC_ONEDRIVE = "$HOME\OneDrive"
```

macOS（zsh）の例

```sh
export MISC_PROC_ONEDRIVE="$HOME/Library/CloudStorage/OneDrive-Personal"
```

実行前に対象のアカウントとフォルダを確認してください。

- `rename/move_and_run.py` はホームの `Downloads/img` から OneDrive の `8_upload` へファイルを移動し、既存ファイルも含めて UNIX ミリ秒の名前をローカル日時に変更します。
- `resolution_proc/gen_lowres_list_onedrive.py` は OneDrive の `0_Image/0_WallPaper/desktop` に低解像度画像の一覧を書き込みます。
- `resolution_proc/save_lower_img_onedrive.py` は同じ一覧を作り、該当画像を `lowres_images` にコピーします。

## テスト

```sh
uv run --locked python -m unittest discover -s tests -v
```

テストでは一時フォルダと合成画像を使用します。GitHub Actions の `Windows and macOS` からも手動で実行できます。
