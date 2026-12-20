"""Quiet return controls on the synthetic 30 Hz timeline."""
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
import pause_motion
import posture
import ptbr_show


def fixture():
    tracks = [dict(start_frame=0, events=[[500]]),
              dict(start_frame=61, events=[[500]])]
    rows = [[0.]*18 for _ in range(90)]
    rows[14][8] = rows[47][8] = .65
    rows[47][9] = -.8
    rows[37][4] = 1.
    return tracks, [tuple(r) for r in rows]


class QuietReturn(unittest.TestCase):
    def test_filter_receipt(self):
        old = dict(continuity="centered_v1", posture="phrase_lean_v1",
                   continuity_sha256=check_continuity.digest(continuity.__file__))
        new = dict(old, recovery="quiet_return_v1",
                   recovery_sha256=check_continuity.digest(pause_motion.__file__))
        self.assertEqual(check_continuity.validate_filter(old, new, True),
                         {"recovery", "recovery_sha256"})
        for a, b, mode in ((new, old, True), (old, new, False), (old, old, True),
                           (old, dict(new, recovery_sha256="0"*64), True)):
            with self.assertRaises(ValueError):
                check_continuity.validate_filter(a, b, mode)

    def test_separate_takes_and_native_clock(self):
        tracks, rows = fixture()
        self.assertEqual(pause_motion.pauses(tracks, rows), [(46, 1., -1)])
        driver = posture.wrap(cadence.express)
        changed, express = pause_motion.prepare(tracks, rows, driver)
        self.assertEqual(rows[:26], changed[:26])
        self.assertEqual(rows[68:], changed[68:])
        self.assertTrue(np.all(np.asarray(changed)[:, 13:16] <= 1))
        self.assertEqual(np.argmax(np.array(changed)[:,15]), 42)
        self.assertLess(np.argmax(np.array(changed)[:,14]), np.argmax(np.array(changed)[:,13]))
        self.assertLess(changed[47][16], 0.)
        old, new = continuity.prepare(rows, driver), continuity.prepare(changed, express)
        check_continuity.measure((old, new))
        for i in (37, 44):
            a, b = np.zeros((2, 1, 21, 3), np.float32)
            old[1](i/30, old[0][i], a)
            new[1](i/30, new[0][i], b)
            if i == 37:
                np.testing.assert_array_equal(a[:, [11, 13, 15, 16]], b[:, [11, 13, 15, 16]])
            else:
                self.assertLess(b[0,7,1], a[0,7,1])

    def test_requires_quiet_and_speech_on_both_sides(self):
        for index, level in ((14, 0.), (47, 0.), (35, .18)):
            tracks, rows = fixture()
            rows[index] = (*rows[index][:8], level, *rows[index][9:])
            out, driver = pause_motion.prepare(tracks, rows, cadence.express)
            self.assertIs(out, rows)
            self.assertIs(driver, cadence.express)

    def test_threshold_and_spacing(self):
        tracks, rows = fixture()
        rows[30] = rows[47]
        for ms, n in ((919, 0), (920, 1)):
            events = [[500], [ms]]
            self.assertEqual(len(pause_motion.pauses([dict(start_frame=0, events=events)], rows)), n)
        rows[31] = rows[47]
        events = [[500], [1000], [1517]]
        self.assertEqual(len(pause_motion.pauses([dict(start_frame=0, events=events)], rows)), 1)

    def test_bad_inputs_and_modes(self):
        tracks, rows = fixture()
        for invalid in ([], [(0.,)*17], [(float("inf"),)*18], rows*21):
            with self.assertRaises(ValueError):
                pause_motion.pauses(tracks, invalid)
        for events in ([], [[800], [700]], [[3001]]):
            with self.assertRaises(ValueError):
                pause_motion.pauses([dict(start_frame=0, events=events)], rows)
        for mode in ("gestures", "replies", "dialogue"):
            with self.assertRaisesRegex(ValueError, "requires cadence"):
                ptbr_show.build(*([None]*8), recovery=True, **{mode: True})
