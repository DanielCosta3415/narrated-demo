import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from studio import clone, intake, synthetic, __main__ as core


def report(n):
    return dict(model=clone.MODEL, rate=24000, load_seconds=2, prompt_seconds=5,
                peak_allocated_mib=700, peak_reserved_mib=800, inference_seconds=[3]*n)


class Intake(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root/"media/job.json"
        self.file.parent.mkdir()
        self.doc = dict(schema_version=3, voice="QwenClone", scenes=[
            dict(id="intro", kind="slide", title="Demo", body="Test", text="Exemplo.", frames=180)])
        self.save()
        self.out = self.root/"private"
        self.profile = self.root/"voice.json"
        source = self.root/"ref.wav"
        with wave.open(str(source), "wb") as fp:
            fp.setparams((1, 2, 24000, 0, "NONE", ""))
            fp.writeframes(b"\x01\x20\xff\xdf"*36000)
        self.voice = source.read_bytes()
        self.info = dict(file=source.name, sha256=hashlib.sha256(self.voice).hexdigest(), transcript="Teste")
        self.profile.write_text(json.dumps(self.info))

    def save(self):
        self.file.write_text(json.dumps(self.doc), encoding="utf8")

    def test_inactive_snapshot_and_change(self):
        intake.draft(self.file, self.out, self.profile)
        grant = self.out/"grant.json"
        data = json.loads(grant.read_bytes())
        self.assertFalse(data["authorized"])
        with self.assertRaises(ValueError):
            intake.preflight(self.file, grant)
        data.update(authorized=True, expires_at="2100-01-01T00:00:00Z")
        grant.write_text(json.dumps(data))
        self.assertEqual(intake.preflight(self.file, grant)["voice_batches"], 1)
        (self.out/"ref.wav").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            intake.preflight(self.file, grant)

    def test_bad_profile_and_lab(self):
        self.info["transcript"] = "<tag>"
        self.profile.write_text(json.dumps(self.info))
        with self.assertRaises(ValueError):
            intake.draft(self.file, self.out, self.profile)
        self.assertFalse(self.out.exists())
        self.doc["voice"] = "QwenLab"
        self.save()
        with self.assertRaisesRegex(ValueError, "QwenLab"):
            intake.inspect(self.file)

    def test_order_and_budget(self):
        def produce(lab, reference, transcript, texts, work):
            return texts, report(len(texts))
        with patch.object(clone, "generate", side_effect=produce) as generate:
            texts = [str(i) for i in range(24)]
            files, aggregate = clone.batches(self.root, self.voice, "Teste", texts,
                                              self.root, lambda: True)
            self.assertEqual(files, texts)
            self.assertEqual(generate.call_count, 3)
            self.assertEqual(aggregate["peak_reserved_mib"], 800)
            self.assertEqual(aggregate["load_seconds"], 6)
            with self.assertRaises(ValueError):
                clone.batches(self.root, self.voice, "Teste", texts+["25"], self.root, lambda: True)

    def test_revoke_before_second_worker(self):
        checks = iter([True, True, False])
        with patch.object(clone, "generate", return_value=(list(range(8)), report(8))) as worker:
            with self.assertRaisesRegex(ValueError, "Permission changed"):
                clone.batches(self.root, self.voice, "Teste", ["X"]*9, self.root, lambda: next(checks))
            self.assertEqual(worker.call_count, 1)

    def test_wrong_count_and_cache(self):
        receipt = dict(compression=synthetic.COMPRESSION, profile=dict(engine="QwenClone", metrics=report(9)))
        clone.verify_profile(receipt, 9)
        for bad in (dict(receipt, speech={}), dict(receipt, profile=dict(engine="QwenClone", metrics=report(8)))):
            with self.assertRaises(ValueError):
                clone.verify_profile(bad, 9)
        with self.assertRaisesRegex(ValueError, "cache"):
            core.build(self.file, self.file, self.out, "libx264", True, keep_speech=True, avatar_runtime=self.root)
