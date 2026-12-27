import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from desktop import assets, install


class LocalAssets(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        self.source = root/"trusted [lab] & offline"
        self.dest = root/"user/assets"
        self.version = self.source/"rt/versions/fixture"
        files = dict(python="venv/Scripts/python.exe", node="node/node.exe",
                     ffmpeg="media/ffmpeg.exe", ffprobe="media/ffprobe.exe",
                     node_deps="node-deps", browsers="browsers")
        self.runtime = {k: str(self.version/v) for k, v in files.items()}
        self.runtime.update(model=str(self.source/"rt/downloads/model.onnx"),
                            voices=str(self.source/"rt/downloads/voices.bin"))
        for key, path in self.runtime.items():
            self.put(Path(path)/"content" if key in ("node_deps", "browsers") else Path(path))
        self.put(self.version/assets.HOME/"python.exe")
        self.put(self.source/"mp7/venv/Scripts/python.exe")
        for name in assets.LABS:
            self.put(self.source/name if name.endswith(".task") else self.source/name/"weights")
        (self.source/"rt/runtime.json").write_text(json.dumps(self.runtime), encoding="utf8")

    def put(self, file):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"fixture")

    def test_survey_and_publish(self):
        before = set(self.source.rglob("*"))
        stats = assets.prepare(self.source, self.dest, check=True)
        self.assertFalse(self.dest.parent.exists())
        self.assertEqual(stats["source_bytes"], stats["files"]*7)
        self.assertFalse(stats["destination_exists"])
        assets.prepare(self.source, self.dest)
        self.assertEqual(before, set(self.source.rglob("*")))
        runtime = json.loads((self.dest/"runtime.json").read_bytes())
        for path in runtime.values():
            self.assertTrue(Path(path).exists() and Path(path).is_relative_to(self.dest))
        self.assertIn(str(self.dest/assets.HOME), (self.dest/"venv/pyvenv.cfg").read_text(encoding="utf8"))
        with self.assertRaises(FileExistsError):
            assets.prepare(self.source, self.dest)
        self.assertTrue(assets.prepare(self.source, self.dest, check=True)["destination_exists"])

    def test_low_space_and_incomplete_lab(self):
        with patch.object(shutil, "disk_usage") as disk:
            disk.return_value.free = 0
            with self.assertRaisesRegex(OSError, "Insufficient"):
                assets.prepare(self.source, self.dest)
        (self.source/"mp7/face_landmarker.task").unlink()
        with self.assertRaises(FileNotFoundError):
            assets.prepare(self.source, self.dest)
        self.assertFalse(self.dest.parent.exists())

    def test_runtime_escape(self):
        self.runtime["node"] = str(self.version/"node/../media/ffmpeg.exe")
        (self.source/"rt/runtime.json").write_text(json.dumps(self.runtime), encoding="utf8")
        with self.assertRaises(ValueError):
            assets.prepare(self.source, self.dest)
        self.assertFalse(self.dest.parent.exists())

    def test_cancel_cleans_only_owned_stage_then_retry(self):
        other = self.dest.parent/"import-other/keep"
        self.put(other)
        with patch.object(shutil, "copyfileobj", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                assets.prepare(self.source, self.dest)
        self.assertEqual(list(self.dest.parent.iterdir()), [other.parent])
        self.assertEqual(other.read_bytes(), b"fixture")
        assets.prepare(self.source, self.dest)
        self.assertTrue((self.dest/"runtime.json").is_file())

    def test_change_after_survey(self):
        original = assets.survey

        def change(*args):
            report = original(*args)
            (self.source/"lam7/weights").write_bytes(b"truncated")
            return report

        with patch.object(assets, "survey", side_effect=change):
            with self.assertRaisesRegex(ValueError, "changed after preflight"):
                assets.prepare(self.source, self.dest)
        self.assertEqual(list(self.dest.parent.iterdir()), [])

    def test_redirect_after_survey(self):
        original = assets.survey
        folder = self.source/"lam7"
        outside = self.source.parent/"outside"
        outside.mkdir()
        self.put(outside/"untouched")

        def redirect(*args):
            report = original(*args)
            folder.rename(folder.with_name("previous"))
            if os.name == "nt":
                import _winapi
                try:
                    _winapi.CreateJunction(str(outside), str(folder))
                except PermissionError:
                    self.skipTest("Directory junctions unavailable in this process")
                self.addCleanup(folder.rmdir)
            else:
                folder.symlink_to(outside, target_is_directory=True)
            return report

        with patch.object(assets, "survey", side_effect=redirect):
            with self.assertRaisesRegex(ValueError, "Redirected"):
                assets.prepare(self.source, self.dest)
        self.assertFalse(self.dest.exists())
        self.assertEqual(list(outside.iterdir()), [outside/"untouched"])

    def test_windows_length_before_staging(self):
        base = self.source.parent/("a"*max(1, 175-len(str(self.source.parent))))
        with patch.object(install.sys, "platform", "win32"), patch.object(install, "BASE", base):
            install.check_length(Path("a"*259))
            with self.assertRaisesRegex(ValueError, "shorter"):
                install.check_length(Path("a"*258 + "\U0001f4bb"))
            with self.assertRaisesRegex(ValueError, "shorter"):
                install.stage()
        self.assertFalse(base.exists())
