"""Synthetic PT-BR motion and negative contracts. No inference or downloads."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import ptbr_motion as br
import ptbr_show
import studio


class BrazilianMotion(unittest.TestCase):
    def test_nasals_and_digraphs(self):
        words, items = br.lexicon("Também, em um botão. Combinar manhã, chuva e queijo?")
        self.assertEqual(words[-1], "queijo?")
        self.assertEqual([i for i, x in items if x == "MBP"], [0, 3, 4, 5])
        self.assertEqual([i for i, x in items if x == "AO"], [3])
        self.assertIn((6, "SH"), items)
        self.assertEqual([x for i, x in items if i == 8], ["KG", "E", "I", "SH", "U"])
        for text in ("!!!", "12 itens"):
            with self.assertRaises(ValueError):
                br.lexicon(text)

    def test_diphthong_and_no_false_closure(self):
        events, questions = br.align("Botão?", [(52,"b"), (92,"ʊ"), (172,"t"),
                                               (232,"ɐ̃"), (352,"m")], 420)
        self.assertEqual([e[2] for e in events], ["MBP", "U", "TD", "AO"])
        self.assertEqual(questions, [232])
        self.assertEqual(events[-1][3], "mapped")

    def test_local_estimate_and_rejection(self):
        events, _ = br.align("apa", [(32,"a"), (172,"a")], 220)
        self.assertEqual(events[1], [102, "", "MBP", "estimated", 0])
        for peaks in ([], [(0,"p"), (0,"a")], [(400,"a")], [(55,"f")]):
            with self.assertRaises(ValueError):
                br.align("apa", peaks, 400)

    def test_durations_seal_and_question(self):
        tracks = [dict(start_frame=0, events=[[50,"p","MBP","ctc",0],
                  [135,"ɐ̃ʊ̃","AO","ctc",0]], questions=[135], duration_ms=390)]
        cues = br.choreography(tracks, [(1.,0.)]*20)
        self.assertEqual(len(cues), 20)
        self.assertEqual(cues[1][0], 0)
        self.assertGreater(cues[4][0], cues[7][0])
        self.assertLess(cues[7][1], -.5)
        self.assertGreater(cues[4][5], .9)
        delta = np.zeros((1, 21, 3))
        self.assertTrue(np.isfinite(br.express(.14, cues[4], delta)).all())
        self.assertLess(delta[0, 3, 1], 0)
        tracks[0]["events"] = [[120,"a","A","ctc",0]]
        self.assertEqual(br.choreography(tracks, [(0.,0.)]*20)[4][0], 0)

    def test_no_foreign_profile_or_changed_plan(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            plan = root/"plan.json"
            studio.save(plan, dict(schema_version=1, profile="Unknown", scenes=[]))
            for token, message in (("wrong", "Unapproved"), (studio.digest(plan), "Only synthetic")):
                with self.assertRaisesRegex(ValueError, message):
                    ptbr_show.build(plan, token, root, root, root, root/"demo", plan, 1)
            self.assertFalse((root/"demo").exists())

    def test_track_limit_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"phones.json"
            data = {"tracks":[{"events":[[12, "p", "MBP", "ctc", 0]]*100} for _ in range(12)]}
            studio.save(path, data)
            self.assertGreater(path.stat().st_size, 65536)
            self.assertEqual(ptbr_show.read_track(path), data)
            for payload in ('{"tracks":[],"tracks":[]}', " "*(512*1024+1)):
                path.write_text(payload, encoding="utf8")
                with self.assertRaises(ValueError):
                    ptbr_show.read_track(path)

    def test_visual_swap(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            slide = root/"slide.png"
            slide.write_bytes(b"sample")
            scenes = [{"source":slide.name}]
            checks = [studio.digest(slide)]
            ptbr_show.verify_visuals(root, scenes, checks)
            slide.write_bytes(b"changed")
            for hashes in (checks, [], checks*2):
                with self.assertRaises(ValueError):
                    ptbr_show.verify_visuals(root, scenes, hashes)
