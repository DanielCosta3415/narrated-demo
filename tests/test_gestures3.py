"""Animation and windowing invariants, CPU only."""
import unittest
from pathlib import Path
from unittest.mock import patch
from studio import neural, portrait_worker as worker
from studio import __main__ as core


class GestureTests(unittest.TestCase):
    def test_projection_and_rest(self):
        pose = worker.expression
        for jaw in (.2,.7):
            rounded = pose(1,jaw,1,0,0,91)
            normal = pose(1,jaw,0,0,0,91)
            self.assertGreater(rounded[20][2],normal[20][2])
            self.assertLess(rounded[17][2],normal[17][2])
        self.assertEqual(pose(1,0,1,0,0,91),pose(1,0,0,0,0,91))

    def test_brow_and_eye(self):
        rest = worker.expression(1,.5,0,0,0,91)
        emphasis = worker.expression(1,.5,0,1,0,91)
        self.assertGreater(emphasis[1][1],rest[1][1])
        self.assertEqual(rest[11][0],0)
        t = worker.schedule(91)[1][1]+.16
        self.assertNotEqual(worker.expression(t,.5,0,0,0,91)[11][0],0)
        self.assertEqual(worker.expression(t,.5,0,0,1,91)[11][0],0)

    def test_eye_lead_and_temporal_stability(self):
        for seed in (4051,8093):
            t = worker.schedule(seed)[1][1]+.12
            self.assertNotEqual(worker.fixation(t,seed),(0.,0.))
            self.assertAlmostEqual(worker.fixation(t,seed,.12,.68)[0],0.)
            for t in (60,120,180,240):
                before,at,after = [worker.motion(t+j/30,.2,seed) for j in (-1,0,1)]
                self.assertNotEqual(at,worker.motion(0,.2,seed))
                for axis in (1,2,3):
                    self.assertLess(abs(at[axis]-before[axis]),.16)
                    self.assertLess(abs(after[axis]-at[axis]),.16)
            self.assertTrue(all(abs(v)<2 for v in worker.motion(300,.2,seed)))

    def test_lip_smoothing_protects_contacts(self):
        track = [[i/30,x,x] for i,x in enumerate((.2,.8,.2,0.,.8,0.,.2))]
        neural.settle(track)
        self.assertLess(track[1][1],.8)
        self.assertEqual(track[3][1:],[0.,0.])
        self.assertEqual(track[4][1:],[.8,.8])
        self.assertEqual([p[0] for p in track],[i/30 for i in range(7)])

    def test_reproducible_non_cyclic_blinks(self):
        for seed in (4051,8093):
            seq = [worker.blink_at(i/30,seed) for i in range(1800)]
            self.assertGreater(max(abs(a-b) for a,b in zip(seq,seq[480:])),.85)
            self.assertEqual(seq[755:], [worker.blink_at(i/30,seed) for i in range(755,1800)])
            self.assertTrue(10 < sum(a<.5<=b for a,b in zip(seq,seq[1:])) < 26)

    def test_bounded_windowing(self):
        for counts in ([900,900,1],[301,901,802],[1800]*5,[181]*24):
            groups = list(neural.windows([range(n) for n in counts]))
            self.assertEqual([i for lo,hi in groups for i in range(lo,hi)],list(range(len(counts))))
            self.assertTrue(all(sum(counts[lo:hi])<=1800 for lo,hi in groups))
        with self.assertRaises(ValueError):
            list(neural.windows([range(1801)]))

    def test_sparse_accents(self):
        track = [[i/30,.7 if i in (8,20,44) else 0.,0.] for i in range(55)]
        neural.accents(track)
        self.assertGreater(track[6][3],.6)
        self.assertLess(track[18][3],.02)
        self.assertGreater(track[42][3],.6)

    def test_lam_requires_neural_and_original(self):
        for voice,engine in (("Dora","relief"),("QwenClone","liveportrait")):
            doc = dict(voice=voice, presenter_engine=engine, scenes=[{"presenter":"panel"}])
            with patch("studio.consent.local_job"), patch.object(core,"project",return_value=doc), \
                 patch.object(core.synthetic,"approved_audio",return_value=None), \
                 self.assertRaisesRegex(ValueError,"LAM requires"):
                core.build(Path("project"),Path("runtime"),Path("not-a-real-output"),"libx264",False,
                           lam_runtime=Path("lab"))
