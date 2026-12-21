"""Local synthetic receipts, real PCM and no model invocation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import check_diction as qa
import host_profiles
from studio import digest, load, save
import voice_asr


class Diction(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        root = self.root = Path(temp.name)
        self.addCleanup(lambda: self.assertFalse(root.exists()))
        self.addCleanup(temp.cleanup)
        (root/"host").mkdir()
        (root/"delivery").mkdir()
        plan, audio, asr = root/"plan.json", root/"speech.wav", root/"draft.json"
        with wave.open(str(audio), "wb") as stream:
            stream.setparams((1, 2, 48000, 0, "NONE", ""))
            stream.writeframes(bytes(96000))
        scenes = [dict(source="slide.png", take=str(i), caption=text, take_sha256=str(i)*64)
                  for i, text in enumerate(("Olá, olá!", "Já saiu?"))]
        save(plan, dict(schema_version=1, profile="Dora", scenes=scenes))
        host = dict(schema_version=1, plan_sha256=digest(plan), audio_sha256=digest(audio),
                    kind=host_profiles.DORA.kind, portrait_sha256=host_profiles.DORA.portrait,
                    audio_samples=48000, sample_rate=48000, takes=[s["take_sha256"] for s in scenes])
        receipt = root/"host/presenter.json"
        save(receipt, host)
        manifest = root/"delivery/manifest.json"
        save(manifest, dict(schema_version=1, host=host, presenter_manifest=digest(receipt)))
        save(root/"show.json", dict(schema_version=1, plan_sha256=digest(plan),
                                    delivery=digest(manifest)))
        lock = load(voice_asr.LOCK)
        segments = voice_asr.segments([dict(timestamp=(0, .4), text="OLA\u0301"),
                                       dict(timestamp=(.4, 1), text="olá — já saiu.")], 1000)
        save(asr, dict(schema_version=1, status="review_required", duration_ms=1000,
                       model=lock["model"], revision=lock["revision"], language="pt",
                       segments=segments, adapter_sha256=digest(voice_asr.__file__),
                       audio_sha256=digest(audio)))
        self.args = plan, digest(plan), root, asr, digest(asr)

    def test_cli_nfc_repetition_and_different_boundaries(self):
        result = subprocess.check_output([sys.executable, "-B", ROOT/"tools/check_diction.py",
                                          *self.args], cwd=self.root)
        report = json.loads(result)
        self.assertEqual(report["status"], "review_required")
        self.assertEqual(report["reference_words"], 4)
        self.assertEqual(report["wer"], 0)
        self.assertEqual(report["edits"], [])

    def test_distance_and_operations(self):
        report = qa.compare("pé de de maçã verde hoje já", "pé de maçã verde sim hoje ja")
        self.assertEqual(report["edit_distance"], 3)
        self.assertEqual(report["wer"], 3/7)
        self.assertEqual([report[k] for k in ("substitutions", "insertions", "omissions")], [1]*3)
        self.assertEqual([(e["reference"], e["asr"]) for e in report["edits"]],
                         [("de", None), (None, "sim"), ("já", "ja")])
        self.assertEqual(qa.compare("sim", "sim sim sim")["wer"], 2)
        self.assertEqual(qa.compare("sim", "...")["omissions"], 1)
        with self.assertRaises(ValueError):
            qa.compare("...", "sim")
        with self.assertRaises(ValueError):
            qa.compare("sim", "sim "*1921)

    def test_reference_anchors_skip_insertions_and_estimates(self):
        scenes = [{"caption": "Agora!"}, {"caption": "Pinte bem."}]
        tracks = [dict(start_frame=0, duration_ms=600, events=[]),
                  dict(start_frame=61, duration_ms=900,
                       events=[[22, "p", "MBP", "ctc", 0], [72, "i", "I", "ctc", 0],
                               [403, "b", "MBP", "estimated", 1]])]
        edits = [{"operation": kind, "reference_index": i} for i, kind in
                 enumerate(("omissions", "substitutions", "omissions", "insertions"))]
        points = qa.review_points(scenes, tracks, edits)
        self.assertEqual(points[1], dict(scene=2, word=1, first_ctc_ms=1039, last_ctc_ms=1089))
        self.assertIsNone(points[0]["first_ctc_ms"])
        self.assertIsNone(points[2]["last_ctc_ms"])
        self.assertIsNone(points[3])
        foreign = qa.review_points([{"caption": "naïve"}, scenes[1]], tracks, edits)
        self.assertIsNone(foreign[0])
        self.assertEqual(foreign[1], points[1])
        with self.assertRaises(ValueError):
            qa.review_points(scenes, tracks[:1], edits)

    def test_changed_files_rejected(self):
        for name in ("plan.json", "draft.json", "host/presenter.json", "delivery/manifest.json",
                     "speech.wav"):
            with self.subTest(name=name):
                path = self.root/name
                original = path.read_bytes()
                path.write_bytes(original + b" " if name.endswith(".json") else original[:-1]+b"x")
                try:
                    with self.assertRaises(ValueError):
                        qa.check(*self.args)
                finally:
                    path.write_bytes(original)

    def test_rehashed_asr_mismatch(self):
        path = self.args[3]
        original = load(path)
        for key, value in (("audio_sha256", "0"*64), ("duration_ms", 999), ("language", "en"),
                           ("revision", "other"), ("segments", []),
                           ("segments", original["segments"][::-1])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                save(path, {**original, key: value})
                qa.check(*self.args[:4], digest(path))

    def test_rehashed_wrong_presenter_or_portrait(self):
        receipt = self.root/"host/presenter.json"
        manifest = self.root/"delivery/manifest.json"
        show = self.root/"show.json"
        for profile in (host_profiles.ALEX, host_profiles.DORA):
            with self.subTest(kind=profile.kind):
                host = dict(load(receipt), kind=profile.kind,
                            portrait_sha256=host_profiles.ALEX.portrait)
                save(receipt, host)
                save(manifest, dict(load(manifest), host=host, presenter_manifest=digest(receipt)))
                save(show, dict(load(show), delivery=digest(manifest)))
                with self.assertRaises(ValueError):
                    qa.check(*self.args)

    def test_show_and_host_must_both_match_plan(self):
        plan, _, root, asr, checksum = self.args
        plan.write_bytes(plan.read_bytes()+b" ")
        with self.assertRaises(ValueError):
            qa.check(plan, digest(plan), root, asr, checksum)
        show = root/"show.json"
        save(show, dict(load(show), plan_sha256=digest(plan)))
        with self.assertRaises(ValueError):
            qa.check(plan, digest(plan), root, asr, checksum)
