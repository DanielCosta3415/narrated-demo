"""No neural or personal samples in Git. Optional real FFmpeg integration."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import hybrid
import presenter
import studio
import voice_clone as voice


class Voice(unittest.TestCase):
    def test_empty_or_unsafe_script(self):
        for value in ("", " ", "a"*161, "x\nx", "<audio>", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                voice.script(value)
        self.assertEqual(voice.script("Olá!"), "Olá!")

    def test_unapproved_even_if_filename_matches(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)/"narration.wav"
            p.write_bytes(b"RIFF")
            for profile in ("Dora", "Alex", "other"):
                with self.assertRaises(ValueError):
                    voice.reference(p, profile)

    def test_unpinned_model_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/"config.json").write_text("{}")
            with self.assertRaises(ValueError):
                voice.verify_model(Path(temp))

    def test_network_and_parent_paths(self):
        for name in ("https://example.invalid/ref.wav", "//host/share", "../ref.wav"):
            with self.assertRaises(ValueError):
                studio.local(name)


@unittest.skipUnless(os.environ.get("STUDIO_RUNTIME"), "Requires FFmpeg and Pillow")
class Hybrid(unittest.TestCase):
    def test_odd_frame_count_and_wrong_master(self):
        runtime = os.environ["STUDIO_RUNTIME"]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            ff = studio.tools(runtime)["ffmpeg"]
            subprocess.run([ff, "-v", "error", "-nostdin", "-f", "lavfi", "-i",
                            "color=green:s=128x72", "-frames:v", "1", root/"slide.png"],
                           timeout=30, check=True)
            for name, block in (("base", b"\0\0"), ("other", b"\x01\0")):
                with wave.open(str(root/(name+".wav")), "wb") as f:
                    f.setparams((1, 2, 48000, 0, "NONE", ""))
                    f.writeframes(block*31*800)
                presenter.render(root/(name+".wav"), root/name, runtime)
            project = root/"project.json"
            studio.save(project, dict(schema_version=2, audio="base.wav",
                                      scenes=[dict(source="slide.png", frames=31, caption="Teste")]))
            source = root/"render"
            studio.build(project, source, runtime)
            token = studio.digest(source/"manifest.json")
            out = root/"output"
            info = studio.load(root/"base/presenter.json")
            for key, value in (("width", 123), ("height", 640.0), ("schema_version", True),
                               ("fps", 30.0), ("frames", 17), ("audio_samples", 1)):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    hybrid.check_host({**info, key:value}, info["audio_sha256"], 31)
            with self.assertRaises(ValueError):
                hybrid.build(project, source, token, root/"other", out, runtime)
            self.assertFalse(out.exists())
            hybrid.build(project, source, token, root/"base", out, runtime)
            qa = studio.load(out/"qa.json")
            self.assertEqual(qa["frames"], 31)
            self.assertTrue(qa["aac"].startswith("SHA256="))
            self.assertEqual((out/"captions.vtt").read_bytes(), (source/"captions.vtt").read_bytes())
            video = root/"base/presenter.mp4"
            video.write_bytes(video.read_bytes()+b"x")
            with self.assertRaises(ValueError):
                hybrid.build(project, source, token, root/"base", root/"tamper", runtime)
            self.assertFalse((root/"tamper").exists())


if __name__ == "__main__":
    unittest.main()
