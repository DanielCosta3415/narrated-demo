"""Contract checks for the importer. Synthetic files do not test codecs."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
from tutorial_slides import prepare, digest, save


class Tutorial(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        for name in ["final.mp4", "master.mp4", "slide.png"]:
            (root/name).write_bytes(name.encode())
        with wave.open(str(root/"narration.wav"), "wb") as stream:
            stream.setparams((1, 2, 48000, 0, "NONE", ""))
            stream.writeframes(bytes(3*48000*2))
        self.timeline = dict(schema_version=1, duration=3,
            parts=[dict(lead=1, visual_duration=1,
                        utterances=[{"phase": x} for x in ("before","during","after")])],
            captions=[dict(start=i, end=i+.5, text=f"Cena {i}") for i in range(3)])
        save(root/"manifest.json", dict(status="pass", config=dict(width=1920,height=1080,fps=60),
                                        output_sha256=digest(root/"final.mp4")))
        self.write_timeline()
        self.target = root/"converted"

    def write_timeline(self):
        save(self.root/"timeline.json", self.timeline)
        signature = hashlib.sha256(json.dumps(self.timeline, sort_keys=True, ensure_ascii=False).encode())
        save(self.root/"qa.json", dict(technical=dict(status="pass"),
             sha256=digest(self.root/"final.mp4"), timeline_sha256=signature.hexdigest()))

    def convert(self):
        prepare(self.root, self.root/"slide.png", self.root/"slide.png", self.target)

    def test_frames(self):
        self.convert()
        doc = json.loads((self.target/"project.json").read_text(encoding="utf8"))
        self.assertEqual([scene["frames"] for scene in doc["scenes"]], [60]*3)
        self.assertEqual(doc["scenes"][1]["start"], 60)
        self.assertEqual(doc["scenes"][2]["caption_frames"], [0, 30])
        with self.assertRaises(ValueError):
            self.convert()

    def test_mismatched_final(self):
        (self.root/"final.mp4").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.convert()
        self.assertFalse(self.target.exists())

    def test_cue_crosses_boundary(self):
        self.timeline["captions"][0]["end"] = 1.5
        self.write_timeline()
        with self.assertRaises(ValueError):
            self.convert()
        self.assertFalse(self.target.exists())

    def test_stale_timeline(self):
        self.timeline["duration"] = 3.1
        save(self.root/"timeline.json", self.timeline)
        with self.assertRaises(ValueError):
            self.convert()
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
