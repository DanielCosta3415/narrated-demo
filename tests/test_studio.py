"""Black-box media contracts. Set STUDIO_RUNTIME to a trusted v1 runtime.json."""
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

APP = Path(__file__).resolve().parents[1] / "plugins/narrated-demo/app"
sys.path.insert(0, str(APP))
from runtime import BINARY_HASHES, digest


@unittest.skipUnless(os.environ.get("STUDIO_RUNTIME"), "STUDIO_RUNTIME is required")
class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = Path(os.environ["STUDIO_RUNTIME"]).resolve(strict=True)
        config = json.loads(cls.runtime.read_text(encoding="utf-8-sig"))
        for tool, expected in BINARY_HASHES.items():
            if digest(config[tool]) != expected:
                raise ValueError(f"Unexpected {tool} digest")
        cls.ffmpeg = config["ffmpeg"]
        temp = tempfile.TemporaryDirectory(prefix="studio ação ")
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name) / "project"
        cls.root.mkdir()
        cls.media("-f", "lavfi", "-i", "color=red:s=320x180:r=60:d=3",
                  "-vf", "drawbox=color=blue:t=fill:enable='gte(n,60)',"
                         "drawbox=color=yellow:t=fill:enable='gte(n,120)'",
                  "-c:v", "libx264", "clip.mp4")
        for name, color in [("logo.png", "white"), ("end.png", "black")]:
            cls.media("-f", "lavfi", "-i", f"color={color}:s=320x180",
                      "-frames:v", "1", name)
        (cls.root.parent / "outside.png").write_bytes((cls.root / "logo.png").read_bytes())
        (cls.root / "bad.mp4").write_bytes((cls.root / "clip.mp4").read_bytes()[:64])
        with wave.open(str(cls.root / "sound.wav"), "wb") as file:
            file.setparams((1, 2, 48000, 0, "NONE", ""))
            cycle = [round(6000 * math.sin(math.tau * n / 48)) for n in range(48)]
            file.writeframes(struct.pack("<48h", *cycle) * 2000)

    @classmethod
    def media(cls, *args):
        return subprocess.run([cls.ffmpeg, "-nostdin", "-v", "error", *args],
                              cwd=cls.root, check=True, stdout=subprocess.PIPE,
                              timeout=90).stdout

    def render(self, scenes, name, *, audio=None, succeeds=True):
        plan = {"schema_version": 2, "scenes": scenes}
        if audio is not None:
            plan["audio"] = audio
        project = self.root / "project.json"
        project.write_text(json.dumps(plan), encoding="utf-8")
        target = self.root / name
        result = subprocess.run([sys.executable, "-B", APP / "studio.py", project,
                                 target, "--runtime", self.runtime],
                                capture_output=True, timeout=120)
        if succeeds:
            self.assertEqual(result.returncode, 0, result.stderr[-1500:])
            for report in ("manifest.json", "qa.json"):
                self.assertTrue(json.loads((target / report).read_text(encoding="utf8")))
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(target.exists())
        return target

    def colors(self, target, x, y):
        raw = self.media("-i", target / "final.mp4", "-vf",
                         f"crop=16:16:{x}:{y},scale=1:1", "-fps_mode", "passthrough",
                         "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1")
        palette = {"W": (255, 255, 255), "K": (0, 0, 0), "R": (255, 0, 0),
                   "Y": (255, 255, 0), "B": (0, 0, 255)}
        return "".join(next((key for key, ref in palette.items()
                             if all(abs(a-b) < 25 for a, b in zip(rgb, ref))), "?")
                       for rgb in struct.iter_unpack("BBB", raw))

    def test_cut_and_pip_twice(self):
        sources = [self.root / f for f in ("clip.mp4", "logo.png", "sound.wav")]
        original = list(map(digest, sources))
        scene = {"source": "clip.mp4", "start": 60, "frames": 120,
                 "pip": {"source": "logo.png", "frames": 60}, "caption": "Ação"}
        for name in ("first", "repeat"):
            target = self.render([scene], name, audio="sound.wav")
            self.assertEqual(self.colors(target, 960, 540), "B"*60 + "Y"*60)
            self.assertEqual(self.colors(target, 1640, 160), "W"*60 + "Y"*60)
            pcm = self.media("-i", target / "final.mp4", "-map", "0:a:0",
                             "-ac", "1", "-ar", "48000", "-f", "s16le", "pipe:1")
            # AAC may pad the final 1024-sample frame.
            self.assertLess(abs(len(pcm)//2 - 96000), 1024)
            self.assertGreater(max(x for x, in struct.iter_unpack("<h", pcm)), 1000)
            self.assertEqual(original, list(map(digest, sources)))
            for ext, sep in (("srt", ","), ("vtt", ".")):
                text = (target / f"captions.{ext}").read_text(encoding="utf8")
                self.assertIn("Ação", text)
                self.assertIn(f"00:00:00{sep}000 --> 00:00:02{sep}000", text)

    def test_slides_around_video(self):
        scenes = [{"source": source, "frames": 30, "caption": source}
                  for source in ("logo.png", "clip.mp4", "end.png")]
        target = self.render(scenes, "slides")
        self.assertEqual(self.colors(target, 960, 540), "W"*30 + "R"*30 + "K"*30)
        text = (target / "captions.srt").read_text(encoding="utf8")
        self.assertIn("00:00:00,500 --> 00:00:01,000", text)

    def test_anamorphic_aspect(self):
        self.media("-f", "lavfi", "-i", "color=red:s=720x576:r=60:d=0.5",
                   "-vf", "setsar=64/45", "-c:v", "libx264", "wide.mp4")
        target = self.render([{"source": "wide.mp4", "frames": 30}], "wide")
        self.assertEqual(self.colors(target, 32, 540), "R"*30)

    def test_reverification_and_no_overwrite(self):
        scenes = [{"source": "logo.png", "frames": 30, "caption": "Nota", "caption_frames": [3, 9]}]
        target = self.render(scenes, "verified")
        manifest = digest(target / "manifest.json")
        cmd = [sys.executable, "-B", APP / "studio.py", self.root / "project.json",
               target, "--runtime", self.runtime]
        def status(extra):
            return subprocess.run(cmd + extra, capture_output=True, timeout=45).returncode
        self.assertNotEqual(status([]), 0)
        self.assertEqual(status(["--check", manifest]), 0)
        self.assertNotEqual(status(["--check", "0"*64]), 0)
        srt = target / "captions.srt"
        self.assertIn("00:00:00,050 --> 00:00:00,150", srt.read_text())
        srt.write_bytes(srt.read_bytes()+b"!")
        self.assertNotEqual(status(["--check", manifest]), 0)

    def test_tool_integrity(self):
        fake = self.root / "wrong.json"
        cfg = json.loads(self.runtime.read_text(encoding="utf-8-sig"))
        cfg["ffmpeg"] = str(self.root / "logo.png")
        fake.write_text(json.dumps(cfg), encoding="utf8")
        self.runtime = fake
        self.render([{"source": "logo.png", "frames": 30}], "badtool", succeeds=False)

    def test_changed_origin(self):
        origin = self.root / "origin.json"
        with origin.open("x", encoding="utf8") as stream:
            json.dump({"files": {"logo.png": "0"*64},
                       "intermediates_authenticated_by_v1": False}, stream)
        self.addCleanup(origin.unlink)
        self.render([{"source": "logo.png", "frames": 30}], "changed", succeeds=False)

    def test_invalid_inputs_do_not_publish(self):
        for name, scene in {
            "short": {"source": "clip.mp4", "start": 61, "frames": 120},
            "traversal": {"source": "../outside.png", "frames": 60},
            "truncated": {"source": "bad.mp4", "frames": 60},
            "missing": {"source": "logo.png"},
            "null": {"source": "logo.png", "frames": None},
            "boolean": {"source": "logo.png", "frames": True},
            "zero": {"source": "logo.png", "frames": 0},
            "spaces": {"source": "logo.png", "frames": 30, "caption": "a"+" "*180},
            "late": {"source": "logo.png", "frames": 30, "caption": "a", "caption_frames": [1, 31]},
            "reverse": {"source": "logo.png", "frames": 30, "caption": "a", "caption_frames": [12, 2]},
            "fraction": {"source": "logo.png", "frames": 1.5},
            "negative": {"source": "clip.mp4", "start": -1, "frames": 60},
            "long_pip": {"source": "clip.mp4", "frames": 60,
                         "pip": {"source": "logo.png", "frames": 61}},
        }.items():
            with self.subTest(name=name):
                self.render([scene], name, succeeds=False)
        for frames in (119, 121):
            with self.subTest(audio_mismatch=frames):
                self.render([{"source": "logo.png", "frames": frames}],
                            f"audio{frames}", audio="sound.wav", succeeds=False)


if __name__ == "__main__":
    unittest.main()
