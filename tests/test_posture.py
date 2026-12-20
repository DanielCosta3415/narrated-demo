"""Synthetic controls for the optional posture layer and paired patch QA."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/narrated-demo/app"))
sys.path.insert(0, str(ROOT/"tools"))
import check_cadence
import cadence
import dialogue
import posture
import replies
import upper_body


class Posture(unittest.TestCase):
    def test_short_take_cannot_suppress_next_accent(self):
        rows = [(0.,)*15]*90
        rows[10] = rows[31] = (*(0.,)*8, .95, *(0.,)*6)
        first = dict(start_frame=0, events=[[350]])
        next_take = dict(start_frame=40, events=[[150], [1200]])
        seq = posture.schedule([first, next_take], rows)
        self.assertEqual(seq, posture.schedule([next_take], rows))
        self.assertEqual(len(seq), len(rows))
        lean, focus = np.array(seq)[:, -2:].T
        self.assertGreater(lean.max(), .7)
        self.assertEqual(lean.argmax()-focus.argmax(), 7)
        self.assertEqual(lean[0], lean[-1])
        self.assertLess(abs(np.diff(lean)).max(), .08)
        self.assertFalse(any(q[-2] for q in posture.schedule([first], rows)))

    def test_invalid_and_silent(self):
        rows = [(0.,)*15]*30
        for events in ([], [[300], [100]], [[0], [1200]]):
            with self.assertRaises(ValueError):
                posture.schedule([dict(start_frame=0, events=events)], rows)
        silent = posture.schedule([dict(start_frame=0, events=[[100], [900]])], rows)
        self.assertFalse(np.any(silent))

    def test_wrapped_modes_and_blink(self):
        for size in (15, 16, 18, 21):
            base = (*(0.,)*4, 1., *(0.,)*(size-5))
            def driver(t, cue, delta):
                self.assertEqual(cue, base)
                delta[0, 19, 1] = .1
                return 0., 0., 0.
            values = np.zeros((1, 21, 3))
            pose = posture.wrap(driver)(1., (*base, -.5, .8), values)
            self.assertLess(pose[1], 0)
            self.assertLess(values[0, 3, 1], 0)
            self.assertEqual(values[0, 19, 1], .1)
            self.assertFalse(values[:, [11, 13, 14, 15, 16, 17, 20]].any())

    def test_volume_is_bounded_and_depth_dependent(self):
        x = np.arange(64, dtype=np.float32)
        base = np.broadcast_to(x, (1, 32, 16, 64, 64))
        self.assertIs(posture.volume(base, (0.,)*5), base)
        for lean in (-1., 1.):
            shifted = posture.volume(base, (0., 0., 0., lean, 0.))
            np.testing.assert_array_equal(shifted[:, :, :, :42], base[:, :, :, :42])
            self.assertNotEqual(shifted[0, 0, 1, 54, 30], shifted[0, 0, 13, 54, 30])
            self.assertGreater((30-shifted[0, 0, 8, 54, 30])*lean, .6)
        for v in (-1.1, 1.01, float("nan")):
            with self.assertRaises(ValueError):
                upper_body.volume(base, (0.,)*3, lean=v)

    def test_actual_drivers_preserve_lips(self):
        tracks = [dict(start_frame=0, duration_ms=2500, questions=[1232],
                       events=[[t, "a", "A", "ctc", i] for i, t in
                               enumerate((300, 1232, 1812))])]
        cues = [(.6, .2, .1, .2, 0., .1, .3, .25, 0., 0.)]*75
        for i in (12, 54, 55):
            cues[i] = (*cues[i][:8], .8, -.35)
        for mode in (upper_body, cadence, dialogue, replies):
            args = (["Tudo bem? Sim."],) if mode is replies else ()
            base = mode.schedule(tracks, cues, *args)
            driver = posture.wrap(mode.express)
            rows = posture.schedule(tracks, base)
            self.assertGreater(max(abs(c[-2]) for c in rows), .1)
            for i, row in enumerate(rows):
                a, b = np.zeros((2, 1, 21, 3), dtype=np.float32)
                mode.express(i/30, base[i], a)
                driver(i/30, row, b)
                ids = [14, 17, 19, 20]
                np.testing.assert_array_equal(a[:, ids], b[:, ids])

    def test_paired_shift_and_flat_control(self):
        ref = np.random.default_rng(4).integers(0, 256, (64, 80), dtype=np.uint8)
        self.assertEqual(check_cadence.shift(ref, np.roll(ref, (4,-6), (0,1))), [-6,4])
        unrelated = np.random.default_rng(5).integers(0, 256, ref.shape, dtype=np.uint8)
        for bad in (np.zeros_like(ref), np.roll(ref, 12, 1), unrelated):
            with self.assertRaises(ValueError):
                check_cadence.shift(ref, bad)
