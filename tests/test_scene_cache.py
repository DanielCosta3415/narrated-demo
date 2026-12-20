"""Integration tests for local trusted scene caches. Requires STUDIO_RUNTIME."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import scene_cache as cache
import studio


@unittest.skipUnless(os.environ.get("STUDIO_RUNTIME"), "STUDIO_RUNTIME is required")
class SceneCache(unittest.TestCase):
    def setUp(self):
        self.runtime = Path(os.environ["STUDIO_RUNTIME"]).resolve(strict=True)
        ffmpeg = studio.tools(self.runtime)["ffmpeg"]
        temp = tempfile.TemporaryDirectory(prefix="cache ação ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root/"project.json"
        self.cache = self.root/"private"
        for name in ("red", "blue", "green"):
            studio.run(ffmpeg, "-f", "lavfi", "-i", f"color={name}:s=320x180",
                       "-frames:v", "1", self.root/(name+".png"))
        self.doc = {"schema_version": 2, "scenes": [
            {"source": "red.png", "frames": 6, "caption": "Primeira", "caption_frames": [1, 5]},
            {"source": "blue.png", "frames": 6}]}
        self.write()

    def write(self):
        studio.save(self.project, self.doc)

    def render(self, name, marker=None):
        return cache.build(self.project, self.root/name, self.runtime, self.cache, marker)

    def test_visual_reuse_and_invalidation(self):
        cmd = [sys.executable, "-B", cache.__file__, self.project, self.root/"first",
               "--runtime", self.runtime, "--cache", self.cache]
        original = studio.digest(self.root/"red.png")
        before = json.loads(subprocess.check_output(cmd, timeout=60))
        verified = json.loads(subprocess.check_output(
            [*cmd, "--check", before["cache_json_sha256"]], timeout=60))
        self.assertEqual(before, verified)
        self.assertEqual([s["hit"] for s in before["scenes"]], [False, False])
        clips = list(self.cache.glob("*/clip.mp4"))
        timestamps = [p.stat().st_mtime_ns for p in clips]
        with wave.open(str(self.root/"audio.wav"), "wb") as out:
            out.setparams((1, 2, 48000, 0, "NONE", ""))
            out.writeframes(bytes(12*1600))
        self.doc["audio"] = "audio.wav"
        self.doc["scenes"][0]["caption"] = "Alterada"
        self.write()
        second = self.render("second")
        self.assertEqual([s["hit"] for s in second["scenes"]], [True, True])
        self.assertEqual(timestamps, [p.stat().st_mtime_ns for p in clips])
        self.assertEqual(original, studio.digest(self.root/"red.png"))
        srt = (self.root/"second"/"captions.srt").read_text(encoding="utf8")
        self.assertIn("00:00:00,017 --> 00:00:00,083", srt)
        self.assertIn("Alterada", srt)
        self.assertIsNotNone(studio.load(self.root/"second"/"manifest.json")["audio_asset"])
        (self.root/"red.png").write_bytes((self.root/"green.png").read_bytes())
        third = self.render("third")
        self.assertEqual([s["hit"] for s in third["scenes"]], [False, True])
        self.assertNotEqual(before["scenes"][0]["sha256"], third["scenes"][0]["sha256"])
        active = self.cache/third["scenes"][0]["key"]/"clip.mp4"
        active.write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            self.render("failure")
        self.assertFalse((self.root/"failure").exists())

    def test_cancel_before_and_during(self):
        marker = self.root/"stop"
        marker.touch()
        with self.assertRaises(cache.Cancelled):
            self.render("before", marker)
        self.assertFalse(self.cache.exists())
        marker.unlink()
        real_build = studio.build

        def stop(*args):
            real_build(*args)
            marker.touch()

        with patch.object(studio, "build", stop):
            with self.assertRaises(cache.Cancelled):
                self.render("during", marker)
        self.assertFalse((self.root/"during").exists())
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_invalid_or_imported_project(self):
        for changed in ({"source": "../red.png"}, {"presenter": {}}, {"frames": True},
                        {"pip": {"source": "green.mp4", "frames": 2}}):
            self.doc["scenes"][0] = dict({"source": "red.png", "frames": 6}, **changed)
            self.write()
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.render("invalid")
        self.doc["scenes"][0] = {"source": "red.png", "frames": 6}
        self.write()
        (self.root/"origin.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.render("imported")
        self.assertFalse(self.cache.exists())


if __name__ == "__main__":
    unittest.main()
