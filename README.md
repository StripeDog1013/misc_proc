# misc_proc

## uv でのセットアップ

Windows の PowerShell で、リポジトリのルートから実行します。

```powershell
uv sync --locked
uv run python melco_stock/calc_incentive.py
```

Python 3.12 と `uv.lock` に記録した依存パッケージを使います。
VS Code では `.venv\Scripts\python.exe` をインタープリターに選択してください。
既存の `web_cam/environment.yml` を使った Conda 環境の作成は不要です。

カメラを使わない場合は、同期と実行の両方で `--no-group webcam` を指定すると、PyTorch や OpenCV のインストールを省けます。

```powershell
uv sync --locked --no-group webcam
uv run --no-group webcam python resolution_proc/run_realesrgan.py --help
```

## Real-ESRGAN

`resolution_proc/run_realesrgan.py` は外部の Vulkan 版を呼び出します。
実行ファイルを `C:\Apps\realesrgan\realesrgan-ncnn-vulkan.exe` に置き、同じ階層に `models` フォルダを配置してください。
既定のモデルは `realesrgan-x4plus` です。次の例では `input` 内の画像を 4 倍に拡大し、`output` に保存します。

```powershell
uv run python resolution_proc/run_realesrgan.py -i .\input -o .\output
```

## Web カメラ

モデルの相対パスを解決するため、`--directory web_cam` で実行します。
手元にないモデルは初回実行時に Ultralytics がダウンロードします。表示ウィンドウで `q` を押すと終了します。

```powershell
uv run --directory web_cam python web_cam_test.py -c 0
uv run --directory web_cam python web_cam_yolo.py -c 0 -m n
uv run --directory web_cam python web_cam_yolo26.py -c 0 -m n
```

Windows x64 では CUDA 12.6 版の PyTorch を使用します。
上記の YOLO スクリプトは利用可能な GPU を自動選択します。CPU を指定する場合は `-d cpu` を追加してください。

## ファイル操作の注意

- `rename/move_and_run.py` はホームの `Downloads/img` から `OneDrive/8_upload` へファイルを移動し、移動先の既存ファイルも含めて名前を変更します。
- `resolution_proc/*_onedrive.py` はホームの `OneDrive/0_Image/0_WallPaper/desktop` に一覧を書き込みます。実行前に対象フォルダを確認してください。
