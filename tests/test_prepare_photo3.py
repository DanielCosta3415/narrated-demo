"""Synthetic image and landmarks only. MediaPipe is loaded by the actual CLI."""
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PIL import Image
from studio import consent
from tools import prepare_photo as photo


def face():
    coords = {33: (.35, .4), 133: (.45, .4), 263: (.65, .4), 362: (.55, .4),
              61: (.42, .63), 291: (.58, .63), 13: (.5, .62), 14: (.5, .64),
              10: (.5, .2), 152: (.5, .78), 234: (.28, .5), 454: (.72, .5)}
    return {index: SimpleNamespace(x=x, y=y) for index, (x, y) in coords.items()}


class Photo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.source = self.root/"source.jpg"
        self.model = self.root/"model.task"
        self.out = self.root/"output"
        self.model.write_bytes(b"fixture")
        exif = Image.Exif()
        exif[274] = 6
        exif[315] = "private author"
        Image.new("RGB", (600, 400), "navy").save(self.source, exif=exif)
        mock = patch.object(photo, "MODEL", hashlib.sha256(b"fixture").hexdigest())
        mock.start()
        self.addCleanup(mock.stop)

    def run_with(self, faces):
        with patch.object(photo, "detect", return_value=faces) as detect:
            photo.prepare(self.source, self.out, self.model)
        return detect.call_args.args[0]

    def test_wide_includes_more_context(self):
        image = Image.new("RGB", (800, 800))
        close, a = photo.crop(image, [face()])
        wide, b = photo.crop(image, [face()], "wide")
        self.assertGreater(wide.width, close.width)
        self.assertEqual(wide.size, (800, 800))
        self.assertEqual(b["eyes"], [320, 320, 480, 320])
        self.assertNotEqual(a["eyes"], b["eyes"])

    def test_exif_square_and_profile_roundtrip(self):
        oriented = self.run_with([face()])
        self.assertEqual(oriented.size, (400, 600))
        self.assertEqual({p.name for p in self.out.iterdir()},
                         {"portrait.png", "photo.json", "portrait-quality.json"})
        report = json.loads((self.out/"portrait-quality.json").read_bytes())
        self.assertEqual(report, dict(schema_version=1, framing="balanced", image_size_px=400,
                                     warnings=["low_resolution", "tight_crop", "dark_shadows"]))
        profile = json.loads((self.out/"photo.json").read_bytes())
        snap = consent._photo(self.out, profile)
        self.assertEqual(snap["eyes"], [160, 164, 240, 164])
        self.assertEqual(snap["mouth"], [200, 302, 64])
        with Image.open(self.out/"portrait.png") as png:
            self.assertEqual((png.mode, png.size), ("RGB", (400, 400)))
            self.assertFalse(png.getexif())
        with self.assertRaises(FileExistsError):
            self.run_with([])
        self.assertEqual((self.out/"portrait.png").read_bytes(), snap["photo"])

    def test_rgba_resize(self):
        Image.new("RGBA", (1600, 1600), (0, 255, 0, 0)).save(self.source, "PNG")
        self.run_with([face()])
        with Image.open(self.out/"portrait.png") as png:
            self.assertEqual(png.size, (1024, 1024))
            self.assertEqual(png.getpixel((512, 512)), (255, 255, 255))
        self.assertEqual(json.loads((self.out/"portrait-quality.json").read_bytes())["warnings"],
                         ["bright_highlights"])

    def test_tilt_margin_and_exposure_are_advisory(self):
        image = Image.new("RGB", (800, 800), "white")
        image.paste("gray", (220, 130, 580, 630))
        _, _, normal = photo._crop_and_check(image, [face()], "wide")
        self.assertEqual(normal["warnings"], [])
        angled = face()
        angled[263].y = angled[362].y = .44
        angled[10].y = .04
        _, _, report = photo._crop_and_check(image, [angled], "wide")
        self.assertEqual(report, dict(schema_version=1, framing="wide", image_size_px=800,
                                     warnings=["tilted", "tight_crop"]))
        angled[263].y = angled[362].y = .48
        with self.assertRaises(ValueError):
            photo.crop(image, [angled], "wide")

    def test_report_write_failure_is_atomic(self):
        write = Path.write_text

        def fail_report(path, *args, **kwargs):
            if path.name == "portrait-quality.json":
                raise OSError("disk full")
            return write(path, *args, **kwargs)

        before = set(self.root.iterdir())
        with patch.object(Path, "write_text", fail_report), self.assertRaises(OSError):
            self.run_with([face()])
        self.assertEqual(set(self.root.iterdir()), before)

    def test_unusable_faces_do_not_publish(self):
        invalid = face()
        invalid[33].x = float("nan")
        turned = face()
        turned[13].x = turned[14].x = .9
        for observations in ([], [face(), face()], [invalid], [turned]):
            with self.assertRaises(ValueError):
                self.run_with(observations)
            self.assertFalse(self.out.exists())

    def test_input_limits_and_model(self):
        for size in ((255, 512), (8193, 256)):
            Image.new("RGB", size).save(self.source, "PNG")
            with self.assertRaises(ValueError):
                self.run_with([face()])
        self.model.write_bytes(b"new")
        with self.assertRaisesRegex(ValueError, "Wrong Face Landmarker"):
            self.run_with([face()])
        self.assertFalse(self.out.exists())

    def test_failure_before_commit(self):
        before = set(self.root.iterdir())
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.run_with([face()])
        self.assertEqual(set(self.root.iterdir()), before)

    def test_hard_links_rejected(self):
        try:
            (self.root/"alias.jpg").hardlink_to(self.source)
        except PermissionError:
            self.skipTest("Creating hard links is blocked on this host")
        with self.assertRaises(ValueError):
            self.run_with([face()])
        self.assertFalse(self.out.exists())
