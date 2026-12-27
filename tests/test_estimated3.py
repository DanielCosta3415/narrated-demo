import unittest
import numpy as np
from studio import estimated, visemes


class Estimated(unittest.TestCase):
    def test_anchor_track_and_rate(self):
        t = np.arange(24000)/24000
        guide = np.sin(2*np.pi*(180+350*t)*t)
        pcm = np.repeat(guide, 2)
        rows = [[0,8000,"closed"], [8000,32000,"round"], [32000,48000,"teeth"]]
        for audio in (pcm, np.repeat(guide, 3)):
            result = estimated.transfer(guide, audio, rows)
            visemes.validate(result, len(audio))
            self.assertEqual(result[-1][1], len(audio))
            self.assertEqual([v[2] for v in result], ["closed", "round", "teeth"])
            self.assertEqual(result[1][0], result[0][1])
        self.assertEqual(estimated.transfer(guide, pcm, rows), rows)

    def test_partial_final_block(self):
        for count in (24001,24240,24360):
            t = np.arange(count)/24000
            guide = np.sin(2*np.pi*(180+350*t)*t)
            rows = [[0,8000,"closed"], [8000,32000,"round"], [32000,count*2,"teeth"]]
            result = estimated.transfer(guide, np.repeat(guide,3), rows)
            self.assertEqual((result[0][0], result[-1][1]), (0,count*3))

    def test_refuse_unusable_guide_or_audio(self):
        rng = np.random.default_rng(17)
        guide = rng.random(24000)
        for bad in (np.zeros(48000), np.full(48000, np.nan), np.ones(5000), rng.random(100000)):
            with self.assertRaises(ValueError):
                estimated.transfer(guide, bad, [[0,4000,"wide"]])
        with self.assertRaises(ValueError):
            estimated.transfer(guide, rng.random(48000), [[0,80000,"pause"]])
