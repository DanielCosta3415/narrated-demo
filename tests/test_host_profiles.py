"""Identity binding for the two approved fictional PT-BR presenters."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/narrated-demo/app"))
import host_profiles as profiles
import hybrid
import neural_face
import voice_clone


class HostProfiles(unittest.TestCase):
    def test_identity_pairs(self):
        self.assertEqual({p.name for p in profiles.HOSTS}, set(voice_clone.PROFILES))
        self.assertEqual(profiles.DORA.portrait, neural_face.PORTRAIT)
        for p in profiles.HOSTS:
            self.assertIs(profiles.select(p.name), p)
            for q in profiles.HOSTS:
                receipt = dict(kind=p.kind, portrait_sha256=q.portrait)
                if p == q:
                    self.assertIs(profiles.from_receipt(receipt), p)
                else:
                    with self.assertRaises(ValueError):
                        profiles.from_receipt(receipt)
        for invalid in (None, [], "alex", "Dora ", "Alex/Dora"):
            with self.assertRaises(ValueError):
                profiles.select(invalid)
        with self.assertRaises(ValueError):
            profiles.from_receipt(dict(kind="synthetic_ditto", portrait_sha256=profiles.ALEX.portrait))

    def test_badges(self):
        from PIL import Image, ImageDraw, ImageFont
        self.assertEqual(profiles.ALEX.disclosure, "APRESENTADOR SINTÉTICO")
        self.assertEqual(profiles.DORA.disclosure, "APRESENTADORA SINTÉTICA")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hybrid.badge(root/"legacy.png")
            for p in profiles.HOSTS:
                hybrid.badge(root/(p.name+".png"), p)
                with Image.open(root/(p.name+".png")) as image:
                    draw = ImageDraw.Draw(image)
                    font = ImageFont.load_default(size=24)
                    prefix = p.disclosure.split("É")[0]
                    x = 24+round(draw.textlength(prefix, font=font))
                    y = draw.textbbox((24, 64), "E", font=font)[1]
                    # The acute must rise above the cap line, unlike a missing glyph.
                    self.assertTrue(any(image.getpixel((u, v)) == (126, 228, 189)
                                        for u in range(x, x+15) for v in range(y-9, y-1)))
            self.assertEqual((root/"Dora.png").read_bytes(), (root/"legacy.png").read_bytes())
            self.assertNotEqual((root/"Dora.png").read_bytes(), (root/"Alex.png").read_bytes())
