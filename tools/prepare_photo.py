"""Prepare a local portrait and the photo field only. Never grant rendering rights."""
import argparse
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio import consent
from tools.face_qa import MODEL


def decode(data):
    from PIL import Image, ImageOps
    with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as source:
        w, h = source.size
        if not (256 <= min(w, h) and max(w, h) <= 8192 and w*h <= 16_000_000
                and getattr(source, "n_frames", 1) == 1):
            raise ValueError("Use a single JPEG/PNG, 256–8192 px per axis, at most 16 MP")
        oriented = ImageOps.exif_transpose(source)
        # Flatten transparency before detection and export. Do not propagate EXIF or profiles.
        result = Image.new("RGB", oriented.size, "white")
        if "A" in oriented.getbands() or "transparency" in oriented.info:
            rgba = oriented.convert("RGBA")
            result.paste(rgba, mask=rgba.getchannel("A"))
        else:
            result.paste(oriented.convert("RGB"))
        return result


def detect(image, model):
    import mediapipe as mp
    import numpy as np
    from PIL import Image
    vision = mp.tasks.vision
    settings = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=model), num_faces=2)
    sample = image.copy()
    sample.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
    frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(sample))
    with vision.FaceLandmarker.create_from_options(settings) as detector:
        return detector.detect(frame).face_landmarks


def crop(image, faces, framing="balanced"):
    from PIL import Image
    if len(faces) != 1:
        raise ValueError("A single visible face is required")
    landmarks = faces[0]
    w, h = image.size

    def point(index):
        p = landmarks[index]
        if not (0 < p.x < 1 and 0 < p.y < 1):
            raise ValueError("Keep the full face inside the frame")
        return p.x*w, p.y*h

    def center(a, b):
        return tuple((x+y)/2 for x, y in zip(a, b))

    left, right = sorted((center(point(33), point(133)), center(point(263), point(362))))
    eyes = center(left, right)
    lips = center(point(13), point(14))
    width = math.dist(point(61), point(291))
    span = right[0]-left[0]
    if (span < 32 or abs(left[1]-right[1]) > 0.35*span or
            abs(lips[0]-eyes[0]) > 0.4*span or lips[1] <= max(left[1], right[1])):
        raise ValueError("Use a larger, upright, front-facing portrait")
    # Scale the crop to the face, keeping some headroom and the full chin.
    contour = [point(i) for i in (10, 152, 234, 454)]
    if framing not in ("balanced", "wide"):
        raise ValueError("Invalid framing")
    side = min(w, h, max(256, round(4.5*span), round(1.5*math.dist(*contour[:2]))))
    if framing == "wide":
        side = min(w, h, round(1.35*side))
    def origin(axis, limit, target):
        margin = round(side*0.02)
        coords = [point[axis] for point in contour]
        lower = max(0, math.ceil(max(coords))+margin-side)
        upper = min(limit-side, math.floor(min(coords))-margin)
        if lower > upper:
            raise ValueError("Leave more space around the face")
        return min(upper, max(lower, round(target)))

    x = origin(0, w, eyes[0]-side/2)
    y = origin(1, h, eyes[1]-side*0.44)
    size = min(side, 1024)
    scale = size/side

    def pixel(p):
        return [round((p[0]-x)*scale), round((p[1]-y)*scale)]

    square = image.crop((x, y, x+side, y+side))
    if size != side:
        square = square.resize((size, size), Image.Resampling.LANCZOS)
    return square, dict(eyes=pixel(left)+pixel(right), mouth=pixel(lips)+[round(width*scale)])


def prepare(source, out, model, framing="balanced"):
    source, out, model = (Path(os.path.abspath(p)) for p in (source, out, model))
    consent._local(out)
    consent.plain_local(out.parent, directory=True)
    if os.path.lexists(out):
        raise FileExistsError("Choose a new output directory")
    weights = consent._read(model, 4*1024**2)
    if hashlib.sha256(weights).hexdigest() != MODEL:
        raise ValueError("Wrong Face Landmarker model")
    photo = decode(consent._read(source, 16*1024**2))
    square, profile = crop(photo, detect(photo, weights), framing)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/"prepared"
        stage.mkdir()
        png = stage/"portrait.png"
        square.save(png, "PNG")
        profile.update(file=png.name, sha256=hashlib.sha256(png.read_bytes()).hexdigest())
        consent._photo(stage, profile)
        (stage/"photo.json").write_text(json.dumps(profile, indent=2)+"\n", encoding="utf8")
        if os.path.lexists(out):
            raise FileExistsError("Output appeared during preparation")
        stage.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--framing", choices=("balanced", "wide"), default="balanced")
    args = parser.parse_args()
    try:
        prepare(args.input, args.out, args.model, args.framing)
    except ValueError as exc:
        sys.exit(str(exc))
    except (OSError, SyntaxError, RuntimeError, ImportError):
        sys.exit("Check the local files, media format and MediaPipe installation")
    print("Prepared portrait.png and photo.json. Separate authorization is required to render.")
