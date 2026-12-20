"""Synthetic-only contract tests, no weights or DirectML required."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import hybrid
import neural_face as face
import studio


class FaceTests(unittest.TestCase):
    def test_wrong_reference_before_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ref = root/"wrong.png"
            ref.write_bytes(b"not a fixture")
            with patch.object(studio, "tools") as tools, self.assertRaisesRegex(ValueError, "Unapproved"):
                face.build(root, ref, ref, root/"out", ref, 1)
            tools.assert_not_called()
            self.assertFalse((root/"out").exists())
            with self.assertRaisesRegex(ValueError, "destination"):
                face.build(root, ref, ref, root, ref, 1)
            with self.assertRaisesRegex(ValueError, "adapter"):
                face.build(root, ref, ref, root/"out", ref, -1)
            for model in face.MODELS.values():
                with self.assertRaises(ValueError):
                    face.checked(ref, model, 1024)
            with self.assertRaises(ValueError):
                face.checked(ref, face.MASTER, 1024)

    def test_speech_silence_and_spectrum(self):
        import numpy as np
        t = np.arange(1600*5)/48000
        silence = np.zeros_like(t)
        signal = np.concatenate((silence, np.sin(2*np.pi*300*t),
                                 np.sin(2*np.pi*2100*t), silence))
        cues = face.controls((signal*15000).astype("<i2"))
        self.assertEqual(len(cues), 20)
        self.assertEqual(cues[0], (0, 0))
        self.assertEqual(cues[-1], (0, 0))
        self.assertGreater(cues[7][0], .9)
        self.assertLess(cues[7][1], 0)
        self.assertGreater(cues[12][1], 0)
        r = face.rotation(12, -20, 31)
        np.testing.assert_allclose(r @ r.T, np.eye(3), atol=1e-6)

    def test_contract_is_separate_and_bound(self):
        record = dict(kind="synthetic_ditto", schema_version=1, width=512, height=512,
                      fps=30, frames=528, sample_rate=48000, audio_samples=844800,
                      audio_sha256=face.MASTER, portrait_sha256=face.PORTRAIT,
                      models=face.MODELS, motion="energy_spectrum", phonetic_lipsync=False,
                      tools=studio.BINARY_HASHES, renderer_sha256=studio.digest(face.__file__),
                      runtime="ort-directml-1.20.1", device=1, elapsed_seconds=9.2,
                      video_sha256="a"*64)
        hybrid.neural_contract(record, face.MASTER, 1056)
        with self.assertRaises(ValueError):
            hybrid.check_host(record, face.MASTER, 1056)
        for key, value in (("width", 512.), ("schema_version", True), ("models", {}),
                           ("renderer_sha256", ""), ("portrait_sha256", "other"),
                           ("debug", "extra"), ("device", -1), ("device", True),
                           ("elapsed_seconds", -42), ("elapsed_seconds", float("inf")),
                           ("video_sha256", "x"*64), ("phonetic_lipsync", True),
                           ("audio_samples", 844799)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                hybrid.neural_contract({**record, key:value}, face.MASTER, 1056)
        for master, frames in (("other", 1056), (face.MASTER, 1055)):
            with self.assertRaises(ValueError):
                hybrid.neural_contract(record, master, frames)
