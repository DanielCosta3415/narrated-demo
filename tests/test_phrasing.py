"""Frame-accurate speech tempo and shared PT-BR sentence gestures."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/narrated-demo/app"))
sys.path.insert(0, str(ROOT/"tools"))
import check_phrasing
import cadence
import continuity
import phrasing
import posture
import ptbr_show
import studio
import voice_show


def phrase():
    return dict(start_frame=1, duration_ms=1800, questions=[],
                events=[[500, "p", "MBP", "ctc", 0], [580, "o", "O", "ctc", 0],
                        [1100, "k", "KG", "ctc", 0], [1190, "ʊ", "U", "ctc", 0]])


class Phrasing(unittest.TestCase):
    def test_rounding_respects_seal_and_frame_clock(self):
        rows = [(.35, -.65, 0., 0., .3, 0., 0., 0., .7, .3, 0., 0., 0., .6, .45, .3, .4, 0.)]*60
        rows[16] = (*rows[16][:3], .8, *rows[16][4:])
        rows[17] = (*rows[17][:2], .25, *rows[17][3:])
        driver = posture.wrap(cadence.express)
        self.assertEqual(phrasing.marks([phrase()], ["Pouco."], 60), ([1550], [3620]))
        new, act = phrasing.prepare([phrase()], ["Pouco."], rows, driver)
        np.testing.assert_array_equal(np.array(new)[:,:13], np.array(rows)[:,:13])
        self.assertLess(new[40][13], rows[40][13])
        self.assertLess(new[40][16], rows[40][16])
        rows[16] = rows[17] = rows[15]
        rows[40] = (*rows[40][:4], 1., *rows[40][5:])
        new, act = phrasing.prepare([phrase()], ["Pouco."], rows, driver)
        self.assertEqual([i for i in range(60) if rows[i][0] != new[i][0]], [16, 17])
        base, candidate = (rows, driver), (new, act)
        report = check_phrasing.compare(base, candidate, [1550])
        self.assertEqual(report["jaw_frames"], [16, 17])
        self.assertGreater(report["max_brow"], 0)
        with self.assertRaisesRegex(ValueError, "Unsafe release"):
            check_phrasing.compare(base, candidate, [])
        def erase(t, cue, delta):
            delta[:, 19, :] = 0
            return act(t, cue, delta)
        with self.assertRaisesRegex(ValueError, "Source expression"):
            check_phrasing.compare(base, (new, erase), [1550])
        wrong = list(new)
        wrong[16] = (*new[16][:3], .5, *new[16][4:])
        with self.assertRaisesRegex(ValueError, "protected"):
            check_phrasing.compare(base, (wrong, act), [1550])
        first, second = continuity.prepare(rows, driver), continuity.prepare(new, act)
        for i in range(60):
            a, b = np.zeros((2, 1, 21, 3), np.float32)
            first[1](i/30, first[0][i], a)
            second[1](i/30, second[0][i], b)
            # Horizontal gaze follows lean in posture.wrap. Lid closure must
            # not change and a fully closed eye cannot travel sideways.
            eyes = [11,13,15,16]
            np.testing.assert_array_equal(a[:, eyes, 1:], b[:, eyes, 1:])
            if i == 40:
                np.testing.assert_array_equal(a[:, eyes], b[:, eyes])
            if i not in (16, 17):
                np.testing.assert_array_equal(a[:, [14,17,19,20]], b[:, [14,17,19,20]])

    def test_boundaries_and_unreliable_anchors(self):
        for caption in ("Pouco?!", "Pouco?", "Pouco"):
            self.assertEqual(phrasing.marks([phrase()], [caption], 60)[1], [])
        for caption in ("... Pouco!", "Pouco! ...", "Pouco."):
            self.assertEqual(phrasing.marks([phrase()], [caption], 60)[1], [3620])
        for i, j, value in ((0,1,"m"), (0,3,"estimated"), (1,3,"mapped"),
                            (1,4,1), (1,2,"I"), (1,0,641)):
            track = phrase()
            track["events"][i][j] = value
            self.assertFalse(phrasing.marks([track], ["Pouco mais."], 60)[0])
        for tracks in ([], [phrase(), phrase()]):
            with self.assertRaises(ValueError):
                phrasing.marks(tracks, ["Pouco."]*len(tracks), 60)

    def test_bad_pace_or_direction(self):
        for flags in (dict(pace=89), dict(pace=101), dict(pace=True), dict(pace=95.),
                      dict(phrasing=1), dict(phrasing=True, dialogue=True)):
            with self.assertRaises(ValueError):
                ptbr_show.build(*([None]*8), **flags)
        with patch.object(voice_show.subprocess, "run") as proc:
            proc.return_value.stdout = b"bad"
            with self.assertRaisesRegex(ValueError, "duration"):
                voice_show.slower(bytes(16000), 94, "ffmpeg")

    @unittest.skipUnless(os.environ.get("STUDIO_RUNTIME"), "Local runtime required")
    def test_pcm_duration_and_pitch(self):
        samples = (np.sin(2*np.pi*320*np.arange(96000)/48000)*15000).astype("<i2")
        tool = studio.tools(os.environ["STUDIO_RUNTIME"])["ffmpeg"]
        pcm = voice_show.slower(samples.tobytes(), 94, tool)
        self.assertEqual(len(pcm)%1600, 0)
        self.assertAlmostEqual(len(pcm)/96000, 2/.94, delta=.05)
        data = np.frombuffer(pcm, dtype="<i2")
        self.assertAlmostEqual(np.argmax(abs(np.fft.rfft(data)))*48000/len(data), 320, delta=1.)
