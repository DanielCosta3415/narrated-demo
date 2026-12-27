"""Exercise motion provenance, asset staging and the Claire benchmark without inference."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from studio import lam, neural
from tools import prepare_motion
from tools.claire_probe import summarize_response


class MotionProof(unittest.TestCase):
    def test_stage_only_an_exact_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            target = root/"output"
            expected = hashlib.sha256(b"test").hexdigest()
            with patch.dict(prepare_motion.ASSETS,{"demo":{"model":(4,expected,"")}}):
                (root/"model").write_bytes(b"fake")
                with self.assertRaisesRegex(ValueError,"integrity"):
                    prepare_motion.provision("demo",target,source=root)
                self.assertFalse(target.exists())
                (root/"model").write_bytes(b"test")
                prepare_motion.provision("demo",target,source=root)
                self.assertEqual((target/"model").read_bytes(),b"test")
                with self.assertRaises(ValueError):
                    prepare_motion.provision("demo",target,source=root)

    def test_no_implicit_license_or_network(self):
        with patch.object(prepare_motion.subprocess,"run") as run:
            with self.assertRaises(ValueError):
                prepare_motion.provision("claire",Path("out"),download=True)
            with self.assertRaises(ValueError):
                prepare_motion.provision("lam",Path("out"))
            run.assert_not_called()

    def test_relative_activity(self):
        marks = [(i/30,k) for i,k in enumerate(("closed","open","round","narrow"))]
        x = np.array([[3.,4.],[0.,1.],[2.,1.],[1.,1.],[0.,0.]])
        summary,response=summarize_response(x,marks)
        self.assertEqual(len(response),4)
        self.assertEqual(summary["open"]["events"],1)
        with self.assertRaises(ValueError):
            summarize_response(x*0,marks)

    def test_bad_lam_evidence(self):
        manifest=json.loads(Path(neural.__file__).with_name("liveportrait.json").read_text())
        doc=dict(voice="Dora",scenes=[dict(id="one",presenter="panel")])
        motion=dict(version=3,seed=4051,windows=1,batch=2)
        item=dict(revision=lam.REVISION,frames=45,jaw=.3,funnel=.1,pucker=.2)
        tl=dict(fps=60,sample_rate=48000,neural=dict(code=manifest["code"],weights=manifest["weights"],
                metrics=dict(frames=45),alignment="kokoro-visemes-v1",lam=[item],motion=motion),
                native=[dict(overlay=dict(fps="30/1",corner="panel",width=512,height=512))],
                speech=[dict(id="one",start_sample=4800,samples=12000)],
                cuts=[dict(start_frame=0,end_frame=90,visemes=[[0,1200,"closed"]],
                           portrait=dict(engine="liveportrait",fps=30,width=512,height=512,frames=45))])
        for version in (2,3,4,5,6,7,8):
            motion["version"]=version
            neural.verify_track(doc,tl)
        motion["version"]=9
        with self.assertRaises(ValueError):
            neural.verify_track(doc,tl)
        motion["version"]=5
        for k,value in [("revision","bad"),("frames",46),("jaw",True),("funnel",float("nan")),("pucker",1.1)]:
            altered=copy.deepcopy(tl)
            altered["neural"]["lam"][0][k]=value
            with self.assertRaises(ValueError):
                neural.verify_track(doc,altered)
        motion["windows"]=2
        with self.assertRaises(ValueError):
            neural.verify_track(doc,tl)
