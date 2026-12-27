"""Deterministic relief drives on synthetic PCM. No GL context required."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio import portrait


def tone(hz):
    return (12000 * np.sin(2 * np.pi * hz * np.arange(1600) / 48000)).astype("<i2")


class Relief(unittest.TestCase):
    def test_pause_between_vowels_and_odd_tail(self):
        pcm = np.concatenate([tone(300), np.zeros(1600, dtype="<i2"), tone(300), tone(300)[:800]])
        # The original, shared neural input remains intentionally ungated.
        self.assertGreater(portrait.controls(pcm, 7)[1][0], 0.)
        moves = portrait.relief_controls(pcm, 7)
        self.assertEqual(len(moves), 4)
        self.assertEqual(moves[1], (0., 0.))
        self.assertGreater(moves[3][0], 0.)
        self.assertTrue(all(0 <= r <= j <= 1 for j, r in moves))
        with self.assertRaises(ValueError):
            portrait.relief_controls(pcm[:-1], 7)

    def test_rounding_damps_fast_spectral_changes(self):
        pcm = np.concatenate([tone(300), tone(3000)] * 6)
        raw = np.array(portrait.controls(pcm, 24))
        relief = np.array(portrait.relief_controls(pcm, 24))
        np.testing.assert_allclose(raw[:, 0], relief[:, 0])
        variation = lambda values: np.abs(np.diff(values[:, 1])).sum()
        self.assertLess(variation(relief), variation(raw) / 2)

    def test_head_does_not_bob_at_jaw_rate(self):
        moves = [(0., 0.), (1., .2)] * 30
        pitch = [p for _, p, _ in portrait.head_poses(moves, 0)]
        self.assertEqual(len(pitch), len(moves))
        self.assertLess(max(abs(np.diff(pitch))), .006)

    def test_global_clock_and_blink_spacing(self):
        rest = [(0., 0.)] * 900
        full = list(portrait.head_poses(rest, 0))
        split = list(portrait.head_poses(rest[:50], 0)) + list(portrait.head_poses(rest[50:], 100))
        self.assertEqual(split, full)
        blink = [b for _, _, b in full]
        self.assertTrue(all(0 <= value <= 1 for value in blink))
        starts = [i for i in range(1, len(blink)) if blink[i-1] < .95 <= blink[i]]
        self.assertGreaterEqual(len(starts), 7)
        self.assertGreater(len(set(np.diff(starts))), 1)
        self.assertTrue(all(60 < span < 150 for span in np.diff(starts)))
        self.assertEqual(next(portrait.head_poses(rest, 101))[2], portrait.blink_at(101/60))
