"""Animation and windowing invariants, CPU only."""
import unittest
from pathlib import Path
from unittest.mock import patch
from studio import neural, portrait_worker as worker
from studio import __main__ as core


class GestureTests(unittest.TestCase):
    def test_emphasis_recenters_eyes_before_head_without_changing_lips(self):
        for seed in (4051,8093):
            t = worker.schedule(seed)[1][1]+.9
            focus,_ = worker.fixation(t,seed,.12,.68)
            a,b = [worker.expression(t,.6,.8,x,0.,seed) for x in (0.,1.)]
            for eye in (11,15):
                self.assertLess(abs(b[eye][0]),abs(a[eye][0]))
            for lip in (17,20):
                self.assertEqual(a[lip],b[lip])
            neutral = worker.motion(t,.6,seed)
            self.assertEqual(worker.performance(t,.6,seed,0.,0.),neutral)
            self.assertEqual(worker.performance(t,.6,seed,1.,0.)[2],neutral[2])
            self.assertAlmostEqual(worker.performance(t,.6,seed,1.,1.)[2]-neutral[2],-.24*focus)

    def test_selective_projection(self):
        for seed,limit in ((4051,.01195),(8093,.01235)):
            values = [worker.projection(.5,i/100,seed) for i in range(101)]
            self.assertEqual(values,sorted(values))
            self.assertAlmostEqual(values[-1],limit)
            self.assertEqual(worker.projection(0,1,seed),0)
            for i in range(35):
                self.assertAlmostEqual(values[i],i/100*.010)
        self.assertGreater(worker.projection(.3,.7,8093),worker.projection(.3,.7,4051))

    def test_v7_changes_only_strong_lip_depth(self):
        for seed,old_gain in ((4051,.0012),(8093,.0018)):
            for t in (0.,1.8,60.,179.99,240.,299.9):
                blink = worker.blink_at(t,seed)
                for jaw in (0.,.05,.5):
                    for r in (0.,.34,.55,.8,1.):
                        u = min(1.,max(0.,(r-.34)/.46))
                        old = min(1.,jaw*9.)*r*(.010+old_gain*u*u*(3-2*u))
                        with patch.object(worker,"projection",return_value=old):
                            reference = worker.expression(t,jaw,r,.75,blink,seed)
                        current = worker.expression(t,jaw,r,.75,blink,seed)
                        if jaw and r > .34:
                            self.assertGreater(current[20][2],old)
                            self.assertLessEqual(current[20][2]-old,.000751)
                            self.assertEqual(current[17][2],-current[20][2])
                            reference[20][2],reference[17][2] = current[20][2],current[17][2]
                        self.assertEqual(current,reference)

    def test_isolated_peak_and_contact(self):
        weak = [[0,.4,0],[1/30,.4,.34],[2/30,.4,0]]
        neural.settle(weak)
        self.assertAlmostEqual(weak[1][2],.58*.34)
        track = [[i/30,.4,r] for i,r in enumerate((0.,1.,0.,0.,1.))]
        track[3][1] = 0.
        neural.settle(track)
        self.assertAlmostEqual(track[1][2],.84)
        self.assertEqual(track[3][1:],[0.,0.])
        self.assertEqual(track[4][1:],[.4,1.])
        for pose in track:
            self.assertAlmostEqual(pose[1],.4 if pose[0]!=3/30 else 0.)

    def test_blink_coupling_does_not_move_lips(self):
        for seed in (4051,8093):
            for t in (0.,60.,120.,180.,240.,300.):
                a,b = [worker.expression(t,.5,.8,1,x,seed) for x in (0.,1.)]
                for i in (1,2):
                    self.assertLess(abs(b[i][1]),abs(a[i][1]))
                for i in (3,7):
                    self.assertAlmostEqual(b[i][1]-a[i][1],-.00035)
                for i in (17,20):
                    self.assertEqual(a[i],b[i])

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
        neural.accents(track,[p[1]/10 for p in track])
        self.assertGreater(track[6][3],.6)
        self.assertLess(track[18][3],.02)
        self.assertGreater(track[42][3],.6)

    def test_speech_drives_brow_then_head(self):
        original = [[59+i/30,.46,.35] for i in range(61)]
        track = [p.copy() for p in original]
        levels = [.005]*61
        levels[30] = .09
        neural.accents(track,levels)
        self.assertEqual([p[:3] for p in track],original)
        brow,nod = [[p[j] for p in track] for j in (3,4)]
        self.assertLess(brow.index(max(brow)),30)
        self.assertGreater(nod.index(max(nod)),30)
        for curve in (brow,nod):
            self.assertTrue(all(0 <= x <= 1 for x in curve))
            self.assertLess(max(abs(x-y) for x,y in zip(curve,curve[1:])),.3)
        # An identical jaw sequence with steady intensity should not nod.
        neural.accents(original,[.08]*61)
        self.assertTrue(all(p[3:]==[0.,0.] for p in original))

    def test_silence_contact_and_mismatched_levels(self):
        for jaw,level in ((0.,.09),(.7,.001),(.7,0.)):
            track = [[i/30,jaw,.1] for i in range(31)]
            neural.accents(track,[level if i==15 else 0 for i in range(31)])
            self.assertTrue(all(p[3:]==[0.,0.] for p in track))
        with self.assertRaises(ValueError):
            neural.accents([[0.,.4,0.]],[])

    def test_event_specific_blink_width(self):
        for seed in (4051,8093):
            centers = worker.schedule(seed)[0][:12]
            self.assertTrue(all(worker.blink_at(t,seed)==1 for t in centers))
            tail = [worker.blink_at(t+.08,seed) for t in centers]
            self.assertGreater(max(tail)-min(tail),.05)
            for t in centers:
                self.assertLess(worker.blink_at(t-.08,seed),worker.blink_at(t+.08,seed))

    def test_absence_resets_refractory_interval(self):
        for gap in (0.,.5,.6,1.):
            poses = [[i/30+(gap if i>=30 else 0.),.5,0.] for i in range(60)]
            levels = [0.]*60
            levels[25],levels[34] = .06,.03
            neural.accents(poses,levels)
            self.assertEqual(poses[36][4]>.5,gap>0.)

    def test_composed_rotation_on_five_minute_clock(self):
        poses = [[i/30,.7,0.] for i in range(9000)]
        neural.accents(poses,[.06 if i%30==0 else 0. for i in range(9000)])
        for seed in (4051,8093):
            rotations = [worker.performance(t,jaw,seed,b,n)[1:] for t,jaw,_,b,n in poses]
            self.assertLess(max(abs(x-y) for a,b in zip(rotations,rotations[1:])
                                for x,y in zip(a,b)),.30)

    def test_lam_requires_neural_and_supported_voice(self):
        for voice,engine in (("Dora","relief"),("QwenClone","relief"),("QwenLab","liveportrait")):
            doc = dict(voice=voice, presenter_engine=engine, scenes=[{"presenter":"panel"}])
            with patch("studio.consent.local_job"), patch.object(core,"project",return_value=doc), \
                 patch.object(core.synthetic,"approved_audio",return_value=None), \
                 self.assertRaisesRegex(ValueError,"LAM requires"):
                core.build(Path("project"),Path("runtime"),Path("not-a-real-output"),"libx264",False,
                           lam_runtime=Path("lab"))
