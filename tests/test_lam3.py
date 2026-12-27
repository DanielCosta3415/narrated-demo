"""Positive and negative LAM tests, with no runtime or model download."""
import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import numpy as np

from studio import lam


class LamTests(unittest.TestCase):
    def setUp(self):
        self.driver = lam.Driver.__new__(lam.Driver)
        self.driver.session = Mock()
        self.poses = [[i/30,.4,.1] for i in range(241)]
        self.poses[5][1:] = [0.,0.]
        self.pcm = np.arange(241*1600-800,dtype="<i2")

    def test_controls_and_clock(self):
        before = self.pcm.copy()
        def infer(outputs,inputs):
            self.assertEqual(outputs,["blendshapes"])
            audio = inputs["audio_waveform"]
            self.assertEqual(audio.dtype,np.float32)
            self.assertIn(audio.shape,[(1,160000),(1,48000)])
            y = np.zeros((1,audio.shape[1]//16000*30,52),dtype="f4")
            y[:,:30,:] = 1.  # leading context must be discarded
            y[:,30:,24] = .15
            y[:,30:,31] = .05
            y[:,30:,37] = .2
            return [y]
        self.driver.session.run.side_effect = infer
        report = self.driver.apply(self.pcm,self.poses)
        self.assertEqual(report["frames"],241)
        self.assertAlmostEqual(report["pucker"],.2)
        self.assertAlmostEqual(report["funnel"],.05)
        self.assertEqual(self.poses[5][1:],[0.,0.])
        self.assertEqual(self.poses[-1][0],8.)
        self.assertGreater(self.poses[-1][2],.1)
        self.assertEqual(self.driver.session.run.call_count,2)
        np.testing.assert_array_equal(before,self.pcm)

    def test_no_partial_mutation(self):
        original = copy.deepcopy(self.poses)
        for bad in (np.zeros((1,90,51)),np.full((1,90,52),np.nan),np.zeros((1,30,52))):
            self.driver.session.run.side_effect = [[np.zeros((1,300,52))],[bad]]
            with self.assertRaises(ValueError):
                self.driver.apply(self.pcm,self.poses)
            self.assertEqual(original,self.poses)

    def test_misaligned_pcm(self):
        with self.assertRaises(ValueError):
            self.driver.apply(self.pcm[:-1],self.poses)
        self.driver.session.run.assert_not_called()

    def test_asset_guard_before_import(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root)/lam.MODEL).write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError,"Invalid LAM asset"):
                lam.Driver(Path(root))
