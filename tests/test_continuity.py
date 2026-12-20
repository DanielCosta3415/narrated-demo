"""Offline filtering on Dora's native 30 Hz clock."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/narrated-demo/app"))
sys.path.insert(0, str(ROOT/"tools"))
import cadence
import check_continuity
import continuity
import dialogue
import posture
import replies
import upper_body


class Continuity(unittest.TestCase):
    def test_center_and_edges(self):
        for radius in (2, 3, 5):
            pulse = np.zeros((21, 1))
            pulse[10] = 1.
            out = continuity.smooth(pulse, radius)
            self.assertEqual(out.argmax(), 10)
            self.assertLess(out.max(), .6)
            self.assertAlmostEqual(out.sum(), 1.)
            np.testing.assert_allclose(out, out[::-1])
            np.testing.assert_allclose(continuity.smooth(np.ones((1, 3)), radius), 1.)

    def test_invalid_and_mismatched(self):
        driver = posture.wrap(cadence.express)
        for rows in ([], [(0.,)*16], [(np.nan,)*18], [(0.,)*18]*1801):
            with self.assertRaises(ValueError):
                continuity.prepare(rows, driver)
        row = (0.,)*18
        _, express = continuity.prepare([row], driver)
        for time, cue in ((-.01, row), (1., row), (0., (1.,)*18)):
            with self.assertRaises(ValueError):
                express(time, cue, np.zeros((1, 21, 3)))

    def test_actual_modes(self):
        tracks = [dict(start_frame=0, duration_ms=2500, questions=[1232],
                       events=[[t, "a", "A", "ctc", i] for i, t in
                               enumerate((300, 1232, 1812))])]
        cues = [(.6, .2, .1, .2, float(i == 34), .1, .3, .25,
                 .85 if i in (12, 54) else 0., -.35) for i in range(75)]
        for mode in (upper_body, cadence, dialogue, replies):
            with self.subTest(mode=mode.__name__):
                args = (["Tudo bem? Sim."],) if mode is replies else ()
                rows = posture.schedule(tracks, mode.schedule(tracks, cues, *args))
                driver = posture.wrap(mode.express)
                candidate = continuity.prepare(rows, driver)
                before, after = check_continuity.measure(((rows, driver), candidate))
                self.assertLess(after["lean"], before["lean"])
                self.assertLess(after["brow"], before["brow"])
                self.assertLess(after["pose"], before["pose"])
                np.testing.assert_array_equal(np.array(candidate[0])[:, :10], cues)
                for i, row in enumerate(rows):
                    source = np.linspace(-.02, .02, 63, dtype=np.float32).reshape(1, 21, 3)
                    result = source.copy()
                    driver(i/30, row, source)
                    candidate[1](i/30, candidate[0][i], result)
                    lips = [14, 17, 19, 20]
                    lids = [11, 13, 15, 16]
                    np.testing.assert_array_equal(source[:, lips], result[:, lips])
                    np.testing.assert_array_equal(source[:, lids, 1], result[:, lids, 1])

    def test_detect_changed_lip(self):
        rows = [(0.,)*18]*5
        def unchanged(t, row, delta):
            return 0., 0., 0.
        def changed(t, row, delta):
            delta[0, 14, 0] = .01
            return unchanged(t, row, delta)
        with self.assertRaisesRegex(ValueError, "Changed lip"):
            check_continuity.measure(((rows, unchanged), (rows, changed)))
        def erased(t, row, delta):
            delta.fill(0)
            return unchanged(t, row, delta)
        with self.assertRaisesRegex(ValueError, "Changed lip"):
            check_continuity.measure(((rows, unchanged), (rows, erased)))
