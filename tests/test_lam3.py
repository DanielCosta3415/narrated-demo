"""Positive and negative LAM tests, with no runtime or model download."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import numpy as np

from studio import lam, neural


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

    def test_acoustic_gate_ignores_context_in_silent_blocks(self):
        self.driver.session.run.return_value = [np.full((1,90,52), .3, dtype="f4")]
        track = [[i/30,.4,.1] for i in range(5)]
        track[3][1:] = [0.,0.]
        pcm = np.zeros(5*1600-800,dtype="<i2")
        pcm[1600:3200] = 6400
        pcm[3200:4800] = 20
        pcm[4800:6400] = 6400
        self.driver.apply(pcm,track,acoustic=True)
        neural.settle(track)
        self.assertGreater(track[1][1],.4)
        self.assertGreater(track[1][2],.1)
        for i in (0,2,3,4):
            self.assertEqual(track[i],[i/30,0.,0.])

    def test_acoustic_manifest_with_odd_start_and_resolved_duration(self):
        manifest = json.loads(Path(neural.__file__).with_name("liveportrait.json").read_text())
        doc = dict(voice="QwenClone",scenes=[dict(id="a",kind="slide",frames=31),
                                            dict(id="b",kind="slide",frames=30,presenter="panel")])
        motion = dict(version=7,seed=8093,windows=1,batch=2)
        item = dict(revision=lam.REVISION,frames=22,jaw=.3,funnel=.1,pucker=.2)
        tl = dict(fps=60,sample_rate=48000,channels=1,frames=74,duration=74/60,
                  neural=dict(code=manifest["code"],weights=manifest["weights"],metrics=dict(frames=22),
                              alignment="qwen-acoustic-lam-v1",lam=[item],motion=motion),
                  native=[{},dict(overlay=dict(fps="30/1",corner="panel",width=512,height=512))],
                  speech=[dict(id=k,start_sample=s,samples=n,start=s/48000,end=(s+n)/48000)
                          for k,s,n in (("a",4800,12000),("b",29600,24002))],
                  cuts=[dict(id="a",start_frame=0,end_frame=31),
                        dict(id="b",start_frame=31,end_frame=74,
                             portrait=dict(engine="liveportrait",fps=30,width=512,height=512,frames=22))])
        for version in (7,8):
            motion["version"] = version
            neural.verify_track(doc,tl)
        tl["neural"]["alignment"] = neural.ESTIMATED
        with self.assertRaises(ValueError):
            neural.verify_track(doc,tl)
        tl["cuts"][1]["visemes"] = [[0, 24002, "wide"]]
        neural.verify_track(doc,tl)
        motion["version"] = 7
        with self.assertRaises(ValueError):
            neural.verify_track(doc,tl)
        motion["version"] = 8
        del tl["cuts"][1]["visemes"]
        tl["neural"]["alignment"] = neural.ACOUSTIC_LAM
        for voice in ("Dora","Alex","QwenLab"):
            with self.assertRaises(ValueError):
                neural.verify_track(dict(doc,voice=voice),tl)
        for section,key,value in ((tl,"fps",30),(tl,"sample_rate",24000),(tl,"frames",73),
                                  (motion,"version",6),(tl,"channels",True),(tl,"duration",1.0),
                                  (tl["speech"][1],"start_sample",29601),
                                  (tl["speech"][0],"samples",-1),(tl["cuts"][0],"end_frame",30),
                                  (tl["neural"],"alignment","kokoro-visemes-v1"),(item,"frames",21)):
            previous = section[key]
            section[key] = value
            with self.assertRaises(ValueError):
                neural.verify_track(doc,tl)
            section[key] = previous
        tl["cuts"][1]["visemes"] = []
        with self.assertRaisesRegex(ValueError,"viseme track"):
            neural.verify_track(doc,tl)
        tl["cuts"][1].pop("visemes")
        tl["neural"].pop("lam")
        with self.assertRaises(ValueError):
            neural.verify_track(doc,tl)
        # Prior clone projects without phoneme marks or LAM remain valid.
        tl["neural"].pop("alignment")
        neural.verify_track(doc,tl)

    def test_misaligned_pcm(self):
        with self.assertRaises(ValueError):
            self.driver.apply(self.pcm[:-1],self.poses)
        self.driver.session.run.assert_not_called()

    def test_asset_guard_before_import(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root)/lam.MODEL).write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError,"Invalid LAM asset"):
                lam.Driver(Path(root))
