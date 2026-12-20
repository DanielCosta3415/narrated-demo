"""Procedural performance controls. No neural inference or media required."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
import check_gestures
import upper_body as body
import ptbr_motion


class UpperBody(unittest.TestCase):
    def test_edge_positions_and_flat_control(self):
        # Independent step edges, including the opposite contrast at screen right.
        frame = np.zeros((128, 512, 3), dtype=np.uint8)
        stack = np.broadcast_to(frame, (244, *frame.shape))
        with self.assertRaises(ValueError):
            check_gestures.edges(stack)
        frame[44:, 38:50, 0] = 90
        frame[:48, 445:457, 0] = 75
        frame[80:, 245:257, 0] = 180
        detected = check_gestures.edges(stack)
        for name, expected in (("left",404), ("right",408), ("collar",440)):
            self.assertTrue(np.all(abs(detected[name]-expected) <= 2))

    def test_volume_is_local_and_never_accumulates(self):
        y = np.arange(64, dtype=np.float32)
        base = np.broadcast_to(y[None, None, None, :, None], (1, 32, 16, 64, 64))
        self.assertIs(body.volume(base, (0, 0, 0)), base)
        left = body.volume(base, (1, 0, 0))
        np.testing.assert_array_equal(left, body.volume(base, (1, 0, 0)))
        np.testing.assert_array_equal(left[:, :, :, :40], base[:, :, :, :40])
        np.testing.assert_array_equal(left[..., 32:], base[..., 32:])
        self.assertGreater(left[0, 0, 8, 52, 2], 53)
        right = body.volume(base, (0, 1, 0))
        np.testing.assert_allclose(right, left[..., ::-1], atol=1e-5)
        self.assertEqual(right.dtype, np.float32)
        chest = body.volume(base, (0, 0, 1))
        self.assertGreater(chest[0, 0, 8, 52, 32], 52)
        self.assertNotEqual(chest[0, 0, 2, 52, 32], chest[0, 0, 12, 52, 32])

    def test_invalid_controls(self):
        base = np.broadcast_to(0., (1, 32, 16, 64, 64))
        for v in (-.01, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                body.volume(base, (v, 0, 0))
        with self.assertRaises(ValueError):
            body.volume(base[..., :32], (0, 0, 0))
        with self.assertRaises(ValueError):
            body.schedule([], [])

    def test_question_lead_and_unchanged_lip_targets(self):
        cues = [(0., 0., 0., 1., 0., 0., 0., 0., .45, .1)]*120
        tracks = [dict(start_frame=60, events=[[450], [1000]], questions=[1000])]
        result = body.schedule(tracks, cues)
        self.assertEqual(result, body.schedule(tracks, cues))
        self.assertEqual(len(result), 120)
        self.assertLess(np.argmax([c[-3] for c in result]), 60)
        self.assertGreater(result[56][-3], .8)
        self.assertGreater(result[58][-2], .65)
        self.assertTrue(all(0 <= v <= 1 for c in result for v in c[10:]))
        self.assertGreater(result[39][-1], .9)
        old, new = np.zeros((2, 1, 21, 3))
        ptbr_motion.express(1.85, cues[55], old)
        body.express(1.85, result[55], new)
        self.assertLess(new[0, 2, 1], old[0, 2, 1])
        np.testing.assert_array_equal(old[:, [14, 17, 19, 20]], new[:, [14, 17, 19, 20]])
