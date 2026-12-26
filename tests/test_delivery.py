"""Regression checks for atomic activation, versioned caches and review integrity."""
from pathlib import Path
import subprocess
import warnings
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       "plugins/narrated-demo/skills/narrated-demo/scripts"))
import delivery
import pipeline as p


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.work = self.root / "work"
        self.work.mkdir()
        self.cfg = {"output_dir": str(self.root)}
        for name in delivery.ARTIFACTS:
            (self.work / name).write_bytes(b"fixture")
        p.write(self.work / "timeline.json", {"duration": 1})
        p.write(self.work / "resolved-config.json", self.cfg)
        p.write(self.work / "qa.json", {
            "technical": {"status": "pass"}, "timeline_sha256": p.signature({"duration": 1}),
            "config_sha256": p.signature(self.cfg), "sha256": p.digest(self.work / "final.mp4")})
        self.first = self.publish().parent

    def publish(self):
        with delivery.build_lock(self.root):
            return delivery.publish(self.work, self.cfg, {"config": self.cfg, "status": "pass"})

    def test_switch_and_preserve(self):
        self.assertEqual(delivery.active(self.cfg), self.first)
        second = self.publish()
        self.assertNotEqual(self.first, second.parent)
        self.assertEqual(delivery.active(self.cfg), second.parent)
        self.assertEqual(second.read_bytes(), (self.first / "final.mp4").read_bytes())

    def test_interrupted_copy_and_failed_activation(self):
        snapshot = {f: f.read_bytes() for f in self.first.iterdir()}
        pointer = (self.root / "active.json").read_bytes()
        with patch("delivery.shutil.copyfile", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.publish()
        p.write(self.work / "timeline.json", {"duration": 2})
        with self.assertRaisesRegex(ValueError, "QA"):
            self.publish()
        self.assertEqual(pointer, (self.root / "active.json").read_bytes())
        self.assertEqual(delivery.active(self.cfg), self.first)
        self.assertTrue(all(f.read_bytes() == data for f, data in snapshot.items()))

    def test_failed_render_after_schedule(self):
        cfg = dict(self.cfg, **{k: str(self.work / "final.mp4")
                               for k in ("recording", "units", "model", "voices")})
        def schedule(*args):
            p.write(self.work / "timeline.json", {"duration": 12})
            return {}
        with patch.object(p, "profile", return_value={}), patch.object(p, "capture"), \
             patch.object(p, "units"), patch.object(p, "schedule", side_effect=schedule), \
             patch.object(p, "render", side_effect=RuntimeError("stopped")):
            with self.assertRaisesRegex(RuntimeError, "stopped"):
                p.build(cfg, "config.json")
        self.assertEqual(delivery.active(self.cfg), self.first)

    def test_refuse_modified_files(self):
        for name in (*delivery.ARTIFACTS, "manifest.json"):
            with self.subTest(name=name):
                path = self.first / name
                data = path.read_bytes()
                path.write_bytes(data + b" ")
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    delivery.active(self.cfg)
                path.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "configuration"):
            delivery.active(dict(self.cfg, voice="Alex"))

    def test_lock_and_recovery(self):
        with delivery.build_lock(self.root):
            with self.assertRaisesRegex(RuntimeError, "busy"):
                self.publish()
        self.publish()

    def test_native_selection_failure_is_distinct(self):
        from native_runtime import selected_path
        with self.assertWarnsRegex(RuntimeWarning, "lookup failed"):
            self.assertIsNone(selected_path(subprocess.CompletedProcess([], 1, b"")))
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertIsNone(selected_path(subprocess.CompletedProcess([], 0, b"")))

    def test_touch_rejected_in_capture_and_merge(self):
        capture = self.root / "touch.json"
        p.write(capture, {"version": 1, "input": "touch"})
        with self.assertRaisesRegex(ValueError, "Desktop capture"):
            p.capture({"recording": str(capture)})
        spec = self.root / "spec.json"
        p.write(spec, {"schema_version": 1, "segments": [{"timeline": capture.name}]})
        result = subprocess.run([sys.executable, Path(p.__file__).with_name("merge_capture.py"),
                                 spec, self.root / "merged.json"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Desktop capture required", result.stderr)

    def test_cache_upgrade(self):
        file = self.work / "final.mp4"
        p.write(str(file)+".cache.json", {"signature": "a", "sha256": p.digest(file)})
        self.assertFalse(p.cached(file, "a"))
        p.mark(file, "a")
        self.assertTrue(p.cached(file, "a"))
        file.write_bytes(b"changed")
        self.assertFalse(p.cached(file, "a"))


if __name__ == "__main__":
    unittest.main()
