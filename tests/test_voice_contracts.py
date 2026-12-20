"""Boundary tests without neural inference or identity data."""
import argparse
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import studio
import voice_asr
import voice_clone
import voice_show


class Contracts(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.folder = self.root/"sample"
        self.folder.mkdir()
        self.wav = self.folder/"narration.wav"
        with wave.open(str(self.wav), "wb") as stream:
            stream.setparams((1, 2, 48000, 0, "NONE", ""))
            stream.writeframes(bytes(1600*10))

    def test_transcript_intervals(self):
        row = {"text": "Teste", "timestamp": (0, .18)}
        self.assertEqual(voice_asr.segments([row], 170)[0]["end_ms"], 170)
        for invalid in ([], [row, row], [dict(row, timestamp=(1, 2))],
                        [dict(row, timestamp=(-1, 0))], [dict(row, text="   ")]):
            with self.assertRaises(ValueError):
                voice_asr.segments(invalid, 170)

    def test_asr_timeout(self):
        target = self.root/"draft.json"
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("worker", 180)):
            with self.assertRaises(subprocess.TimeoutExpired):
                voice_asr.transcribe(self.wav, self.root, target)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.root.iterdir()), [self.folder])

    def test_clone_timeout(self):
        args = argparse.Namespace(output=self.root/"out", model=self.root, profile="Alex",
                                  runtime="unused", reference=self.wav)
        with patch.object(voice_clone, "reference", return_value=b"fixture"), \
             patch.object(voice_clone, "tools", return_value={"ffmpeg":"unused"}), \
             patch.object(sys, "stdin", io.StringIO("Frase.")), \
             patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("worker", 480)):
            with self.assertRaises(subprocess.TimeoutExpired):
                voice_clone.build(args)
        self.assertFalse(args.output.exists())
        self.assertEqual(list(self.root.iterdir()), [self.folder])

    def test_take_bound_to_script_profile_and_media(self):
        record = self.folder/"voice.json"
        studio.save(record, dict(schema_version=1, frames=10, synthetic_only=True,
                    audio_sha256=studio.digest(self.wav), profile="Dora",
                    script_sha256=hashlib.sha256(b"Teste").hexdigest(),
                    model_lock=studio.digest(voice_clone.MODEL),
                    adapter_sha256=studio.digest(voice_clone.__file__)))
        scene = dict(take="sample", caption="Teste", take_sha256=studio.digest(record))
        self.assertEqual(voice_show.take(self.root, scene, "Dora")[1], 10)
        for edit in ({"caption": "Outro"}, {"take": "../sample"}, {"take_sha256":"0"*64}):
            with self.assertRaises(ValueError):
                voice_show.take(self.root, {**scene, **edit}, "Dora")
        with self.assertRaises(ValueError):
            voice_show.take(self.root, scene, "Alex")
        self.wav.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            voice_show.take(self.root, scene, "Dora")


if __name__ == "__main__":
    unittest.main()
