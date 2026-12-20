"""Synthetic dialogue timing, exclusions and face/volume interface."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import cadence
import dialogue
import ptbr_motion
import ptbr_show


def phrase(gap=520, start=0):
    events = [[ms, "a", "A", "ctc", i] for i, ms in
              enumerate((250, 600, 990, 1500, 1500+gap, 1800+gap))]
    tracks = [dict(start_frame=start, events=events, questions=[1500], duration_ms=2000+gap)]
    cues = [(.6, .1, .4, .3, 0., 0., .3, .5, 0., .2)]*130
    onset = int((start/60+(1500+gap)/1000)*30)
    for i in range(onset, onset+5):
        cues[i] = (*cues[i][:8], .72, .2)
    return tracks, cues


class Dialogue(unittest.TestCase):
    def test_timing_and_face_targets_across_odd_start(self):
        tracks, cues = phrase(start=17)
        before = cadence.schedule(tracks, cues)
        after = dialogue.schedule(tracks, cues)
        self.assertEqual(after, dialogue.schedule(tracks, cues))
        self.assertEqual(len(after), len(cues))
        focus, blink, answer = (np.argmax([c[k] for c in after]) for k in (13, 4, 14))
        self.assertLess(focus, blink)
        self.assertLess(blink, answer)
        self.assertAlmostEqual((answer+.5)/30, 17/60+2.02+.09, delta=1/60)
        self.assertGreater(after[answer][-2], before[answer][-2])
        self.assertLess(after[focus][-2], before[focus][-2])
        for i, (a, b) in enumerate(zip(before, after, strict=True)):
            self.assertTrue(all(0 <= v <= 1 for v in b[-3:]))
            first, second = np.zeros((2, 1, 21, 3), dtype=np.float32)
            cadence.express(i/30, a, first)
            dialogue.express(i/30, b, second)
            np.testing.assert_array_equal(first[:, [14,17,19,20]], second[:, [14,17,19,20]])

    def test_no_answer_without_quiet_gap_or_after_cut(self):
        tracks, cues = phrase()
        loud = [(*c[:8], .8, c[-1]) for c in cues]
        self.assertFalse(dialogue.turns(tracks, loud))
        tracks[0]["events"] = tracks[0]["events"][:4]
        tracks.append(dict(start_frame=110, events=[[200, "a", "A", "ctc", 0]], questions=[]))
        self.assertFalse(dialogue.turns(tracks, cues))
        old = cadence.schedule(tracks, cues)
        for i, b in enumerate(dialogue.schedule(tracks, cues)):
            self.assertEqual((*b[:13], *b[-3:]), old[i])
            x, y = np.zeros((2, 1, 21, 3))
            self.assertEqual(cadence.express(i/30, old[i], x), dialogue.express(i/30, b, y))
            np.testing.assert_array_equal(x, y)

    def test_thresholds_and_nearby_blink(self):
        for gap in (179, 180, 429, 430, 1250, 1251):
            tracks, cues = phrase(gap)
            turns = dialogue.turns(tracks, cues)
            self.assertEqual(len(turns), int(180 <= gap <= 1250))
            if turns:
                self.assertEqual(turns[0][3], gap >= 430)
        tracks, cues = phrase()
        cues[90] = (*cues[90][:4], 1., *cues[90][5:])
        self.assertFalse(dialogue.turns(tracks, cues)[0][3])
        tracks[0]["questions"].append(2020)
        self.assertFalse(dialogue.turns(tracks, cues))

    def test_bad_anchor_and_mixed_modes(self):
        tracks, cues = phrase()
        tracks[0]["questions"] = [1555]
        with self.assertRaisesRegex(ValueError, "Unanchored"):
            dialogue.schedule(tracks, cues)
        for options in (dict(dialogue=True, gestures=True), dict(dialogue=True, cadence=True),
                        dict(dialogue=1)):
            with self.assertRaisesRegex(ValueError, "only one direction"):
                ptbr_show.build(*([None]*8), **options)

    def test_clipped_answer_does_not_borrow_next_scene_energy(self):
        tracks, cues = phrase()
        tracks[0]["events"].pop()
        tracks[0]["duration_ms"] = 2133
        for i in range(60, 64):
            cues[i] = (*cues[i][:8], .2, 0.)
        quiet = dialogue.turns(tracks, cues[:64]+[(0.,)*10]*15)
        loud = dialogue.turns(tracks, cues[:64]+[(*(0.,)*8, 1., 0.)]*15)
        self.assertFalse(quiet)
        self.assertEqual(quiet, loud)
        short = dialogue.schedule(tracks, cues[:64])
        self.assertLess(short[-1][14], .08)
        self.assertLess(short[-1][-2], .08)

    def test_smoothing_cannot_import_energy_from_next_scene(self):
        for length in (2100, 2334):
            tracks, _ = phrase()
            tracks[0]["events"].pop()
            tracks[0]["duration_ms"] = length
            size = round(length*.03)
            tracks.append(dict(start_frame=2*size, duration_ms=1400, questions=[],
                               events=[[200, "a", "A", "ctc", 0]]))
            outputs = []
            for level in (0., 1.):
                envelope = [(0., 0.)]*60+[(.2, 0.)]*(size-60)+[(level, 0.)]*42
                cues = ptbr_motion.choreography(tracks, envelope)
                outputs.append(dialogue.turns(tracks, cues))
            self.assertEqual(outputs[0], outputs[1])
            self.assertEqual(bool(outputs[0]), length == 2334)

    def test_skipped_reply_does_not_reserve_blink(self):
        first = dict(start_frame=0, duration_ms=2100, questions=[1512],
                     events=[[1512, "a", "A", "ctc", 0], [2032, "a", "A", "ctc", 1]])
        second = dict(start_frame=126, duration_ms=2500, questions=[632],
                      events=[[632, "a", "A", "ctc", 0], [1152, "a", "A", "ctc", 1]])
        cues = [(0.,)*10]*138
        cues[97:103] = [(*(0.,)*8, .6, 0.)]*6
        expected = dialogue.turns([second], cues)
        self.assertTrue(expected[0][3])
        self.assertEqual(dialogue.turns([first, second], cues), expected)
