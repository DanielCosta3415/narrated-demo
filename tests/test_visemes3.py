"""48 kHz alignment and renderer regression without external assets."""
from types import SimpleNamespace
import unittest

from studio import visemes as v
from studio import neural, portrait_worker


class Articulation(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual([v.shape(s) for s in "pbm"],["closed"]*3)
        self.assertEqual([v.shape(s) for s in "faiou "],
                         ["teeth","open","wide","round","narrow","pause"])

    def test_timestamp_rounding_and_no_stress_pose(self):
        rows = [SimpleNamespace(phoneme=s,start=i*.025,end=(i+1)*.025)
                for i,s in enumerate("pˈa")]
        self.assertEqual(v.timings(rows,3600),[[0,1200,"closed"],[2400,3600,"open"]])

    def test_nasal_vowels_and_non_atomic_tokens(self):
        self.assertEqual([v.shape(s) for s in ("ɐ̃","ˈõ","ũː","ei","pb")],
                         ["open","round","narrow","other","other"])

    def test_rounding_preparation_requires_adjacent_neutral_target(self):
        # At 1760 samples the following vowel starts in 3040 samples,
        # outside the regular 2000-sample envelope.
        for kind,start,target,expected in (("other",4800,"round",True),
                                           ("other",4800,"narrow",True),
                                           ("other",4801,"round",False),
                                           ("other",4800,"wide",False),
                                           ("pause",4800,"round",False),
                                           ("closed",4800,"round",False)):
            pose = [[0,.6,.4]]
            v.articulate(pose,[[0,4800,kind],[start,7200,target]],0)
            self.assertEqual(pose[0][2] > 0,expected)

    def test_contacts_survive_amplification_and_temporal_smoothing(self):
        poses = [[i/30,.8,.9] for i in range(8)]
        limits = []
        v.articulate(poses,[[0,3200,"open"],[3200,3600,"teeth"],
                            [3600,6500,"round"],[6500,13400,"pause"]],0,limits=limits)
        self.assertEqual(poses[1][1],.16)
        self.assertGreater(poses[2][2],.5)
        self.assertEqual(poses[5][1:],[0.,0.])
        for pose in poses:
            pose[1:] = [.9,.9]
        with self.assertRaises(ValueError):
            neural.settle(poses,limits[:-1])
        neural.settle(poses,limits)
        self.assertEqual(poses[1][1:],[.16,.10])
        self.assertEqual(poses[5][1:],[0.,0.])
        self.assertEqual([p[0] for p in poses],[i/30 for i in range(8)])

    def test_reject_invalid(self):
        for rows in ([], [[0,5000,"wide"]], [[0,42,"x"]], [[0,False,"open"]],
                     [[0,20,"round"],[19,40,"open"]], [[2,1,"closed"]]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                v.validate(rows,4800)

    def test_short_closure_and_lead(self):
        poses = [[i/30,.6,.1] for i in range(9)]
        v.articulate(poses,[[0,1200,"closed"],[1200,4800,"open"],[4800,8000,"round"]],4800)
        self.assertEqual(poses[0][1],.6)
        self.assertEqual(poses[3][1:], [0.,0.])
        self.assertGreater(poses[4][1],.65)
        self.assertGreater(poses[6][2],.9)

    def test_stable_motion(self):
        trajectory = [portrait_worker.motion(i/30,0.) for i in range(600)]
        self.assertTrue(all(0<=b<=1 and abs(p)<1 and abs(y)<2 and abs(r)<1
                            for b,p,y,r in trajectory))
        self.assertLess(max(abs(a[1]-b[1]) for a,b in zip(trajectory,trajectory[1:])),.13)
        self.assertGreater(max(t[0] for t in trajectory),.93)

    def test_dora_local_clock_with_odd_cut_start(self):
        for offset,start,end,expected in ((0,76800,79200,[100,102]),(201,64800,66000,[285,287])):
            poses = [[(offset+2*i)/60,.4,.2] for i in range(100)]
            v.articulate(poses,[[start,end,"closed"]],4800)
            self.assertEqual([offset+2*i for i,p in enumerate(poses) if p[1]==0],expected)

    def test_alignment_mismatch(self):
        import json
        from pathlib import Path
        manifest = json.loads(Path(neural.__file__).with_name("liveportrait.json").read_text())
        doc = dict(voice="Alex",scenes=[dict(id="one",presenter="panel")])
        tl = dict(sample_rate=48000,fps=60,neural=dict(alignment="kokoro-visemes-v1",code=manifest["code"],
                             weights=manifest["weights"],metrics=dict(frames=60)),
                  native=[dict(overlay=dict(fps="30/1",corner="panel",width=512,height=512))],
                  speech=[dict(id="one",start_sample=4800,samples=24000)],
                  cuts=[dict(start_frame=0,end_frame=120,visemes=[[0,1200,"closed"]],
                             portrait=dict(engine="liveportrait",fps=30,width=512,height=512,frames=60))])
        neural.verify_track(doc,tl)
        for rates in (dict(sample_rate=24000),dict(fps=30)):
            with self.assertRaisesRegex(ValueError,"alignment"):
                neural.verify_track(doc,tl | rates)
        tl["speech"][0]["start_sample"] = 0
        with self.assertRaisesRegex(ValueError,"alignment clock"):
            neural.verify_track(doc,tl)
        tl["cuts"][0].pop("visemes")
        with self.assertRaisesRegex(ValueError,"viseme track"):
            neural.verify_track(doc,tl)
