"""Aggregate face QA oracles. No MediaPipe dependency or media required."""
import unittest
from tools import face_qa


class FaceQA(unittest.TestCase):
    def test_full_coverage_requires_all_triplets(self):
        cut = dict(overall=dict(detected=5,expected=5),lip_dynamics=dict(triplets=3))
        self.assertTrue(face_qa.complete(dict(cuts=[cut])))
        self.assertFalse(face_qa.complete(dict(cuts=[])))
        cut["lip_dynamics"]["triplets"] = 2
        self.assertFalse(face_qa.complete(dict(cuts=[cut])))
        cut["overall"]["detected"] = 1
        self.assertFalse(face_qa.complete(dict(cuts=[cut])))

    def test_overlay_coordinates(self):
        self.assertEqual(face_qa.box("panel",1920,1080),(1152,216,648))
        self.assertEqual(face_qa.box("top-right",1920,1080),(1538,32,324))
        self.assertEqual(face_qa.box("bottom-left",960,540),(28,362,162))
        with self.assertRaises(ValueError):
            face_qa.box("invalid",1920,1080)

    def test_odd_start_and_last_single_frame(self):
        cut = dict(start_frame=201,end_frame=210,visemes=[[0,1600,"closed"],[1600,2400,"open"]])
        speech = dict(start_sample=207*800)
        labels = [face_qa.label(cut,speech,i) for i in range(201,210,2)]
        self.assertEqual(labels,["unassigned"]*3+["closed","open"])

    def test_missing_detections_are_not_zero_scores(self):
        got = face_qa.aggregate([None,{"lipGap":.25},None,{"lipGap":.75}])
        self.assertEqual(got["coverage"],.5)
        self.assertEqual(got["lipGap"]["mean"],.5)
        self.assertEqual(got["detected"],2)
        self.assertNotIn("lipGap",face_qa.aggregate([None]))

    def test_motion_metric_excludes_missing_triplets(self):
        rows = [{"lipGap":v} if v is not None else None for v in [0,1,0,None,1,2,3]]
        values = face_qa.differences(rows)
        self.assertEqual(values,[2,0])
        self.assertEqual(face_qa.dynamics(values),dict(triplets=2,mean=1,p95=2))
        self.assertEqual(face_qa.dynamics([]),dict(triplets=0))

    def test_even_shots_share_decoder_without_losing_odd_last_pose(self):
        frames = [0,100,201,302,402,502]
        cuts = [dict(start_frame=a,end_frame=b,portrait={}) for a,b in zip(frames,frames[1:])]
        media = [dict(overlay=dict(corner=c)) for c in ["panel"]*3+["top-right"]*2]
        timeline = dict(cuts=cuts,native=media,speech=[{}]*5)
        groups = list(face_qa.runs(timeline,1920,1080,502))
        self.assertEqual([len(g) for g in groups],[2,1,2])
        for group in groups:
            global_frames = range(group[0][0]["start_frame"],group[-1][0]["end_frame"],2)
            self.assertEqual(list(global_frames),[i for c,_,_ in group for i in
                             range(c["start_frame"],c["end_frame"],2)])
