"""Frame boundaries and protected facial controls in PT-BR narration."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
import check_phrasing
import cadence
import continuity
import narrative
import posture
import ptbr_show


def take(start):
    return dict(start_frame=start, duration_ms=2000, questions=[],
                events=[[100, "a", "A", "ctc", 0], [1700, "i", "I", "ctc", 1]])


BASE = (.35, .15, 0., 0., .3, 0., 0., 0., .7, .3, 0., 0., 0., .4, .4, .3, 0., 0.)
DRIVER = posture.wrap(cadence.express)


def replace(row, index, value):
    return (*row[:index], value, *row[index+1:])


class Narrative(unittest.TestCase):
    def test_isolated_peak_and_protected_neighbors(self):
        rows = [BASE]*60
        rows[30] = replace(BASE, 1, .95)
        new, _ = narrative.prepare([take(0)], rows.copy(), DRIVER)
        self.assertGreater(.95-new[30][1], 0.)
        self.assertLessEqual(.95-new[30][1], .12+1e-12)
        self.assertEqual([i for i, row in enumerate(new) if row != rows[i]], [30])
        self.assertEqual(replace(new[30], 1, .95), rows[30])
        for index, value in ((0, .04), (1, 0.), (1, -.1), (2, .1), (3, .01)):
            for frame in (29, 30, 31):
                with self.subTest(index=index, value=value, frame=frame):
                    protected = rows.copy()
                    protected[frame] = replace(protected[frame], index, value)
                    new, _ = narrative.prepare([take(0)], protected.copy(), DRIVER)
                    self.assertEqual(new[30][1], protected[30][1])

    def test_rising_spread_plateau_and_small_peak(self):
        rows = [BASE]*60
        for i, value in enumerate((.2, .3, .3, .2, .21, .2), 10):
            rows[i] = replace(BASE, 1, value)
        new, _ = narrative.prepare([take(0)], rows.copy(), DRIVER)
        self.assertEqual([i for i, row in enumerate(new) if row != rows[i]], [14])
        self.assertGreaterEqual(new[14][1], .2)
        self.assertLess(new[14][1], .21)

    def test_no_filter_across_adjacent_takes(self):
        for frame in (59, 60):
            with self.subTest(frame=frame):
                rows = [BASE]*120
                rows[frame] = replace(BASE, 1, .95)
                new, _ = narrative.prepare([take(0), take(120)], rows, DRIVER)
                self.assertEqual(new[frame][1], .95)

    def test_second_take_accent_survives_continuity_and_respects_blinks(self):
        rows = [BASE]*180
        rows[63] = replace(BASE, 4, 1.)
        new, act = narrative.prepare([take(0), take(120), take(240)], rows.copy(), DRIVER)
        np.testing.assert_array_equal(np.array(new)[:, :5], np.array(rows)[:, :5])
        base, before = continuity.prepare(rows, DRIVER)
        result, after = continuity.prepare(new, act)
        diff = np.asarray(result)-np.asarray(base)
        np.testing.assert_array_equal(diff[:30], 0.)
        for start, side, other, sign in ((60, 13, 14, -1), (120, 14, 13, 1)):
            opening = diff[start:start+25]
            self.assertGreater(np.max(opening[:, side]), 0.)
            np.testing.assert_array_equal(opening[:, other], 0.)
            self.assertGreater(np.max(sign*opening[:, 16]), 0.)
            np.testing.assert_array_equal(diff[start+40:start+50], 0.)
        changes = []
        for i in range(len(rows)):
            a, b = np.zeros((2, 1, 21, 3), np.float32)
            before(i/30, base[i], a)
            after(i/30, result[i], b)
            np.testing.assert_array_equal(a[:, [14, 17, 19, 20]], b[:, [14, 17, 19, 20]])
            if i == 63:
                np.testing.assert_array_equal(a[:, [11, 13, 15, 16]], b[:, [11, 13, 15, 16]])
            changes.append(b[0]-a[0])
        opening = np.array(changes[60:85])
        self.assertTrue(np.any(opening[:, 11, 0]))
        self.assertTrue(np.any(opening[:, 3, 1] != opening[:, 7, 1]))

    def test_invalid_controls_and_overlapping_takes(self):
        for row in (BASE[:-1], replace(BASE, 1, float("nan"))):
            with self.assertRaises(ValueError):
                narrative.prepare([take(0)], [row]*60, DRIVER)
        with self.assertRaises(ValueError):
            narrative.prepare([take(0), take(119)], [BASE]*120, DRIVER)

    def test_replay_protects_lips_and_lids(self):
        tracks = [take(0), take(120)]
        rows = [BASE]*120
        rows[15] = replace(BASE, 1, .6)
        candidate = narrative.prepare(tracks, rows, DRIVER)
        report = check_phrasing.scene_changes((rows, DRIVER), candidate, tracks)
        self.assertEqual(report["spread_frames"], [15])
        self.assertGreater(report["max_lean"], 0)
        def extra(t, cue, delta):
            if round(t*30) == 15:
                delta[0, 17, 1] += .1
            return candidate[1](t, cue, delta)
        with self.assertRaisesRegex(ValueError, "Unexpected mouth"):
            check_phrasing.scene_changes((rows, DRIVER), (candidate[0], extra), tracks)
        for axis in (0, 1, 2, 3, 4):
            corrupt = rows.copy()
            corrupt[20] = replace(BASE, axis, BASE[axis]+.04)
            with self.assertRaises(ValueError):
                check_phrasing.scene_changes((rows, DRIVER), (corrupt, DRIVER), tracks)

    def test_paired_rgb_order_and_isolation(self):
        tracks = [take(0)]
        rows = [BASE]*60
        rows[25] = replace(BASE, 1, .65)
        candidate = narrative.prepare(tracks, rows, DRIVER)
        qa = check_phrasing.c
        profile = qa.host_profiles.ALEX
        host = dict(kind=profile.kind, portrait_sha256=profile.portrait, device=1)

        def frames(models, photo, planned, device, driver, volume):
            for i, cue in enumerate(planned):
                driver(i/30, cue, np.zeros((1, 21, 3), np.float32))
                yield np.full((512, 512, 3), round(cue[1]*100), dtype=np.uint8)

        with patch.object(qa.neural_face, "checked", return_value=b"fixture"), \
                patch.object(qa.neural_face, "frames", frames):
            result = check_phrasing.lip_peaks((rows, DRIVER), candidate, [25], host, ".", ".")
            self.assertEqual(result, [dict(frame=25, reduction=.12, pixel_mae=12.,
                                           before=100., after=76.)])
            with self.assertRaisesRegex(ValueError, "No isolated"):
                check_phrasing.lip_peaks((rows, DRIVER), candidate, [], host, ".", ".")

    def test_adjacent_rounded_millisecond_boundaries(self):
        for frames in (61, 62, 63, 64):
            first = dict(take(0), duration_ms=round(frames*1000/60),
                         events=[[100, "a", "A", "ctc", 0]])
            rows = [BASE]*((frames+121)//2)
            narrative.prepare([first, take(frames)], rows, DRIVER)
            with self.assertRaises(ValueError):
                narrative.prepare([first, take(frames-1)], rows, DRIVER)

    def test_dialogue_conflict(self):
        with self.assertRaises(ValueError):
            ptbr_show.build(*([None]*8), narrative=True, dialogue=True)
