import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import chapters, neural


def part(frames=18000):
    speech = [dict(start_sample=4800, samples=800, text="Olá.")]
    return {}, dict(frames=frames, fps=60, channels=1, sample_rate=48000, speech=speech, captions=speech)


class Chapters(unittest.TestCase):
    def test_hour_and_integer_offsets(self):
        result = chapters.clock([part()] * 12)
        self.assertEqual(result["duration"], 3600)
        self.assertEqual(result["speech"][-1]["start_sample"], 3300*48000+4800)
        self.assertEqual(result["speech"][-1]["start"], 3300.1)
        self.assertEqual(chapters.clock([part(901), part(1200)])["speech"][1]["start_sample"], 901*800+4800)

    def test_reject_overflow_and_broken_clock(self):
        for parts in ([part()] * 13, [part()], [part(1)] * 2, [part(120)] * 61):
            with self.assertRaises(ValueError):
                chapters.clock(parts)
        bad = part()
        bad[1]["sample_rate"] = 44100
        with self.assertRaises(ValueError):
            chapters.clock([part(), bad])

    def test_protected_sources(self):
        for doc in (dict(voice="QwenClone"), dict(voice="Dora", scenes=[dict(presenter="panel")])):
            with patch.object(chapters, "plain_local"), patch.object(chapters.p, "read", return_value=doc):
                with self.assertRaisesRegex(ValueError, "unprotected"):
                    chapters.inspect(Path("chapter"))


class Batch(unittest.TestCase):
    def test_fallback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(neural, "_launch") as worker:
            worker.side_effect = [MemoryError(), {"frames": 1}]
            job, record, size = neural.render_window(Path(tmp), b"pixels", {}, None, lambda: True)
            self.assertEqual([c.args[1]["batch"] for c in worker.call_args_list], [2,1])
            self.assertEqual(size, 1)
            self.assertEqual(record["frames"], 1)
            self.assertEqual((job/"source.rgb").read_bytes(), b"pixels")
            self.assertFalse((Path(tmp)/"2").exists())

    def test_other_errors_and_explicit_batch(self):
        for batch, error in ((2, MemoryError()), (None, RuntimeError())):
            with tempfile.TemporaryDirectory() as tmp, patch.object(neural, "_launch", side_effect=error) as worker:
                with self.assertRaises(type(error)):
                    neural.render_window(Path(tmp), b"", {}, batch, lambda: True)
                worker.assert_called_once()

    def test_revocation_before_retry(self):
        checks = iter([True, False])
        with tempfile.TemporaryDirectory() as tmp, patch.object(neural, "_launch", side_effect=MemoryError) as worker:
            with self.assertRaisesRegex(ValueError, "Permission"):
                neural.render_window(Path(tmp), b"", {}, None, lambda: next(checks))
            worker.assert_called_once()
