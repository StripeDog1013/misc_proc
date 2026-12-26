import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from misc_proc.onedrive import onedrive_root
from resolution_proc import run_realesrgan

ROOT = Path(__file__).resolve().parents[1]


class FileTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.cloud = self.home / "Library/CloudStorage/OneDrive-Personal"
        env = self.enterContext(patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)))
        for key in ("MISC_PROC_ONEDRIVE", "OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
            env.pop(key, None)
        self.assertEqual(Path.home(), self.home)

    def run_script(self, name, *args):
        subprocess.run([sys.executable, ROOT / name, *args], cwd=self.home, check=True)

    def test_onedrive_accounts(self):
        with self.assertRaises(SystemExit):
            onedrive_root()
        work = self.home / "OneDrive - Example"
        work.mkdir()
        os.environ["OneDriveCommercial"] = str(work)
        self.assertEqual(onedrive_root(), work)
        self.cloud.mkdir(parents=True)
        with self.assertRaises(SystemExit):
            onedrive_root()
        os.environ["MISC_PROC_ONEDRIVE"] = str(self.cloud)
        self.assertEqual(onedrive_root(), self.cloud)

    def test_mac_layout(self):
        desktop = self.cloud / "0_Image/0_WallPaper/desktop"
        desktop.mkdir(parents=True)
        Image.new("RGB", (32, 32)).save(desktop / "image 1.png")
        self.run_script("resolution_proc/gen_lowres_list_onedrive.py")
        self.assertEqual((desktop / "low_resolution_images.txt").read_text().strip(), "image 1.png (32x32)")
        self.assertFalse((desktop / "lowres_images").exists())
        self.run_script("resolution_proc/save_lower_img_onedrive.py")
        self.assertTrue((desktop / "lowres_images/image 1.png").is_file())

    def test_move_and_rename(self):
        (self.home / "OneDrive").mkdir()
        source = self.home / "Downloads/img"
        source.mkdir(parents=True)
        for name in ("1704067200000.png", "1704067200001.png", ".DS_Store"):
            (source / name).write_text(name)
        self.run_script("rename/move_and_run.py")
        moved = list((self.home / "OneDrive/8_upload").glob("*.png"))
        self.assertEqual(len(moved), 2)
        self.assertTrue(any(p.stem.endswith("_1") for p in moved))
        self.assertTrue((source / ".DS_Store").exists())

    def test_realesrgan_executable(self):
        executable = Path(sys.executable).resolve()
        with patch("shutil.which", return_value=str(executable)):
            self.assertEqual(run_realesrgan.find_executable(None), executable)
            with self.assertRaises(SystemExit):
                run_realesrgan.find_executable(str(self.home / "missing"))

    @unittest.skipIf(os.name == "nt", "POSIX executable")
    def test_realesrgan_posix(self):
        binary = self.home / "test app/realesrgan-ncnn-vulkan"
        (binary.parent / "models").mkdir(parents=True)
        binary.write_text('#!/bin/sh\ntest -d models && cp "$2" "$4"\n')
        binary.chmod(0o755)
        source = self.home / "input"
        source.mkdir()
        (source / "test image.png").write_bytes(b"test")
        self.run_script("resolution_proc/run_realesrgan.py", "--exe", binary, "-i", "input", "-o", "output")
        self.assertEqual((self.home / "output/test image.png").read_bytes(), b"test")


class CameraTests(unittest.TestCase):
    def test_device(self):
        from misc_proc.camera import select_device

        with patch("torch.cuda.is_available", return_value=False), patch("torch.backends.mps.is_available") as mps:
            mps.return_value = True
            self.assertEqual(select_device("auto"), "mps")
            mps.return_value = False
            self.assertEqual(select_device("auto"), "cpu")
            with self.assertRaises(SystemExit):
                select_device("mps")

    def test_inference(self):
        import numpy as np
        from ultralytics import YOLO

        frame = np.zeros((64, 64, 3), dtype=np.uint8)
        for config in ("yolov8n.yaml", "yolo26n.yaml"):
            with self.subTest(config=config):
                model = YOLO(config)
                results = model.predict(frame, imgsz=64, device="cpu", verbose=False)
                self.assertEqual(results[0].plot().shape, frame.shape)
