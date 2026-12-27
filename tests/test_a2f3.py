"""Synthetic export contracts only. Never invoke NVIDIA."""
import tempfile
import unittest
from pathlib import Path
from tools.a2f_compare import exported, events, summarize, GROUPS


class PairedControls(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"values.csv"
        self.header = "seconds,jawOpen,mouthPucker,mouthFunnel\n"
        self.doc = dict(fps=60,sample_rate=48000,
                        cuts=[dict(id="x",start_frame=0,end_frame=60,
                                   visemes=[[i*4800,(i+1)*4800,k] for i,k in enumerate(GROUPS)])],
                        speech=[dict(id="x",start_sample=4800,samples=19200)])

    def test_same_clock_across_rates(self):
        marks = events(self.doc)
        self.assertEqual(marks[0],(.15,"closed"))
        for hz in (30,60):
            self.path.write_text(self.header+"".join(
                f"{i/hz},{int(i/hz>.2)},.1,.2\n" for i in range(hz)))
            result = summarize(exported(self.path,1),marks)
            self.assertEqual(result["closed"]["jawOpen"],0)
            self.assertEqual(result["open"]["jawOpen"],1)

    def test_reject_bad_clock(self):
        self.doc["speech"][0]["start_sample"] = 0
        with self.assertRaises(ValueError):
            events(self.doc)

    def test_untrusted_csv(self):
        for content in ("0,NaN,0,0","0,0,1.1,0","0,0,0,0\n0,0,0,0",
                        "0,0,0,0\n1,0,0,0","0,0,0,0","0,0,0","0,0,0,0,0"):
            self.path.write_text(self.header+content)
            with self.assertRaises(ValueError):
                exported(self.path,1)
