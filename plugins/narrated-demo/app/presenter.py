"""Illustrated studio host. Amplitude animation only, no face or phoneme inference."""
import argparse
from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Timer
import wave

from studio import digest, local, require, run, save, tools

FPS = 30
SIZE = 640
RATE = 48000
STEP = RATE // FPS


def envelope(wav):
    require(wav.is_file() and wav.suffix.lower() == ".wav" and wav.stat().st_size <= 8_000_000,
            "Local WAV required")
    with wave.open(str(wav), "rb") as source:
        samples = source.getnframes()
        require(source.getparams()[:3] == (1, 2, RATE) and 0 < samples <= 60*RATE
                and samples % 800 == 0, "Expected aligned mono PCM16 at 48 kHz")
        data = source.readframes(samples+1)
        require(len(data) == samples * 2, "Truncated PCM")
    pcm = array("h", data)
    if sys.byteorder != "little":
        pcm.byteswap()
    levels = []
    for start in range(0, samples, STEP):
        block = pcm[start:start+STEP]
        rms = math.sqrt(sum(v*v for v in block) / len(block))
        levels.append(max(0, rms-120))
    peak = max(1800, sorted(levels)[int(.96*len(levels))])
    padded = [0, *levels, 0]
    motion = [min(1, math.sqrt((a+4*b+c)/(6*peak))) if b else 0
              for a, b, c in zip(padded, levels, padded[2:])]
    return samples, motion


class Canvas:
    """Draw filled cubic paths in logical pixels on a supersampled surface."""

    def __init__(self, image, x=0, y=0):
        from PIL import ImageDraw
        self.draw = ImageDraw.Draw(image)
        self.x, self.y = x, y

    def point(self, x, y):
        return round(2*(x+self.x)), round(2*(y+self.y))

    def oval(self, color, x, y, rx, ry):
        self.draw.ellipse([self.point(x-rx, y-ry), self.point(x+rx, y+ry)], color)

    def shape(self, color, start, *segments):
        points = [self.point(*start)]
        x, y = start
        for segment in segments:
            if len(segment) == 2:
                x, y = segment
                points.append(self.point(x, y))
                continue
            a, b, c, d, end_x, end_y = segment
            for k in range(1, 21):
                t = k/20
                s = 1-t
                points.append(self.point(s**3*x+3*s*s*t*a+3*s*t*t*c+t**3*end_x,
                                         s**3*y+3*s*s*t*b+3*s*t*t*d+t**3*end_y))
            x, y = end_x, end_y
        self.draw.polygon(points, color)


def studio_set():
    from PIL import Image
    canvas = Image.new("RGB", (SIZE*2, SIZE*2), "#123348")
    c = Canvas(canvas)
    # Diffuse key light and architectural panels.
    for r in range(520, 0, -4):
        t = 1-r/520
        c.oval((int(16+46*t), int(44+128*t), int(64+112*t)), 278, 290, r, r)
    for x in (32, 65, 98):
        c.draw.rectangle([c.point(x, 0), c.point(x+10, 640)], "#143749")
    c.draw.rectangle([c.point(501, 0), c.point(640, 640)], "#132738")
    c.draw.rectangle([c.point(501, 0), c.point(506, 640)], "#edbb79")
    for y in (136, 386):
        c.draw.rectangle([c.point(510, y), c.point(640, y+9)], "#3b494f")
    c.oval("#fac883", 586, 322, 38, 38)
    c.draw.rectangle([c.point(562, 360), c.point(610, 385)], "#ab7242")
    for x, h, color in ((535, 63, "#398489"), (554, 76, "#aec8b4"), (573, 56, "#cf7142")):
        c.draw.rectangle([c.point(x, 135-h), c.point(x+14, 135)], color)
    c.shape("#241e30", (167, 467), (192, 335, 113, 149, 238, 95),
            (392, 28, 480, 130, 466, 279), (449, 399, 497, 423, 477, 495),
            (364, 547, 249, 542, 167, 467))
    # Neck, inner blouse and tailored jacket.
    c.shape("#bc684b", (268, 358), (267, 455), (207, 489), (320, 601), (439, 487),
            (372, 450), (371, 358))
    c.shape("#e99a70", (273, 438), (315, 460, 356, 422, 371, 401), (374, 454),
            (428, 484), (321, 577), (244, 482))
    c.shape("#fff0d4", (255, 474), (279, 502, 353, 512, 393, 475),
            (404, 640), (233, 640))
    for sign in (-1, 1):
        def side(color, *segments):
            c.shape(color, *(tuple(320+sign*v if i%2 == 0 else v
                                    for i, v in enumerate(seg)) for seg in segments))
        side("#213050", (55, 448), (236, 492), (266, 503, 278, 531, 300, 640),
             (19, 640))
        side("#334970", (55, 433), (132, 482), (100, 509), (135, 521), (34, 640),
             (13, 640), (38, 508))
        side("#496486", (54, 434), (57, 465), (99, 509))
        side("#152442", (206, 640), (218, 601), (224, 640))
    c.oval("#ffd27f", 428, 539, 6, 6)
    return canvas


