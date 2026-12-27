"""No inference. Compare Studio's guard with the real versioned Kokoro profiles."""
import copy
import json
from pathlib import Path
import unittest

from studio import original
from studio.__main__ import p


ASSETS = (Path(__file__).resolve().parents[1] /
          "plugins/narrated-demo/skills/narrated-demo/assets/voices.json")


class OriginalVoice(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(ASSETS.read_text(encoding="utf-8-sig"))

    def receipt(self, name):
        return dict(profile=p.profile({"voice": name, "profile_overrides": {}}),
                    model=self.config["model_sha256"], voices=self.config["voices_sha256"])

    def test_both_original_profiles_and_cache_metadata(self):
        for name, speaker in (("Dora", "pf_dora"), ("Alex", "pm_alex")):
            with self.subTest(name=name):
                receipt = self.receipt(name)
                receipt.update(speech={}, seconds={"avatar": 2})
                before = copy.deepcopy(receipt)
                self.assertEqual(receipt["profile"]["speaker"], speaker)
                original.validate_profile(name, receipt["profile"])
                original.validate_receipt(receipt, {"voice": name})
                self.assertEqual(receipt, before)

    def test_swap_and_fallback_denied(self):
        for name, wrong in (("Dora", "Alex"), ("Alex", "Dora")):
            receipt = self.receipt(wrong)
            with self.assertRaises(ValueError):
                original.validate_receipt(receipt, {"voice": name})
            receipt["profile"]["display_name"] = name
            with self.assertRaises(ValueError):
                original.validate_profile(name, receipt["profile"])
        for name in ("Faber", "dora", "", None, [], "QwenClone"):
            with self.assertRaises(ValueError):
                original.validate_profile(name, self.config["profiles"]["Dora"])

    def test_no_parameter_overrides_or_foreign_engine(self):
        profile = self.receipt("Dora")["profile"]
        for key, value in (("engine", "QwenClone"), ("lang", "en"), ("model", "v2"),
                           ("engine_version", "1.0"), ("speed", 1.1), ("speed", True),
                           ("trim", 0), ("sentence_pause", False), ("clause_pause", 0.1),
                           ("preference_approved", 1), ("reference_sha256", "0"*64)):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                original.validate_profile("Dora", {**profile, key: value})
        for key in profile:
            missing = profile.copy()
            del missing[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                original.validate_profile("Dora", missing)

    def test_missing_or_changed_identity_data(self):
        for key in ("model", "voices", "profile"):
            receipt = self.receipt("Alex")
            del receipt[key]
            with self.assertRaises(ValueError):
                original.validate_receipt(receipt, {"voice": "Alex"})
            receipt[key] = "f"*64
            with self.assertRaises(ValueError):
                original.validate_receipt(receipt, {"voice": "Alex"})
        for doc in (None, {}, {"voice": "Faber"}, {"voice": ["Alex"]}):
            with self.assertRaises(ValueError):
                original.validate_receipt(self.receipt("Alex"), doc)

    def test_no_reference_or_probe_mixed_in_original_receipt(self):
        for key in ("reference", "ref_audio", "transcript", "voice_clone_prompt",
                    "synthetic_only", "compression", "probe_sha256", "reference_sha256"):
            receipt = self.receipt("Dora")
            receipt[key] = None
            with self.subTest(key=key), self.assertRaises(ValueError):
                original.validate_receipt(receipt, {"voice": "Dora"})

    def test_qwen_uses_its_own_checks(self):
        for name in ("QwenClone", "QwenLab"):
            original.validate_receipt({"profile": {"engine": name}}, {"voice": name})
