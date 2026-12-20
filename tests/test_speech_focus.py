"""Regression checks for continuous, voiced emphasis on Dora's native grid."""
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
import speech_focus


def fixture(*indices):
    tracks = [dict(start_frame=0, events=[[0], [3000]], questions=[])]
    rows = [[0.]*18 for _ in range(90)]
    for i in indices:
        rows[i][8:10] = [.85, .2]
    return tracks, rows


class SpeechFocus(unittest.TestCase):
    def test_weak_repetition_changes_side_and_leads(self):
        tracks, rows = fixture(20, 59)
        marks = speech_focus.accents(tracks, rows)
        self.assertEqual([(i, side) for i, _, side in marks], [(20, 1), (59, -1)])
        driver = posture.wrap(cadence.express)
        updated, express = speech_focus.prepare(tracks, rows, driver)
        self.assertGreater(updated[20][14], updated[20][13])
        self.assertLess(updated[59][14], updated[59][13])
        before = continuity.prepare(rows, driver)
        after = continuity.prepare(updated, express)
        check_continuity.measure((before, after))
        diff = np.zeros((2, len(rows), 1, 21, 3), dtype=np.float32)
        for n, (cues, act) in enumerate((before, after)):
            for i, cue in enumerate(cues):
                act(i/30, cue, diff[n, i])
        changes = diff[1]-diff[0]
        self.assertEqual(changes[:, 0, 11, 0].argmax(), 15)
        self.assertEqual(changes[:, 0, 7, 1].argmin(), 17)

    def test_endpoint_pose_and_body_after_smoothing(self):
        for index in (9, 45, 81):
            tracks, rows = fixture(index)
            rows[index][8:10] = [1., 1.]
            cues = [tuple(r[:10]) for r in rows]
            raw = posture.schedule(tracks, cadence.schedule(tracks, cues))
            source = pause_motion.prepare(tracks, raw, posture.wrap(cadence.express))
            self.assertEqual(speech_focus.accents(tracks, source[0])[0][0], index)
            a = continuity.prepare(*source)
            b = continuity.prepare(*speech_focus.prepare(tracks, *source))
            for i in (0, 89):
                delta = np.zeros((2, 1, 21, 3), dtype=np.float32)
                self.assertEqual(a[0][i], b[0][i])
                self.assertEqual(a[1](i/30, a[0][i], delta[0]), b[1](i/30, b[0][i], delta[1]))
                np.testing.assert_array_equal(delta[0], delta[1])

    def test_suppression_and_spacing(self):
        for axis, value in ((4, 1.), (5, 1.), (8, .37), (9, 0.)):
            tracks, rows = fixture(30)
            rows[30][axis] = value
            self.assertFalse(speech_focus.accents(tracks, rows))
        tracks, rows = fixture(20, 58)
        rows[20][8] = .95
        self.assertEqual([m[0] for m in speech_focus.accents(tracks, rows)], [20])
        tracks, rows = fixture(15, 45)
        tracks[0]["events"] = [[500], [1500], [3000]]
        self.assertTrue(pause_motion.pauses(tracks, rows))
        self.assertFalse(speech_focus.accents(tracks, rows))

    def test_invalid_modes_and_receipt(self):
        for opt in (dict(emphasis=1), dict(emphasis=True, dialogue=True),
                    dict(emphasis=True, replies=True), dict(emphasis=True, gestures=True)):
            with self.assertRaises(ValueError):
                ptbr_show.build(*([None]*8), **opt)
        digest = check_continuity.digest
        old = dict(continuity="centered_v1", posture="phrase_lean_v1",
                   continuity_sha256=digest(continuity.__file__), recovery="quiet_return_v1",
                   recovery_sha256=digest(pause_motion.__file__))
        new = dict(old, emphasis="speech_focus_v1", emphasis_sha256=digest(speech_focus.__file__))
        validate = check_continuity.validate_filter
        self.assertEqual(validate(old, new, False, True), {"emphasis", "emphasis_sha256"})
        for a, b in ((new, old), (old, old), (old, dict(new, emphasis_sha256="0"*64))):
            with self.assertRaises(ValueError):
                validate(a, b, False, True)