def frame(background, index, energy):
    from PIL import Image
    t = index/FPS
    image = background.copy()
    c = Canvas(image, 4*math.sin(t*1.85), 2*math.sin(t*2.65)+energy*2)
    c.oval("#251f32", 320, 217, 147, 170)
    for x in (198, 442):
        c.oval("#d7845f", x, 290, 25, 40)
        c.oval("#b36350", x, 294, 12, 21)
        c.oval("#ffe4a1", x, 331, 8, 8)
        c.oval("#f0ac58", x, 352, 6, 12)
    jaw = 429+energy*5
    c.shape("#d88461", (205, 194), (236, 88, 403, 99, 433, 184),
            (454, 305, 424, 364, 372, 407), (339, jaw+6, 303, jaw+8, 270, 409),
            (205, 356, 194, 264, 205, 194))
    c.shape("#efac80", (204, 207), (259, 104, 395, 115, 411, 198),
            (439, 327, 375, jaw, 319, jaw-6), (256, jaw-11, 192, 321, 204, 207))
    c.shape("#30273d", (185, 258), (144, 85, 274, 0, 364, 68),
            (460, 57, 480, 186, 450, 269), (418, 253, 386, 209, 367, 138),
            (324, 211, 205, 167, 185, 258))
    c.shape("#4a3851", (187, 193), (189, 124, 284, 34, 349, 90),
            (282, 73, 269, 155, 187, 193))
    c.shape("#57425b", (386, 91), (430, 89, 463, 157, 449, 221),
            (438, 159, 423, 128, 386, 91))
    blink = min(1, abs((t+1.25) % 3.35-1.675)*11)
    for x in (265, 375):
        direction = 1 if x < 320 else -1
        c.shape("#39263a", (x-38*direction, 239), (x-19*direction, 216, x+12*direction,
                219, x+31*direction, 233), (x+28*direction, 242),
                (x, 231, x-15*direction, 229, x-38*direction, 239))
        c.oval("#d98a68", x, 276, 32, 15)
        c.oval("#392337", x, 266, 30, 2+14*blink)
        if blink > .2:
            c.oval("#fff6eb", x, 269, 28, 13*blink)
            center = x+direction*3+math.sin(t*.92)*1.5
            c.oval("#67403a", center, 268, 13, 13*blink)
            c.oval("#201c2d", center, 268, 8, 10*blink)
            c.oval("#fffade", center-4, 264, 3, 3*blink)
    c.shape("#cd7557", (323, 266), (316, 288, 315, 303, 303, 312),
            (310, 323, 325, 327, 336, 311), (316, 313))
    c.shape("#a83e49", (275, 348), (303, 348, 306, 339, 320, 346),
            (337, 339, 341, 349, 365, 348), (350, 377+27*energy, 295, 377+27*energy, 275, 348))
    c.shape("#63263b", (277, 349), (314, 354, 333, 354, 363, 349),
            (347, 359+31*energy, 297, 359+31*energy, 277, 349))
    if energy > .2:
        c.shape("#fff4dd", (289, 351), (316, 354, 328, 354, 351, 351),
                (346, 356+9*energy, 293, 356+9*energy, 289, 351))
    if energy > .52:
        c.oval("#dc6873", 320, 356+20*energy, 15*energy, 3*energy)
    return image.resize((SIZE, SIZE), Image.Resampling.BILINEAR)


def encode(encoder, file, motion):
    background = studio_set()
    args = [encoder, "-v", "error", "-nostdin", "-xerror", "-n",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS),
            "-i", "pipe:0", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
            "-threads", "3", "-pix_fmt", "yuv420p", file]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL) as job:
        deadline = Timer(180, job.kill)
        deadline.start()
        try:
            for i, level in enumerate(motion):
                job.stdin.write(frame(background, i, level).tobytes())
            job.stdin.close()
            require(job.wait() == 0, "Encoding failed")
        finally:
            deadline.cancel()
            if job.poll() is None:
                job.kill()
                job.wait()


def render(wav, target, runtime):
    wav, target = local(wav), local(target)
    require(target.parent.is_dir() and not target.exists(), "Choose a new directory")
    binaries = tools(runtime)
    require(wav.is_file() and wav.stat().st_size <= 8_000_000, "WAV size limit")
    checksum = digest(wav)
    samples, motion = envelope(wav)
    stage = Path(tempfile.mkdtemp(prefix=".presenter-", dir=target.parent))
    try:
        video = stage/"presenter.mp4"
        encode(binaries["ffmpeg"], video, motion)
        info = json.loads(run(binaries["ffprobe"], "-count_frames", "-show_streams",
                              "-of", "json", video))
        stream, = info["streams"]
        require(stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "30/1"
                and (stream["width"], stream["height"]) == (SIZE, SIZE)
                and int(stream["nb_read_frames"]) == len(motion), "Output mismatch")
        run(binaries["ffmpeg"], "-xerror", "-nostdin", "-i", video, "-f", "null", "-")
        require(checksum == digest(wav), "Audio changed")
        save(stage/"presenter.json", {"schema_version": 1, "kind": "illustrated_presenter",
             "motion": "amplitude_only", "phonetic_lipsync": False, "fps": FPS,
             "frames": len(motion), "audio_sha256": checksum, "audio_samples": samples,
             "sample_rate": RATE, "video_sha256": digest(video), "renderer_sha256": digest(__file__),
             "width": SIZE, "height": SIZE})
        require(not target.exists(), "Output already exists")
        stage.rename(target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav")
    parser.add_argument("target")
    parser.add_argument("--runtime", required=True)
    args = parser.parse_args()
    try:
        render(args.wav, args.target, args.runtime)
    except (OSError, EOFError, TypeError, ValueError, ImportError, wave.Error,
            KeyError, subprocess.SubprocessError) as exc:
        print(f"Illustration unavailable ({type(exc).__name__}). Check WAV, output and runtime.",
              file=sys.stderr)
        sys.exit(1)
