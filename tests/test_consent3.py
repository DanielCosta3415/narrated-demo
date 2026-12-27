"""Local Studio authorization with generated tones and solid-color test images."""
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from PIL import Image
from studio import consent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tone(path, seconds=3, channels=1, rate=16000):
    samples = b"".join(int(1000*math.sin(2*math.pi*i/80)).to_bytes(2, "little", signed=True)
                       for i in range(80))
    with wave.open(str(path), "wb") as f:
        f.setparams((channels, 2, rate, 0, "NONE", "NONE"))
        f.writeframes(samples * (seconds*rate*channels//80))


class Consent(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.file = root/"project"/"studio.json"
        self.grant = root/"operator"/"grant.json"
        self.file.parent.mkdir()
        self.grant.parent.mkdir()
        self.doc = {"voice":"Example", "scenes":[{"text":"Exemplo fictício"}]}
        self.file.write_text(json.dumps(self.doc), encoding="utf-8-sig")
        self.wav = self.grant.parent/"reference.wav"
        self.png = self.grant.parent/"portrait.png"
        tone(self.wav)
        Image.new("RGB", (256, 256), "#123456").save(self.png)
        self.policy = dict(schema_version=1, purpose="local-studio-render",
                           authorized=True, revoked=False, expires_at="2099-01-01T00:00:00Z",
                           project_sha256=digest(self.file).upper(),
                           voice=dict(file=self.wav.name, sha256=digest(self.wav), transcript="Teste."),
                           photo=dict(file=self.png.name, sha256=digest(self.png),
                                      mouth=[128, 175, 40], eyes=[90, 90, 160, 90]))
        self.write()

    def write(self):
        self.grant.write_text(json.dumps(self.policy), encoding="utf-8-sig")

    def authorize(self, voice=True, photo=True):
        return consent.authorize(self.file, self.grant, self.doc, voice, photo)

    def denied(self):
        with self.assertRaisesRegex(ValueError, "^Local authorization denied$"):
            self.authorize()

    def test_scopes_and_reference_snapshots(self):
        snap = self.authorize()
        self.assertEqual(snap["voice"], self.wav.read_bytes())
        self.assertEqual(snap["photo"], self.png.read_bytes())
        self.assertEqual(snap["mouth"], self.policy["photo"]["mouth"])
        self.assertEqual(snap["eyes"], self.policy["photo"]["eyes"])
        self.assertEqual(snap["transcript"], "Teste.")
        self.assertEqual(consent.authorize(self.file, None, self.doc, False, False), {})
        with self.assertRaises(ValueError):
            consent.authorize(self.file, None, self.doc, True, True)
        for kind in ("voice", "photo"):
            voice = kind == "voice"
            with self.assertRaises(ValueError):
                self.authorize(voice, not voice)
            field = "photo" if voice else "voice"
            omitted = self.policy.pop(field)
            self.write()
            self.assertEqual(set(self.authorize(voice, not voice)),
                             {"voice","transcript"} if voice else {"photo","eyes","mouth"})
            self.denied()
            self.policy[field] = omitted
            self.write()

    def test_revocation_and_expiry(self):
        self.authorize()
        for key, value in (("authorized", 1), ("authorized", False), ("revoked", True),
                           ("revoked", 0), ("purpose", "other"), ("expires_at","2000-01-01T00:00:00Z"),
                           ("expires_at", "2099-01-01"), ("schema_version", True)):
            with self.subTest(key=key):
                original = self.policy[key]
                self.policy[key] = value
                self.write()
                self.denied()
                self.policy[key] = original
        self.policy["unexpected"] = True
        self.write()
        self.denied()
        self.grant.write_text('{"authorized":false,"authorized":true}', encoding="utf8")
        self.denied()

    def test_project_and_media_replacement(self):
        for file in (self.file, self.png, self.wav):
            original = file.read_bytes()
            file.write_bytes(original + b" ")
            self.denied()
            file.write_bytes(original)
        self.doc["voice"] = "Other"
        self.denied()

    def test_replaced_while_reading(self):
        original = consent._inspect
        def replace(path):
            first = original(path)
            if path == self.file:
                replacement = path.with_name("replacement.json")
                replacement.write_bytes(path.read_bytes())
                replacement.replace(path)
            return first
        with patch.object(consent, "_inspect", side_effect=replace):
            self.denied()

    def test_voice_limits(self):
        self.policy.pop("photo")
        for seconds, channels, rate in [(3,1,16000), (15,1,48000), (16,1,16000), (2,1,16000),
                                        (4,2,16000), (4,1,8000)]:
            tone(self.wav, seconds, channels, rate)
            self.policy["voice"]["sha256"] = digest(self.wav)
            self.write()
            if (3 <= seconds <= 15 and channels == 1 and rate >= 16000):
                self.authorize(True, False)
            else:
                with self.assertRaises(ValueError):
                    self.authorize(True, False)

    def test_paths_and_untrusted_grant(self):
        for name in ("../reference.wav", "voice.wav:stream", "NUL.wav", "https://host/audio.wav",
                     "//host/path/audio.wav", "C:/reference.wav", "subdir/reference.wav"):
            self.policy["voice"]["file"] = name
            self.write()
            self.denied()
        for path in (self.file.parent/"grant.json", Path("relative.json"), Path("//host/share/grant.json"),
                     self.grant.with_name("grant.json:stream")):
            with self.assertRaises(ValueError), patch.object(consent, "_inspect", side_effect=AssertionError):
                consent.authorize(self.file, path, self.doc, True, True)

    def test_hardlink_denied(self):
        os.link(self.wav, self.wav.with_name("copy.wav"))
        self.denied()

    def test_photo_size_and_landmarks(self):
        for key, value in (("mouth", [True, 100, 4]), ("eyes", [100, 80, 44, 90]),
                           ("mouth", [110, 1, 66]), ("mouth", [110, 230, 999])):
            original = self.policy["photo"][key]
            self.policy["photo"][key] = value
            self.write()
            self.denied()
            self.policy["photo"][key] = original
        for size in [(256, 255), (255, 255), (2049, 2049)]:
            Image.new("RGB", size).save(self.png)
            self.policy["photo"]["sha256"] = digest(self.png)
            self.write()
            self.denied()


if __name__ == "__main__":
    unittest.main()
