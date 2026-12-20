"""Synthetic amplitude controls and real optional local encode."""
from array import array
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import presenter as p


class Host(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.wav = self.root/"voz.wav"
        self.target = self.root/"ilustração"
        self.write([0]*p.STEP + [2000, -2000]*(p.STEP//2) + [0]*800)

    def write(self, samples, rate=p.RATE):
        with wave.open(str(self.wav), "wb") as track:
            track.setparams((1, 2, rate, 0, "NONE", ""))
            track.writeframes(array("h", samples).tobytes())

    def test_speech_control_and_partial_block(self):
        size, motion = p.envelope(self.wav)
        self.assertEqual(size, 4000)
        self.assertEqual(len(motion), 3)
        self.assertEqual(motion[::2], [0, 0])
        self.assertGreater(motion[1], .7)
        self.write([0]*3200)
        self.assertEqual(p.envelope(self.wav)[1], [0, 0])

    def test_invalid_pcm(self):
        for samples, rate in ((800, 44100), (0, 48000), (801, 48000)):
            with self.subTest(samples=samples, rate=rate):
                self.write([0]*samples, rate)
                with self.assertRaises(ValueError):
                    p.envelope(self.wav)
        self.write([0]*1600)
        self.wav.write_bytes(self.wav.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            p.envelope(self.wav)

    def test_existing_destination(self):
        self.target.mkdir()
        with self.assertRaises(ValueError):
            p.render(self.wav, self.target, self.root/"missing")
        self.assertTrue(self.target.is_dir())

    def test_interrupt_cleanup(self):
        with patch.object(p, "tools", return_value={"ffmpeg": "unused"}), \
                patch.object(p, "encode", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                p.render(self.wav, self.target, "dummy")
        self.assertEqual(list(self.root.iterdir()), [self.wav])

    @unittest.skipUnless(os.environ.get("STUDIO_RUNTIME"), "Requires verified FFmpeg pair and Pillow")
    def test_real_encoding(self):
        runtime = os.environ["STUDIO_RUNTIME"]
        p.render(self.wav, self.target, runtime)
        meta = json.loads((self.target/"presenter.json").read_text(encoding="utf8"))
        self.assertEqual((meta["frames"], meta["fps"], meta["audio_samples"]), (3, 30, 4000))
        self.assertFalse(meta["phonetic_lipsync"])
        self.assertEqual(meta["audio_sha256"], p.digest(self.wav))
        video = self.target/"presenter.mp4"
        self.assertEqual(meta["video_sha256"], p.digest(video))
        # The illuminated upper teeth must only appear during the loud block.
        raw = p.run(p.tools(runtime)["ffmpeg"], "-i", video, "-vf", "crop=14:4:313:356",
                    "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1")
        stride = 14*4*3
        levels = [sum(raw[i:i+stride])/stride for i in range(0, len(raw), stride)]
        self.assertEqual(len(levels), 3)
        self.assertGreater(levels[1], max(levels[::2])+60)


if __name__ == "__main__":
    unittest.main()
