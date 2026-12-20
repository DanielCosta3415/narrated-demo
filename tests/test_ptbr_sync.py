"""Temporal controls independent of the render process."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import check_ptbr_sync as sync
import ptbr_motion as motion


class TemporalChecks(unittest.TestCase):
    def test_shifted_pcm_and_unrelated_signal(self):
        rng = np.random.default_rng(19)
        for size in (48000, 96000, 390400):
            x = rng.normal(size=size)
            for shift in (-4800, 0, 4800):
                self.assertEqual(sync.lag(x, np.roll(x, shift)), (shift, 1.0))
        for invalid in (np.zeros_like(x), rng.normal(size=len(x)), x[:-1]):
            with self.assertRaises(ValueError):
                sync.lag(x, invalid)

    def test_video_shift_and_static_control(self):
        pixels = np.random.default_rng(22).normal(size=(244, 20))
        for shift in (-3, 0, 3):
            self.assertEqual(sync.composite_lag(pixels, np.roll(pixels, shift, axis=0)), (shift, 0))
        with self.assertRaises(ValueError):
            sync.composite_lag(pixels*0, pixels*0)
        with self.assertRaises(ValueError):
            sync.composite_lag(pixels, pixels[1:])

    def test_ambiguous_and_missing(self):
        result = sync.release_report([None, 34, 80, 96, 141], moderate=[34, 96])
        self.assertEqual(result["measured"], 4)
        self.assertEqual(result["mean_absolute_ms"], 7.8)
        self.assertEqual(result["events"][0]["status"], "unresolved")
        self.assertEqual(result["events"][1]["confidence"], "moderate")
        self.assertGreater(result["events"][1]["interval_ms"][1], 0)
        for invalid in ([None]*5, [None]*4, [True]*5, [244]*5):
            with self.assertRaises(ValueError):
                sync.release_report(invalid)

    def test_pitch_contrast_and_silence(self):
        t = np.arange(1600*18)/48000
        pcm = np.concatenate([8000*np.sin(2*np.pi*f*t) for f in (160, 280)])
        contour = motion.intonation(pcm)
        self.assertEqual(len(contour), 36)
        self.assertLess(contour[8], -.4)
        self.assertGreater(contour[25], .4)
        self.assertFalse(motion.intonation(np.zeros(1600*8)).any())
        with self.assertRaises(ValueError):
            motion.intonation(pcm[:-1])

    def test_stop_releases_before_nasal(self):
        def at(symbol):
            track = dict(start_frame=0, events=[[150,symbol,"MBP","ctc",0],
                         [210,"a","A","ctc",0]], questions=[], duration_ms=400)
            return motion.choreography([track], [(1., 0.)]*12)
        self.assertEqual(at("b")[4][0], 0)
        self.assertGreater(at("p")[5][0], at("m")[5][0])
        self.assertEqual(at("m")[4][0], 0)
