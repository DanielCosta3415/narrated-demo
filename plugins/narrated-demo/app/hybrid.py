"""Compose an illustrated host beside a verified Studio v2 export. No model startup."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import studio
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


def build(project, source, manifest_hash, host, output, runtime):
    project, source, host, output = map(local, (project, source, host, output))
    require(not output.exists() and output.parent.is_dir(), "New destination required")
    studio.verify(project, source, runtime, manifest_hash)
    manifest = load(local(source/"manifest.json"))
    n = manifest["audio_asset"]
    require(type(n) is int, "An external PCM master is required")
    frames = load(local(source/"qa.json"))["frames"]
    report = local(host/"presenter.json")
    receipt = digest(report)
    original = load(report)
    info = {key: original[key] for key in ("width", "height", "frames", "sample_rate",
            "audio_samples", "fps", "schema_version", "kind", "motion", "phonetic_lipsync",
            "renderer_sha256", "audio_sha256", "video_sha256")}
    master_hash = manifest["assets"][n]["sha256"]
    check_host(info, master_hash, frames)
    mp4 = local(host/"presenter.mp4")
    require(mp4.is_file() and 0 < mp4.stat().st_size <= 128*1024**2
            and digest(mp4) == info["video_sha256"], "Invalid presenter video")
    tools = studio.tools(runtime)
    options = ["-protocol_whitelist", "file", "-f", "mov", "-enable_drefs", "0",
               "-use_absolute_path", "0"]
    stream, = json.loads(run(tools["ffprobe"], *options, "-count_frames",
                             "-show_streams", "-of", "json", mp4))["streams"]
    require(stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "30/1"
            and stream["width"] == stream["height"] == 640
            and int(stream["nb_read_frames"]) == info["frames"]
            and abs(float(stream["duration"])-info["frames"]/30) < .001,
            "Invalid host duration or format")
    stage = Path(tempfile.mkdtemp(prefix=".hybrid-", dir=output.parent))
    try:
        video = stage/"final.mp4"
        layout = ("[0:v]scale=1440:810,pad=1920:1080:24:134:color=0x102636[canvas];"
                  "[1:v]fps=60,scale=408:408[host];"
                  "[canvas][host]overlay=1488:336:shortest=1,format=yuv420p[v]")
        run(tools["ffmpeg"], "-nostdin", "-xerror", "-n", *options, "-i", source/"final.mp4",
            *options, "-i", mp4, "-filter_complex", layout, "-map", "[v]", "-map", "0:a:0",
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
        save(stage/"manifest.json", {"schema_version": 1, "kind": "hybrid_illustrated",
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
    args = parser.parse_args()
    try:
        build(**vars(args))
        print(digest(Path(args.output)/"manifest.json"))
    except (ValueError, KeyError, OSError, IndexError, TypeError, subprocess.SubprocessError) as error:
        print(f"Hybrid render failed ({type(error).__name__})", file=sys.stderr)
        sys.exit(1)
