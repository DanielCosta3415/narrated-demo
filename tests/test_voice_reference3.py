"""Synthetic reference controls, no model download, inference or real voice."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from studio import clone, consent, voice_reference as ref


def tone(seconds=3, rate=16000, amplitude=4000):
    return struct.pack("<hh", amplitude, -amplitude) * (seconds*rate//2)


class Reference(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root/"private.wav"
        self.text = self.root/"private.txt"
        self.out = self.root/"reference"
        self.text.write_text("Canário\nprivado.", encoding="utf-8-sig")
        self.write(tone())

    def write(self, data, channels=1, rate=16000, width=2):
        with wave.open(str(self.source), "wb") as src:
            src.setparams((channels, width, rate, 0, "NONE", "NONE"))
            src.writeframes(data)

    def run_job(self, *args):
        return ref.prepare(self.source, self.out, self.text, *args)

    def test_cli_mono_compatible_and_private(self):
        output = io.StringIO()
        argv = ["reference", str(self.source), "--out", str(self.out), "--transcript", str(self.text)]
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
            ref.main()
        self.assertEqual({p.name for p in self.out.iterdir()},
                         {"voice.json", "quality.json", "reference.wav"})
        profile = json.loads((self.out/"voice.json").read_text(encoding="utf8"))
        quality = json.loads((self.out/"quality.json").read_text(encoding="utf8"))
        self.assertEqual(json.loads(output.getvalue()), quality)
        self.assertNotIn("private", output.getvalue())
        self.assertNotIn("privado", output.getvalue())
        self.assertEqual(quality["active_20ms"], 150)
        self.assertEqual(profile["transcript"], "Canário privado.")
        data = consent._voice(self.out, profile)["voice"]
        self.assertEqual(data, self.source.read_bytes())
        self.assertEqual(profile["sha256"], hashlib.sha256(data).hexdigest())
        clone._inputs(data, profile["transcript"], ["Teste"])
        with self.assertRaises(ValueError):
            consent.authorize(self.source, self.out/"voice.json", {}, True, False)

    def test_stereo_extract_downmix(self):
        # Ignore saturation outside selected interval. Average unequal channels.
        outside = struct.pack("<hh", 32767, -32768)*44100
        inside = struct.pack("<hhhh", 8000, 2000, -8000, -2000)*(3*44100//2)
        self.write(outside+inside+outside, 2, 44100)
        report = self.run_job(1000, 4000)
        self.assertEqual(report["peak_pcm"], 5000)
        with wave.open(str(self.out/"reference.wav"), "rb") as audio:
            self.assertEqual(audio.getnchannels(), 1)
            self.assertEqual(audio.getframerate(), 44100)
            self.assertEqual(audio.readframes(200000), tone(3, 44100, 5000))

    def test_bounds(self):
        self.write(tone(16, 48000), rate=48000)
        for start, end in ((0, None), (-1, 3000), (0, 2999), (0, 15001),
                           (0, 16001), (5000, 4000), (True, 4000)):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                self.run_job(start, end)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.run_job(1000, 16000)["frames"], 720000)

    def test_quality_gates(self):
        for data, channels in ((bytes(96000), 1), (tone(amplitude=30), 1),
                               (struct.pack("<h", 9000)*48000, 1),
                               (tone()[:3200]+bytes(92800), 1),
                               (struct.pack("<hh", 8000, -8000)*48000, 2),
                               (struct.pack("<hhhh", 32767, 3000, -3000, 3000)*24000, 2),
                               (struct.pack("<h", -32768)*48+tone()[96:], 1)):
            self.write(data, channels)
            with self.assertRaises(ref.ReferenceError):
                self.run_job()
            self.assertFalse(self.out.exists())

    def test_invalid_format_and_truncation(self):
        for rate, width in ((8000, 2), (96000, 2), (16000, 1), (16000, 3)):
            self.write(tone(), rate=rate, width=width)
            with self.assertRaises(ValueError):
                self.run_job()
        self.write(tone())
        data = self.source.read_bytes()
        for broken in (data[:-1], data+b"x", b"not audio", data[:34]+b"\x0f\0"+data[36:]):
            self.source.write_bytes(broken)
            with self.assertRaises(ValueError):
                self.run_job()
        self.assertFalse(self.out.exists())

    def timed(self, *labels):
        return dict(source_sha256=hashlib.sha256(self.source.read_bytes()).hexdigest(),
                    segments=[dict(start_ms=i*4000, end_ms=(i+1)*4000, text=label)
                              for i, label in enumerate(labels)])

    def test_auto_cli_selects_matching_transcript_and_audio(self):
        noisy = tone(1, amplitude=1000) + tone()
        clean = tone(1, amplitude=30) + tone()
        self.write(tone(4) + noisy + clean + clean)
        doc = self.timed("Ruído", "Fraca", "Canário escolhido", "Empate")
        self.text.write_text(json.dumps(doc), encoding="utf8")
        output = io.StringIO()
        argv = ["reference", str(self.source), "--out", str(self.out),
                "--transcript", str(self.text), "--auto"]
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
            ref.main()
        quality = json.loads(output.getvalue())
        self.assertNotIn("escolhido", output.getvalue())
        self.assertNotIn(doc["source_sha256"], output.getvalue())
        self.assertEqual((quality["segment_index"], quality["candidates"], quality["eligible"]),
                         (2, 4, 3))
        self.assertEqual(quality["start_frame"], 8*16000)
        self.assertAlmostEqual(quality["contrast_db"], 42.499, places=2)
        profile = json.loads((self.out/"voice.json").read_text(encoding="utf8"))
        self.assertEqual(profile["transcript"], "Canário escolhido")
        data = consent._voice(self.out, profile)["voice"]
        self.assertEqual(data[44:], clean)
        clone._inputs(data, profile["transcript"], ["Teste"])

    def test_auto_fail_closed(self):
        self.write((tone(1, amplitude=30) + tone()) * 2)
        doc = self.timed("Um", "Dois")
        a, b = doc["segments"]
        invalid = [dict(doc, source_sha256="0"*64), dict(doc, segments=[]),
                   dict(doc, segments=[a]*129), dict(doc, extra=True)]
        for changes in (dict(start_ms=3999), dict(end_ms=None), dict(end_ms=8001),
                        dict(text="<segredo>"), dict(text=" "), dict(start_ms=True),
                        dict(extra="desconhecido")):
            invalid.append(dict(doc, segments=[a, dict(b, **changes)]))
        for bad in [json.dumps(d) for d in invalid] + ['{"a":0,"a":1}', "texto", "["*2000]:
            self.text.write_text(bad, encoding="utf8")
            with self.assertRaises(ref.ReferenceError):
                ref.prepare(self.source, self.out, self.text, auto=True)
        self.text.write_text(json.dumps(doc), encoding="utf8")
        for bounds in ((1, None), (0, 3000)):
            with self.assertRaises(ref.ReferenceError):
                ref.prepare(self.source, self.out, self.text, *bounds, auto=True)
        self.assertFalse(self.out.exists())

    def test_auto_abstains_without_eligible_segment(self):
        self.write(bytes(4*32000) + tone(4) + tone(4, amplitude=32767))
        self.text.write_text(json.dumps(self.timed("Silêncio", "Fixo", "Saturado")), encoding="utf8")
        with self.assertRaisesRegex(ref.ReferenceError, "No eligible"):
            ref.prepare(self.source, self.out, self.text, auto=True)
        self.assertFalse(self.out.exists())

    def test_transcript_and_atomicity(self):
        for text in (b" ", b"\xff", b"<input>", b"x"*501, b"\0", b" "*4097):
            self.text.write_bytes(text)
            with self.assertRaises(ValueError):
                self.run_job()
        self.text.write_text("Teste.", encoding="utf8")
        with patch.object(consent, "_voice", side_effect=OSError("disk")), self.assertRaises(OSError):
            self.run_job()
        self.assertEqual(set(self.root.iterdir()), {self.source, self.text})
        self.out.mkdir()
        with self.assertRaises(ValueError):
            self.run_job()
        self.assertEqual(list(self.out.iterdir()), [])

    def test_reject_hardlinked_inputs(self):
        for path in (self.source, self.text):
            link = self.root/"link"
            try:
                link.hardlink_to(path)
            except OSError as exc:
                self.skipTest(f"Hardlink unavailable: {exc.errno}")
            with self.assertRaises(ValueError):
                self.run_job()
            link.unlink()
        self.assertFalse(self.out.exists())
