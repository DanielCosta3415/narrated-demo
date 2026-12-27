"""Synthetic Studio cuts. Set NARRATED_DEMO_RUNTIME to runtime.json for real media."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

from studio.runner import run
from studio.visual import render_visual


class Visual(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="cena ação ")
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.c = dict(width=320, height=180)

    def media(self):
        file = Path(os.environ.get("NARRATED_DEMO_RUNTIME", ""))
        if not file.is_file():
            self.skipTest("Provide runtime.json for synthetic media")
        self.c.update(json.loads(file.read_text(encoding="utf-8-sig")))
        self.ff = [self.c["ffmpeg"], "-nostdin", "-v", "error"]

    def test_invalid(self):
        scene = dict(kind="video", path=self.work / "none.mp4", frames=4)
        for fields in (dict(frames=True), dict(frames=0), dict(in_frame=-1), dict(fade=3),
                       dict(kind="url"), dict(path="https://example.invalid/x.mp4")):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                render_visual(self.c, [scene | fields], self.work, "libx264")

    def test_t01(self):
        self.media()
        video = self.work / "markers.mp4"
        marks = ",".join(f"drawbox=color={color}:t=fill:enable='eq(n,{n})'"
                         for n, color in [(59, "red"), (60, "lime"), (179, "blue"), (180, "white")])
        run([*self.ff, "-f", "lavfi", "-i", "color=black:s=320x180:r=60:d=4," + marks,
             "-c:v", "libx264", video])
        digest = hashlib.sha256(video.read_bytes()).digest()
        scene = dict(kind="video", path=video, in_frame=60, frames=120)
        for _ in range(2):
            meta = render_visual(self.c, [scene], self.work, "libx264")
            self.assertEqual(meta, [dict(codec="h264", fps="60/1", frames=120, width=320, height=180)])
            raw = self.work / "rgb"
            run([*self.ff, "-y", "-i", self.work / "visual.mp4", "-vf", "scale=1:1",
                 "-pix_fmt", "rgb24", "-f", "rawvideo", raw])
            pixels = raw.read_bytes()
            self.assertEqual(len(pixels), 120 * 3)
            self.assertGreater(pixels[1], 200)
            self.assertLess(max(pixels[0], pixels[2], *pixels[3:-1]), 30)
            self.assertGreater(pixels[-1], 200)
        self.assertEqual(hashlib.sha256(video.read_bytes()).digest(), digest)
        with self.assertRaises((RuntimeError, ValueError)):
            render_visual(self.c, [scene | dict(in_frame=121)], self.work, "libx264")

    def test_overlay(self):
        self.media()
        still, clip = self.work / "black.png", self.work / "presenter.mp4"
        run([*self.ff, "-f", "lavfi", "-i", "color=black:s=320x180", "-frames:v", "1", still])
        run([*self.ff, "-f", "lavfi", "-i", "color=black:s=120x120:r=30:d=0.2,"
             "drawbox=color=white:t=fill:enable='gte(n,3)'",
             "-f", "lavfi", "-i", "sine=duration=0.2", "-c:v", "libx264", "-c:a", "aac", clip])
        corners = ("top-left", "top-right", "bottom-left", "bottom-right")
        scenes = [dict(kind="slide", path=still, frames=6,
                       overlay=dict(path=clip, corner=corner, in_frame=6)) for corner in corners]
        meta = render_visual(self.c, scenes, self.work, "libx264")
        self.assertEqual([row["overlay"]["corner"] for row in meta], list(corners))
        self.assertNotIn("path", json.dumps(meta))
        raw = self.work / "gray"
        run([*self.ff, "-i", self.work / "visual.mp4", "-pix_fmt", "gray", "-f", "rawvideo", raw])
        pixels = raw.read_bytes()
        self.assertEqual(len(pixels), 24 * 320 * 180)
        for n in range(24):
            corner = corners[n // 6]
            x = 10 if corner.endswith("left") else 256
            y = 6 if corner.startswith("top") else 120
            frame = pixels[n*57600:(n+1)*57600]
            # A square source fits a 96x54 box as a 54x54 square.
            lit = [i for i, value in enumerate(frame) if value > 128]
            self.assertEqual((min(lit), max(lit), len(lit)),
                             (y*320+x, (y+53)*320+x+53, 54*54))
        wide = self.work / "wide.mp4"
        run([*self.ff, "-f", "lavfi", "-i", "color=s=4100x64:r=60:d=0.2",
             "-c:v", "libx264", wide])
        for changes in (dict(in_frame=7), dict(in_frame=True), dict(corner="center"), dict(path=wide)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                render_visual(self.c, [scenes[0] | dict(overlay=scenes[0]["overlay"] | changes)],
                              self.work, "libx264")

    def test_stills_and_rate(self):
        self.media()
        image, video = self.work / "a.png", self.work / "b.mp4"
        run([*self.ff, "-f", "lavfi", "-i", "color=white:s=180x180", "-frames:v", "1", image])
        run([*self.ff, "-f", "lavfi", "-i", "color=blue:s=320x180:r=30:d=1", "-c:v", "libx264", video])
        slide = dict(kind="slide", path=image, frames=1)
        movie = dict(kind="video", path=video, in_frame=30, frames=30)
        meta = render_visual(self.c, [slide, movie, slide | dict(kind="image", frames=13, fade=3)],
                             self.work, "libx264")
        self.assertEqual([m["fps"] for m in meta], [None, "30/1", None])
        with self.assertRaises((RuntimeError, ValueError)):
            render_visual(self.c, [movie | dict(path=image)], self.work, "libx264")
