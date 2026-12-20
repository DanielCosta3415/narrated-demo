"""Frame-level contracts for optional PT-BR direction."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/narrated-demo/app"))
sys.path.insert(0, str(ROOT/"tools"))
import cadence
import check_cadence
import check_ptbr_sync
import ptbr_motion
import ptbr_show


REST = (0.,)*10
TRACK = [dict(start_frame=0, events=[[150], [350], [1200], [1520]], questions=[])]


class Cadence(unittest.TestCase):
    def test_prominent_beat_wins_and_questions_have_priority(self):
        cues = [REST]*150
        for i, level in ((20, .63), (42, .98), (105, .72)):
            cues[i] = (*REST[:6], 1., 0., level, -.5)
        accents = cadence._accents(cues, [])
        self.assertEqual([int(t*30) for t, *_ in accents], [42, 105])
        self.assertGreater(accents[0][1], accents[1][1])
        remaining, = cadence._accents(cues, [1.1])
        self.assertEqual(remaining[:2], accents[1][:2])
        self.assertEqual(cadence._accents([REST]*60, []), [])

    def test_pause_and_continuity_across_odd_cut(self):
        tracks = [dict(start_frame=0, events=[[300], [450]], questions=[]),
                  dict(start_frame=61, events=[[380], [600]], questions=[])]
        cues = [REST]*75
        result = cadence.schedule(tracks, cues)
        self.assertEqual(result, cadence.schedule(tracks, cues))
        self.assertEqual(len(result), len(cues))
        controls = np.array(result)[:, 10:]
        self.assertLess(abs(controls[:, 1]).argmax(), controls[:, -1].argmax())
        self.assertGreater(controls[30, -1], .3)
        self.assertLess(abs(controls[42, 1]), .06)
        self.assertLess(abs(np.diff(controls[:, -1])).max(), .1)
        loud = cadence.schedule(tracks, [(*REST[:8], .8, 0.)]*75)
        self.assertFalse(any(c[-1] for c in loud))

    def test_question_lead_blink_and_lip_invariance(self):
        tracks = [dict(TRACK[0], questions=[1200])]
        cues = [(.53, -.2, .3, .4, 1., .5, .62, .12, 0., .3)]*75
        values = cadence.schedule(tracks, cues)
        self.assertLess(np.argmax([c[10] for c in values]), np.argmax([c[-3] for c in values]))
        self.assertGreater(max(c[-3] for c in values), .75)
        for i, cue in enumerate(values):
            self.assertEqual(cue[:10], cues[i])
            self.assertTrue(all(0 <= x <= 1 for x in cue[-3:]))
            base, driven = np.zeros((2, 1, 21, 3))
            ptbr_motion.express(i/30, cues[i], base)
            cadence.express(i/30, cue, driven)
            ids = [11, 13, 14, 15, 16, 17, 19, 20]
            np.testing.assert_array_equal(driven[:, ids], base[:, ids])

    def test_invalid_input(self):
        for bad in ([], [(0.,)*9], [(float("nan"),)*10], [REST]*10):
            with self.assertRaises(ValueError):
                cadence.schedule(TRACK, bad)
        for events in ([], [[200], [150]]):
            with self.assertRaises(ValueError):
                cadence.schedule([dict(TRACK[0], events=events)], [REST]*75)

    def test_pause_threshold_is_exact_even_after_odd_scene_cut(self):
        for start in (0, 1, 7):
            for gap in (479, 480, 481):
                tracks = [dict(start_frame=start, events=[[252], [652], [652+gap]], questions=[])]
                rows = cadence.schedule(tracks, [REST]*110)
                self.assertEqual(any(c[-1] for c in rows), gap >= 480)

    def test_longer_panel_delay(self):
        frames = np.random.default_rng(4).normal(size=(528, 8))
        self.assertEqual(check_ptbr_sync.composite_lag(frames, np.roll(frames, 2, axis=0)), (2, 0))
        for length in (1055, 1056):
            panel = np.repeat(frames, 2, axis=0)[:length]
            for shift in (-1, 0, 1):
                measured = check_cadence.panel_lag(frames, np.roll(panel, shift, axis=0))
                self.assertEqual(measured, (shift, 0))
            with self.assertRaises(ValueError):
                check_cadence.panel_lag(frames[:-1], panel)

    def test_incompatible_direction_rejected_before_reading_plan(self):
        with self.assertRaisesRegex(ValueError, "only one direction"):
            ptbr_show.build(*([None]*8), gestures=True, cadence=True)

    def test_untrusted_delivery_rejected_before_decoding(self):
        import tempfile
        import studio
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"delivery").mkdir()
            file = root/"delivery/manifest.json"
            studio.save(file, dict(host=dict(motion="ptbr_shoulders_v1")))
            with self.assertRaisesRegex(ValueError, "Unexpected delivery"):
                check_cadence.checked(root, "0"*64, "ptbr_cadence_v1")
            with self.assertRaisesRegex(ValueError, "Wrong motion"):
                check_cadence.checked(root, studio.digest(file), "ptbr_cadence_v1")
