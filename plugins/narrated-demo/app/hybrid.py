"""Compose an illustrated or explicitly pinned synthetic host. No model startup."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import studio
import host_profiles
from studio import digest, load, local, require, run, save


def check_host(info, master_hash, count):
    require(type(info) is dict and all(type(info.get(key)) is int for key in
            ("width", "height", "frames", "sample_rate", "audio_samples", "fps", "schema_version"))
            and info["width"] == info["height"] == 640, "Invalid host metadata")
    require(info["schema_version"] == 1 and info["kind"] == "illustrated_presenter"
            and info["motion"] == "amplitude_only" and info["phonetic_lipsync"] is False
            and info["renderer_sha256"] == digest(Path(__file__).with_name("presenter.py")),
            "Unrecognized presenter")
    require(info["audio_sha256"] == master_hash and info["sample_rate"] == 48000
            and info["audio_samples"] == 800 * count and info["fps"] == 30
            and info["frames"] == (count+1)//2, "Host does not match master")


APPROVED_TRACK = "02812fdf38cddd898cf9b924f435a12270afcb0348f89cd7d01664f755bfbd2e"


def neural_contract(info, master, frames, host=None):
    import neural_face as face
    expected = dict(kind="synthetic_ditto", schema_version=1, width=512, height=512,
                    fps=30, frames=528, sample_rate=48000, audio_samples=844800,
                    audio_sha256=face.MASTER, portrait_sha256=face.PORTRAIT,
                    motion="energy_spectrum", phonetic_lipsync=False, models=face.MODELS,
                    tools=studio.BINARY_HASHES, renderer_sha256=digest(face.__file__),
                    runtime="ort-directml-1.20.1")
    require(type(info) is dict, "Invalid presenter receipt")
    if info.get("motion") == "ctc_visemes_v1":
        import visemes
        require(host is not None, "Missing phone track")
        track = local(local(host)/"phones.json")
        data = load(track)
        require(digest(track) == APPROVED_TRACK, "Unapproved phone track")
        studio.fields(data, {"audio_sha256", "events"})
        require(data["audio_sha256"] == master and type(data["events"]) is list
                and 1 <= len(data["events"]) <= 880, "Invalid acoustic track")
        decoded = []
        for row in data["events"]:
            require(type(row) is list and len(row) == 4 and type(row[0]) is int
                    and type(row[1]) is str and len(row[1]) <= 16, "Bad phone event")
            if row[3] == "ctc":
                decoded.append(row[:2])
        require(visemes.timeline(decoded) == data["events"], "Invalid phone sequence")
        expected.update(motion="ctc_visemes_v1", phonetic_lipsync=True,
                        phone_model=visemes.GRAPH, vocabulary=visemes.VOCAB,
                        driver_sha256=digest(visemes.__file__), phones_sha256=APPROVED_TRACK)
        if info.get("video_sha256") == "c9738e6c209d43ba65a3d33d4c44651d52a2cc490694825879fac761fbbe4cd5" and (
                info.get("renderer_sha256") == "24cff9ddd1454a1f4fe16ebb25340e37592c231c48cb8183be7527eb7864d649"):
            expected.update(renderer_sha256=info["renderer_sha256"],
                            driver_sha256="a9f44e1f37f3c7b34ac555b057c844a84df1e4ccd424b062125c93eaf991cef4")
    elif info.get("renderer_sha256") == "a26aa4bfc819e41665a31edfcaf8a961e64544766f99eacb0fd47f5d3e4fd6d8":
        # Checkpoint 7 renderer, exclusively for its original energy-only receipt.
        require(info.get("video_sha256") == "1d2286631f06e0ce6087097aa47fecb088bec5c679ed4e1c558f10fe10109205",
                "Unrecognized historical video")
        expected["renderer_sha256"] = info["renderer_sha256"]
    studio.fields(info, set(expected) | {"device", "elapsed_seconds", "video_sha256"})
    elapsed = info["elapsed_seconds"]
    require(type(info["device"]) is int and 0 <= info["device"] <= 15
            and type(elapsed) in (float, int) and 0 < elapsed < math.inf
            and isinstance(info["video_sha256"], str)
            and re.fullmatch("[a-f0-9]{64}", info["video_sha256"]), "Invalid receipt data")
    require(master == face.MASTER and frames == 1056
            and all(type(info.get(k)) is type(v) and info[k] == v for k, v in expected.items()),
            "Unrecognized neural presenter or master")


def badge(path, profile=host_profiles.DORA):
    from PIL import Image, ImageDraw, ImageFont
    panel = Image.new("RGB", (448, 108), "#173849")
    draw = ImageDraw.Draw(panel)
    draw.rectangle((0, 0, 447, 3), fill="#7ee4bd")
    draw.text((24, 18), profile.name, font=ImageFont.load_default(size=34), fill="#faf8f2")
    # Pillow's bundled font lacks É. Draw the acute over its ASCII base
    # without depending on a machine-specific font or changing the label.
    font = ImageFont.load_default(size=24)
    prefix, accent, suffix = profile.disclosure.partition("É")
    require(accent and suffix, "Unsupported disclosure")
    draw.text((24, 64), prefix+"E"+suffix, font=font, fill="#7ee4bd")
    x = 24+round(draw.textlength(prefix, font=font)+draw.textlength("E", font=font)/2)
    top = draw.textbbox((24, 64), "E", font=font)[1]
    draw.line((x-2, top-3, x+2, top-7), fill="#7ee4bd", width=2)
    panel.save(path)


def build(project, source, manifest_hash, host, output, runtime, neural_receipt=None):
    project, source, host, output = map(local, (project, source, host, output))
    require(not output.exists() and output.parent.is_dir(), "New destination required")
    studio.verify(project, source, runtime, manifest_hash)
    manifest = load(local(source/"manifest.json"))
    n = manifest["audio_asset"]
    require(type(n) is int, "An external PCM master is required")
    frames = load(local(source/"qa.json"))["frames"]
    report = local(host/"presenter.json")
    receipt = digest(report)
    neural = neural_receipt is not None
    require(not neural or receipt == neural_receipt, "Unexpected neural receipt")
    original = load(report)
    info = {key: original[key] for key in ("width", "height", "frames", "sample_rate",
            "audio_samples", "fps", "schema_version", "kind", "motion", "phonetic_lipsync",
            "renderer_sha256", "audio_sha256", "video_sha256")}
    master_hash = manifest["assets"][n]["sha256"]
    if neural:
        neural_contract(original, master_hash, frames, host)
        info = original
    else:
        check_host(info, master_hash, frames)
    _compose(source, manifest, manifest_hash, host, output, runtime, frames, receipt, info, neural)


def _compose(source, manifest, manifest_hash, host, output, runtime, frames, receipt, info, neural):
    """Internal compositor for validated inputs or a fresh in-process render only."""
    report = local(host/"presenter.json")
    mp4 = local(host/"presenter.mp4")
    require(mp4.is_file() and 0 < mp4.stat().st_size <= 128*1024**2
            and digest(mp4) == info["video_sha256"], "Invalid presenter video")
    tools = studio.tools(runtime)
    options = ["-protocol_whitelist", "file", "-f", "mov", "-enable_drefs", "0",
               "-use_absolute_path", "0"]
    stream, = json.loads(run(tools["ffprobe"], *options, "-count_frames",
                             "-show_streams", "-of", "json", mp4))["streams"]
    require(stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "30/1"
            and stream["width"] == stream["height"] == info["width"]
            and int(stream["nb_read_frames"]) == info["frames"]
            and abs(float(stream["duration"])-info["frames"]/30) < .001,
            "Invalid host duration or format")
    stage = Path(tempfile.mkdtemp(prefix=".hybrid-", dir=output.parent))
    try:
        video = stage/"final.mp4"
        layout = ("[0:v]scale=1440:810,pad=1920:1080:24:134:color=0x102636[canvas];"
                  "[1:v]fps=60,scale=408:408[host];"
                  "[canvas][host]overlay=1488:336:shortest=1,format=yuv420p[v]")
        extra = []
        if neural:
            if info["kind"] == "synthetic_ditto":
                require(info["portrait_sha256"] == host_profiles.DORA.portrait, "Wrong legacy portrait")
                profile = host_profiles.DORA
            else:
                profile = host_profiles.from_receipt(info)
            badge(stage/"badge.png", profile)
            extra = ["-f", "png_pipe", "-i", stage/"badge.png"]
            layout = ("[0:v]scale=1376:774,pad=1920:1080:32:152:color=0x102636[canvas];"
                      "[1:v]fps=60,scale=448:448[host];"
                      "[canvas][host]overlay=1440:262:shortest=1[scene];"
                      "[scene][2:v]overlay=1440:710,format=yuv420p[v]")
        run(tools["ffmpeg"], "-nostdin", "-xerror", "-n", *options, "-i", source/"final.mp4",
            *options, "-i", mp4, *extra, "-filter_complex", layout, "-map", "[v]", "-map", "0:a:0",
            "-c:v", "libx264", "-threads", "4", "-preset", "veryfast", "-crf", "17",
            "-fps_mode", "passthrough", "-c:a", "copy", "-movflags", "+faststart",
            "-map_metadata", "-1", "-map_chapters", "-1", video)
        qa = studio.validate(tools, video, frames, True)
        def audio_hash(path):
            return run(tools["ffmpeg"], "-nostdin", "-i", path, "-map", "0:a:0", "-c:a", "copy",
                       "-f", "hash", "-hash", "sha256", "-").decode("ascii").strip()
        qa["aac"] = audio_hash(video)
        require(qa["aac"] == audio_hash(source/"final.mp4"), "Audio changed")
        save(stage/"qa.json", qa)
        for name in ("captions.srt", "captions.vtt", "timeline.json"):
            shutil.copyfile(local(source/name), stage/name)
            require(digest(stage/name) == manifest["outputs"][name], "Source changed")
        require(digest(mp4) == info["video_sha256"] and digest(report) == receipt
                and digest(source/"final.mp4") == manifest["outputs"]["final.mp4"]
                and digest(source/"manifest.json") == manifest_hash, "Changed during render")
        kind = "hybrid_synthetic_ditto" if neural else "hybrid_illustrated"
        if neural and info["phonetic_lipsync"]:
            shutil.copyfile(local(host/"phones.json"), stage/"phones.json")
            require(digest(stage/"phones.json") == info["phones_sha256"], "Phone track changed")
        save(stage/"manifest.json", {"schema_version": 1, "kind": kind,
             "source_manifest": manifest_hash, "presenter_manifest": receipt, "host": info,
             "renderer_sha256": digest(__file__), "tools": studio.BINARY_HASHES,
             "outputs": {p.name: digest(p) for p in sorted(stage.iterdir())}})
        require(not output.exists(), "Destination already exists")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("project", "source", "manifest_hash", "host", "output"):
        parser.add_argument(name)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--neural-receipt", help="Trusted SHA-256 of synthetic presenter.json")
    args = parser.parse_args()
    try:
        build(**vars(args))
        print(digest(Path(args.output)/"manifest.json"))
    except (ValueError, KeyError, OSError, IndexError, TypeError, subprocess.SubprocessError) as error:
        print(f"Hybrid render failed ({type(error).__name__})", file=sys.stderr)
        sys.exit(1)
