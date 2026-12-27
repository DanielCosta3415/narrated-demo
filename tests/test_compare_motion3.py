"""Evidence and coverage checks without loading the neural models."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from tools import motion_compare as mc


def sample():
    counts = dict(expected=3,detected=3,coverage=1.)
    row = dict(counts,**{k:dict(mean=.25) for k in mc.face_qa.KEYS+("lipWidth","lipGap")})
    shot = dict(start=0,end=6,roi=list(mc.face_qa.box("panel",960,540)),overall=counts,
                visemes={"round":counts},lip_dynamics={"triplets":1})
    report = dict(model_sha256=mc.face_qa.MODEL,video_sha256="a",timeline_sha256="b",cuts=[shot],
                  lip_dynamics=dict(triplets=1,mean=.1,p95=.1),
                  overall=row,visemes={"round":row},complete=True)
    cut = dict(start_frame=0,end_frame=6,portrait={},visemes=[[0,4800,"round"]])
    timeline = dict(frames=6,cuts=[cut],speech=[dict(start_sample=0)],
                    native=[dict(overlay=dict(corner="panel"))])
    return report,{"final.mp4":"a","timeline.json":"b"},timeline


class MotionComparison(unittest.TestCase):
    def test_face_qa_bound_to_files_and_clock(self):
        report,files,tl = sample()
        mc.bind(report,files,tl,960,540)
        for key in ("video_sha256","timeline_sha256","model_sha256"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,"input mismatch"):
                mc.bind(report | {key:"bad"},files,tl,960,540)
        for change in (dict(start=1),dict(roi=[]),dict(visemes={}),dict(lip_dynamics={"triplets":0}),dict(overall=dict(
                detected=1,expected=3,coverage=1/3))):
            bad = deepcopy(report)
            bad["cuts"][0].update(change)
            with self.assertRaises(ValueError):
                mc.bind(bad,files,tl,960,540)

    def test_no_delta_with_partial_coverage(self):
        row = sample()[0]["overall"]
        incomplete = dict(row,detected=2,coverage=2/3)
        self.assertIsNone(mc.summary(incomplete,row,["lipGap"])["lipGap"]["delta"])
        with self.assertRaises(ValueError):
            mc.summary(row,dict(row,lipGap={"mean":float("nan")}),["lipGap"])

    def test_paired_comparison_and_control_mismatches(self):
        controls = dict(project=dict(voice="Alex"),detector="0",cuts=[1],speech=[1])
        baseline = (controls,{},sample()[0],["a","b"])
        after = deepcopy(sample()[0])
        after["overall"]["lipGap"]["mean"] = .5
        with patch.object(mc,"load",side_effect=[baseline,(controls,{},after,["a","z"])]):
            result = mc.compare("v7","v8")
        self.assertEqual(result["matched_wav_hashes"],1)
        self.assertEqual(result["overall"]["lipGap"]["delta"],.25)
        self.assertEqual(result["perceptual_quality"],"NOT VERIFIED")
        for key in controls:
            other = (dict(controls,**{key:None}),*baseline[1:])
            with patch.object(mc,"load",side_effect=[baseline,other]), self.assertRaisesRegex(
                    ValueError,"Incompatible comparison"):
                mc.compare("v7","v8")
