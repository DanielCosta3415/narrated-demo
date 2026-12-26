"""Render a marked scene and reject shortened audio even with full video."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       "plugins/narrated-demo/skills/narrated-demo/scripts"))
import pipeline as p


runtime = None


class Media(unittest.TestCase):
    def test_marker_and_short_audio(self):
        if runtime is None:
            self.skipTest("Provide runtime.json for the FFmpeg fixture")
        with tempfile.TemporaryDirectory(prefix="demo ação ") as tmp:
            out = Path(tmp)
            cfg = p.read(p.ROOT / "assets/config.example.json")
            cfg.update(mode="demo", width=320, height=180, fps=30, subtitle_mode="external",
                       coverage=[], ffmpeg=runtime["ffmpeg"], ffprobe=runtime["ffprobe"])
            p.write(out / "config.json", cfg)
            c = p.load_config(out / "config.json")
            video = out / "marker.mp4"
            p.ff(c, ["-f","lavfi","-i","color=black:s=320x180:r=30:d=3",
                     "-vf","drawbox=color=white:t=fill:enable='gte(t,2.7)'",
                     *p.encode_opts(c), video], out)
            tone = out / "tone.wav"
            p.ff(c, ["-f","lavfi","-i","sine=frequency=600:duration=1.3:sample_rate=48000",
                     tone], out)
            audio = dict(duration=1.3, audio=str(tone), sha256=p.digest(tone))
            for phase in ("before", "during"):
                with self.subTest(phase=phase):
                    unit = p.read(p.ROOT / "assets/units.example.json")["units"][0]
                    for key in ("before", "during", "after"):
                        text = "Oi" if key == phase else ""
                        unit[key] = dict(text_display=text, text_tts=text)
                    t = {"steps":[{"start":0, "expectationEnd":3}]}
                    with patch.object(p, "synthesize", return_value=audio.copy()), \
                         patch.object(p, "source", return_value=video):
                        tl = p.schedule(c, t, [unit], out, {})
                        final = p.render(c, t, tl, out)
                    pixel = subprocess.check_output([c["ffmpeg"], "-loglevel", "error", "-ss",
                        str(tl["duration"]-.1), "-i", str(final), "-frames:v","1",
                        "-vf","scale=1:1","-f","rawvideo","-pix_fmt","gray","-"])
                    self.assertEqual(len(pixel), 1)
                    self.assertGreater(pixel[0], 220)
            c["fps"] = 60
            t["steps"][0]["expectationEnd"] = 2.91
            with patch.object(p, "synthesize", side_effect=lambda *args: audio.copy()), \
                 patch.object(p, "source", return_value=video):
                tl = p.schedule(c, t, [unit, dict(unit, id="second")], out, {})
                final = p.render(c, t, tl, out)
            short = out / "short.mp4"
            p.ff(c, ["-i", final, "-map","0:v","-map","0:a","-c:v","copy",
                     "-af", "atrim=end=1", "-c:a", "aac", short], out)
            with self.assertRaisesRegex(ValueError, "Decoded audio bounds mismatch"):
                p.validate(c, short, tl, out / "invalid.json")
            self.assertFalse((out / "invalid.json").exists())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        runtime = p.read(sys.argv.pop(1))
    unittest.main()
