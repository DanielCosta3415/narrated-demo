"""Acoustic motion contract tests without model execution."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import hybrid
import neural_face as face
import studio
import visemes as v


class Motion(unittest.TestCase):
    def test_viseme_classes_and_bad_input(self):
        self.assertEqual(set(map(v.classify, "pfɑɛioʊʃstkr")), set(v.SHAPES))
        for token in ("b", "m", "p"):
            self.assertEqual(v.classify(token), "MBP")
        self.assertEqual(v.classify("ɐ̃ʊ̃"), "A")
        for track in ([], [[0, ""]], [[-1, "m"]], [[17600, "a"]],
                      [[120, "x"]], [[100, "b"], [100, "p"]], [[False, "a"]]):
            with self.subTest(track=track), self.assertRaises(ValueError):
                v.timeline(track)

    def test_seal_round_spread_and_silence(self):
        events = v.timeline([[250, "a"], [550, "m"], [850, "i"], [1150, "u"],
                             [1450, "v"], [7790, "p"]])
        self.assertEqual(len(events), 6)
        cues = v.drive(events, [(1., 0.)]*528)
        self.assertEqual(cues[16][0], 0)
        self.assertGreater(cues[7][0], .95)
        self.assertGreater(cues[25][1], .8)
        self.assertLess(cues[34][1], -.8)
        self.assertGreater(cues[43][2], .95)
        silent = v.drive(events, [(0., 0.)]*528)
        self.assertTrue(all(c[:3] == (0., 0., 0.) for c in silent))
        delta = np.zeros((1, 21, 3))
        self.assertTrue(np.isfinite(v.express(2.68, silent[80], delta)).all())
        self.assertGreater(delta[0, 11, 1], .018)

    def test_track_binding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"phones.json"
            events = v.timeline([[250, "a"], [550, "p"]])
            self.assertIn([7790, "p", "MBP", "script"], events)
            studio.save(path, dict(audio_sha256=face.MASTER, events=events))
            record = dict(kind="synthetic_ditto", schema_version=1, width=512, height=512,
                          fps=30, frames=528, sample_rate=48000, audio_samples=844800,
                          audio_sha256=face.MASTER, portrait_sha256=face.PORTRAIT,
                          models=face.MODELS, motion="ctc_visemes_v1", phonetic_lipsync=True,
                          tools=studio.BINARY_HASHES, renderer_sha256=studio.digest(face.__file__),
                          runtime="ort-directml-1.20.1", device=1, elapsed_seconds=9.2,
                          video_sha256="a"*64, phones_sha256=studio.digest(path),
                          driver_sha256=studio.digest(v.__file__), vocabulary=v.VOCAB,
                          phone_model=v.GRAPH)
            with self.assertRaisesRegex(ValueError, "Unapproved phone"):
                hybrid.neural_contract(record, face.MASTER, 1056, folder)
            with patch.object(hybrid, "APPROVED_TRACK", studio.digest(path)):
                hybrid.neural_contract(record, face.MASTER, 1056, folder)
                for key in ("phone_model", "driver_sha256", "phones_sha256", "vocabulary"):
                    with self.assertRaises(ValueError):
                        hybrid.neural_contract({**record, key:""}, face.MASTER, 1056, folder)
            events[0][2] = "MBP"
            studio.save(path, dict(audio_sha256=face.MASTER, events=events))
            record["phones_sha256"] = studio.digest(path)
            with patch.object(hybrid, "APPROVED_TRACK", studio.digest(path)), self.assertRaises(ValueError):
                hybrid.neural_contract(record, face.MASTER, 1056, folder)
