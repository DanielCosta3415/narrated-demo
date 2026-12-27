"""Long-run validation contracts. No render, external model or media required."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import long_qa as qa


def fixture(seconds):
    frames = seconds*60
    motion = dict(version=4,batch=2,windows=seconds//60)
    net = dict(motion=motion,alignment="kokoro-visemes-v1",lam=[],
               metrics=dict(frames=frames//2))
    doc = dict(scenes=[])
    timeline = dict(neural=net,fps=60,sample_rate=48000,channels=1,
                    duration=seconds,frames=frames,cuts=[],native=[],speech=[])
    for start in range(0,frames,900):
        key = f"s{start}"
        sample = start*800+4800
        doc["scenes"].append(dict(id=key,presenter="panel",text="Bom dia"))
        timeline["cuts"].append(dict(id=key,start_frame=start,end_frame=start+900,
                                     portrait=dict(frames=450)))
        timeline["speech"].append(dict(id=key,start_sample=sample,samples=48000,
                                       start=sample/48000,end=(sample+48000)/48000,
                                       text="Bom dia",sha256="a"*64))
        timeline["native"].append(dict(frames=900,overlay=dict(frames=900)))
        net["lam"].append(dict(revision=qa.REVISION,frames=450))
    timeline["captions"] = copy.deepcopy(timeline["speech"])
    video = dict(codec_type="video",codec_name="h264",width=1920,height=1080,
                 nb_frames=str(frames),r_frame_rate="60/1",avg_frame_rate="60/1",
                 time_base="1/60000",duration_ts=frames*1000,start_pts=0)
    audio = dict(codec_type="audio",codec_name="aac",sample_rate="48000",channels=1,
                 time_base="1/48000",duration_ts=frames*800,start_pts=0)
    technical = dict(decode="pass",cadence="pass",status="pass",decoded_frames=frames,
                     decoded_bounds=dict(video_start=0,audio_start=0,
                                         video_end=seconds,audio_end=seconds+.01),
                     metadata=dict(streams=[video,audio],format=dict(duration=str(seconds))),
                     loudness=dict(input_i="-16.3",input_tp="-1.4"))
    return doc,timeline,technical


class LongQA(unittest.TestCase):
    def test_example_projects_fill_each_minute(self):
        from studio.neural import windows
        base = Path(__file__).resolve().parents[1]/"experiments"/"long"
        for voice,minutes in (("Alex",3),("Dora",5)):
            with self.subTest(voice=voice):
                doc = qa.studio.project(base/(voice+".json"))
                self.assertEqual((doc["voice"],doc["presenter_engine"]),(voice,"liveportrait"))
                poses = []
                for scene in doc["scenes"]:
                    self.assertEqual(scene["presenter"],"panel")
                    self.assertEqual(scene["frames"]%2,0)
                    poses.append(range(scene["frames"]//2))
                self.assertEqual([sum(map(len,poses[a:b])) for a,b in windows(poses)],
                                 [1800]*minutes)

    def test_both_durations_and_seams(self):
        for seconds in (180,300):
            doc,tl,tech = fixture(seconds)
            qa.validate_duration(tech,seconds)
            windows,poses,samples = qa.coverage(doc,tl,seconds)
            self.assertEqual(poses,seconds*30)
            self.assertEqual(samples,len(doc["scenes"])*48000)
            self.assertEqual(windows,[dict(start_frame=i,end_frame=i+3600,poses=1800)
                                      for i in range(0,seconds*60,3600)])

    def test_window_clock_reset(self):
        doc,tl,_ = fixture(180)
        for name in ("speech","captions"):
            tl[name][4].update(start_sample=4800,start=.1,end=1.1)
        with self.assertRaisesRegex(ValueError,"global speech clock"):
            qa.coverage(doc,tl,180)

    def test_fallback_batches(self):
        doc,tl,_ = fixture(180)
        tl["neural"]["motion"].update(version=8,batch=1)
        tl["neural"]["metrics"]["window_batches"] = [2,1,1]
        qa.coverage(doc,tl,180)
        for bad in ([2,1,2], [3,2,3], [2,1], [2,1,True]):
            tl["neural"]["metrics"]["window_batches"] = bad
            with self.assertRaisesRegex(ValueError, "motion profile"):
                qa.coverage(doc,tl,180)

    def test_inconsistent_pose_or_motion(self):
        doc,tl,_ = fixture(300)
        for version in (5,6,7,8):
            tl["neural"]["motion"]["version"] = version
            self.assertEqual(qa.coverage(doc,tl,300)[1],9000)
        for key,value in (("version",3),("batch",3),("windows",4)):
            doc,tl,_ = fixture(300)
            tl["neural"]["motion"][key] = value
            with self.assertRaisesRegex(ValueError,"motion profile|accounting"):
                qa.coverage(doc,tl,300)
        doc,tl,_ = fixture(300)
        tl["neural"]["lam"][4]["frames"] += 1
        with self.assertRaisesRegex(ValueError,"neural coverage"):
            qa.coverage(doc,tl,300)

    def test_cadence_truncation_and_nonfinite(self):
        for stream,key,value in ((0,"avg_frame_rate","59/1"),(1,"duration_ts",14399999)):
            _,_,tech = fixture(300)
            tech["metadata"]["streams"][stream][key] = value
            with self.assertRaisesRegex(ValueError,"Unexpected video|duration mismatch"):
                qa.validate_duration(tech,300)
        _,_,tech = fixture(300)
        tech["loudness"]["input_tp"] = "-inf"
        with self.assertRaisesRegex(ValueError,"loudness"):
            qa.validate_duration(tech,300)

    def test_receipt_failure_is_fatal(self):
        with patch.object(qa,"plain_local"),patch.object(
                qa.studio,"verify",side_effect=ValueError("Changed artifact")) as verify:
            with self.assertRaisesRegex(ValueError,"Changed artifact"):
                qa.audit(Path("trusted"),180,"Alex")
            verify.assert_called_once_with(Path("trusted"))
