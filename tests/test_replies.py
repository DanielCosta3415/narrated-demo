"""Short PT-BR replies use the caption and stay inside their own take."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import dialogue
import ptbr_show
import replies


def fixture(start=0):
    events = [[ms, "a", "A", "ctc", word] for ms, word in
              [(300, 0), (650, 0), (920, 1), (1232, 1), (1812, 2), (1892, 2)]]
    tracks = [dict(start_frame=start, duration_ms=2250, events=events, questions=[1232])]
    cues = [(.6, .1, .4, .3, 0., 0., .3, .5, 0., .2)]*160
    first = int((start/60+1.812)*30)
    cues[first:first+5] = [(*cues[0][:8], .72, .2)]*5
    return tracks, cues


class ShortReplies(unittest.TestCase):
    def test_polarity_and_lip_targets(self):
        tracks, cues = fixture()
        base = dialogue.schedule(tracks, cues)
        for answer, axis, inactive in (("Sim.", 15, 16), ("NA\u0303O!", 16, 15)):
            rows = replies.schedule(tracks, cues, ["Posso confirmar? "+answer])
            self.assertEqual(rows, replies.schedule(tracks, cues, ["Posso confirmar? "+answer]))
            self.assertGreater(max(c[axis] for c in rows), .35)
            self.assertLess(min(c[axis] for c in rows), -.1)
            self.assertTrue(all(c[inactive] == 0 for c in rows))
            for i, (a, b) in enumerate(zip(base, rows, strict=True)):
                self.assertTrue(all(0 <= v <= 1 for v in b[-3:]))
                old, new = np.zeros((2, 1, 21, 3))
                dialogue.express(i/30, a, old)
                replies.express(i/30, b, new)
                lips = [14, 17, 19, 20]
                np.testing.assert_array_equal(old[:, lips], new[:, lips])

    def test_no_added_motion_at_cut(self):
        for start in (0, 1, 62, 135):
            tracks, cues = fixture(start)
            rows = replies.schedule(tracks, cues, ["Preciso pagar? Não."])
            old = dialogue.schedule(tracks, cues)
            changed = [i for i, c in enumerate(rows) if c[17]]
            self.assertLess(2*changed[-1]+2, start+135)
            for i in range(changed[-1]+1, len(rows)):
                self.assertEqual((*rows[i][:15], *rows[i][-3:]), old[i])

    def test_unresolved_or_ambiguous_reply(self):
        tracks, cues = fixture()
        for text in ("Tudo bem? Não agora.", "Tudo bem? Sim?", "Tudo bem? Talvez.",
                     "Tudo bem? Sim, não.", "Tudo bem? Nao.", "Sim."):
            self.assertFalse(replies.marks(tracks, cues, [text]))
        tracks[0]["events"] = tracks[0]["events"][:-2]
        self.assertFalse(replies.marks(tracks, cues, ["Tudo bem? Sim."]))
        with self.assertRaises(ValueError):
            replies.schedule(tracks, cues, [])
        with self.assertRaisesRegex(ValueError, "one direction"):
            ptbr_show.build(*([None]*8), dialogue=True, replies=True)

    def test_fallback_preserves_pose_and_expression(self):
        tracks, cues = fixture()
        rows = replies.schedule(tracks, cues, ["Preciso pagar? Não agora."])
        for i, (a, b) in enumerate(zip(dialogue.schedule(tracks, cues), rows, strict=True)):
            old, new = np.zeros((2, 1, 21, 3))
            self.assertEqual(dialogue.express(i/30, a, old), replies.express(i/30, b, new))
            np.testing.assert_array_equal(old, new)
