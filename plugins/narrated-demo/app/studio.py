"""Local Studio v2. Trusted project, untrusted text, no service or model startup."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import wave

from runtime import BINARY_HASHES, digest

FPS = 60
MAX_FRAMES = 60 * FPS
FORMATS = {".png": "png_pipe", ".mp4": "mov", ".wav": "wav"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(value):
    require(not str(value).startswith(("\\", "//")), "Network path")
    path = Path(value)
    require(not str(path).startswith(("\\", "//")) and ":" not in str(path)[len(path.drive):]
            and ".." not in path.parts and (not path.drive or path.is_absolute()), "Non-local path")
    path = path.absolute()
    for parent in (*reversed(path.parents), path):
        require(not parent.is_symlink() and not parent.is_junction(), "Linked path")
    return path


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate key")
    return obj


def load(path):
    require(path.is_file() and path.stat().st_size <= 65536, "Invalid JSON file")
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")


def fields(item, required, optional=()):
    require(type(item) is dict and set(required) <= item.keys()
            and item.keys() <= set(required).union(optional), "Invalid schema")


def count(value, maximum=MAX_FRAMES, minimum=1):
    require(type(value) is int and minimum <= value <= maximum, "Frame range")
    return value


def asset(root, name, allowed):
    require(isinstance(name, str) and re.fullmatch(r"[\w -]{1,96}\.[a-z0-9]+", name)
            and not re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d) *", Path(name).stem),
            "Invalid asset name")
    path = local(root / name)
    require(path.suffix in allowed and path.is_file() and 0 < path.stat().st_size <= 512*1024**2,
            "Missing or oversized asset")
    return path


def tools(config):
    data = load(local(config))
    require(data["schema_version"] == 1, "Runtime version")
    result = {}
    for key, expected in BINARY_HASHES.items():
        require(Path(data[key]).is_absolute(), "Absolute tool path required")
        path = local(data[key])
        require(path.is_file() and digest(path) == expected, "Unsupported media tool")
        result[key] = path
    return result


def run(tool, *args):
    return subprocess.run([tool, "-v", "error", *args], check=True, timeout=180,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout


def inspect_video(probe, options):
    streams = json.loads(run(probe, *options, "-show_entries",
                             "stream=codec_type,codec_name,width,height,avg_frame_rate,sample_aspect_ratio"
                             ":stream_side_data=rotation", "-of", "json"))["streams"]
    video = [s for s in streams if s["codec_type"] == "video"]
    require(len(video) == 1 and video[0]["codec_name"] in ("h264", "png"), "Video format")
    meta = video[0]
    require(0 < meta["width"] <= 4096 and 0 < meta["height"] <= 4096
            and meta["width"]*meta["height"] <= 4096*2160, "Resolution limit")
    require(not any(x.get("rotation") for x in meta.get("side_data_list", [])), "Rotate before import")
    if meta["codec_name"] == "png":
        meta.pop("avg_frame_rate", None)
    return meta


def stamp(frame, separator):
    seconds, ms = divmod((frame*1000 + FPS//2)//FPS, 1000)
    return f"00:{seconds//60:02}:{seconds%60:02}{separator}{ms:03}"


def subtitles(folder, timeline):
    for suffix, sep in (("srt", ","), ("vtt", ".")):
        lines = ["WEBVTT", ""] if suffix == "vtt" else []
        index = 0
        for item in timeline:
            if "caption" in item:
                index += 1
                begin, end = item["caption_frames"]
                lines.extend([str(index), f"{stamp(begin, sep)} --> {stamp(end, sep)}",
                              item["caption"], ""])
        (folder/f"captions.{suffix}").write_text("\n".join(lines)+"\n", encoding="utf8")


def validate(tool, file, frames, audio):
    run(tool["ffmpeg"], "-nostdin", "-xerror", "-i", file, "-map", "0:v",
        "-map", "0:a?", "-f", "null", "-")
    info = json.loads(run(tool["ffprobe"], "-show_streams", "-of", "json", file))
    streams = info["streams"]
    video = streams[0]
    require(len(streams) == 1 + audio and video["codec_name"] == "h264"
            and (video["width"], video["height"]) == (1920, 1080)
            and video["avg_frame_rate"] == "60/1", "Output format")
    pts = json.loads(run(tool["ffprobe"], "-select_streams", "v:0", "-show_frames",
                         "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", file))["frames"]
    require(len(pts) == frames and all(abs(float(x["best_effort_timestamp_time"])-i/FPS) < .00001
                                       for i, x in enumerate(pts)), "Truncated source or bad cadence")
    if audio:
        a = streams[1]
        require(a["codec_name"] == "aac" and a["sample_rate"] == "48000"
                and a["channels"] == 1 and abs(float(a["duration"])-frames/FPS) < .022
                and abs(float(a["start_time"])) < .001, "Audio timing")
    return {"technical": "pass", "frames": frames, "sha256": digest(file),
            "listening": "not_verified", "visual": "not_verified", "approval": "not_verified"}


def compose(project, folder, tool):
    doc = load(project)
    fields(doc, ("schema_version", "scenes"), ("audio",))
    require(type(doc["schema_version"]) is int and doc["schema_version"] == 2
            and type(doc["scenes"]) is list and 1 <= len(doc["scenes"]) <= 12, "Studio v2 only")
    inputs, filters, timeline, sources = [], [], [], []
    hashes = {project: digest(project)}

    def add(name, *allowed):
        path = asset(project.parent, name, allowed)
        index = len(sources)
        options = ["-protocol_whitelist", "file", "-f", FORMATS[path.suffix]]
        if path.suffix == ".mp4":
            options.extend(["-enable_drefs", "0", "-use_absolute_path", "0"])
        hashes.setdefault(path, digest(path))
        meta = {} if path.suffix == ".wav" else inspect_video(tool["ffprobe"], [*options, path])
        inputs.extend(options)
        if path.suffix == ".png":
            inputs.extend(["-framerate", "60", "-loop", "1"])
        inputs.extend(["-i", path])
        sources.append({"sha256": hashes[path], "native": meta})
        return index

    total = 0
    for i, scene in enumerate(doc["scenes"]):
        fields(scene, ("source", "frames"), ("start", "caption", "caption_frames", "pip"))
        require("caption_frames" not in scene or "caption" in scene, "Missing caption")
        frames = count(scene["frames"])
        start = count(scene.get("start", 0), 36000, 0)
        index = add(scene["source"], ".mp4", ".png")
        require(not start or scene["source"].endswith(".mp4"), "Cannot trim slide")
        item = {"in": total, "out": total+frames, "source_start": start, "asset": index}
        total = count(total + frames)
        if "caption" in scene:
            text = scene["caption"]
            require(isinstance(text, str) and text.isprintable() and text.strip() and len(text) <= 180
                    and not any(x in text for x in ("<", ">", "&", "{", "}")), "Invalid caption")
            item["caption"] = text
            window = scene.get("caption_frames", [0, frames])
            require(type(window) is list and len(window) == 2, "Caption window")
            begin = count(window[0], frames-1, 0)
            end = count(window[1], frames, begin+1)
            item["caption_frames"] = [item["in"]+begin, item["in"]+end]
        chain = (f"[{index}:v:0]setpts=PTS-STARTPTS,fps=60,trim=start_frame={start}:end_frame={start+frames},"
                 "setpts=N/(60*TB),scale=1920:1080:force_original_aspect_ratio=decrease:"
                 "force_divisible_by=2:reset_sar=1,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")
        if "pip" in scene:
            pip = scene["pip"]
            fields(pip, ("source", "frames"))
            length = count(pip["frames"], frames)
            logo = add(pip["source"], ".png")
            item["pip"] = {"asset": logo, "frames": length}
            filters.append(chain+f"[bg{i}]")
            filters.append(f"[{logo}:v]trim=end_frame={length},scale=480:270:"
                           f"force_original_aspect_ratio=decrease:reset_sar=1,setsar=1[fg{i}]")
            chain = f"[bg{i}][fg{i}]overlay=W-w-32:32:eof_action=pass:enable='lt(n,{length})'"
        filters.append(chain+f"[v{i}]")
        timeline.append(item)
    filters.append("".join(f"[v{i}]" for i in range(len(timeline)))+
                   f"concat=n={len(timeline)}:v=1:a=0,settb=1/60,setpts=N[out]")
    maps = ["-map", "[out]"]
    if "audio" in doc:
        track = add(doc["audio"], ".wav")
        with wave.open(str(inputs[-1]), "rb") as stream:
            require(stream.getparams()[:4] == (1, 2, 48000, total*800)
                    and len(stream.readframes(total*800)) == total*1600, "WAV duration or format")
            sources[track]["native"] = {"codec_name": "pcm_s16le", "channels": 1,
                                         "sample_rate": 48000, "samples": stream.getnframes()}
        maps.extend(["-map", f"{track}:a:0", "-c:a", "aac", "-b:a", "192k"])
    origin = local(project.parent/"origin.json")
    if origin.exists():
        provenance = load(origin)
        require(type(provenance) is dict and provenance.get("intermediates_authenticated_by_v1") is False
                and type(provenance.get("files")) is dict
                and provenance["files"] == {p.name: h for p,h in hashes.items() if p != project},
                "Imported assets changed")
        hashes[origin] = digest(origin)
    file = folder/"final.mp4"
    run(tool["ffmpeg"], "-nostdin", "-xerror", "-n", *inputs, "-filter_complex", ";".join(filters),
        *maps, "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264", "-threads", "4",
        "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-fps_mode", "passthrough",
        "-movflags", "+faststart", file)
    qa = validate(tool, file, total, "audio" in doc)
    run(tool["ffmpeg"], "-nostdin", "-i", file, "-frames:v", "1",
        "-vf", "scale=960:540", folder/"preview.png")
    require(all(digest(p) == h for p, h in hashes.items()), "Source changed during render")
    subtitles(folder, timeline)
    save(folder/"timeline.json", {"schema_version": 2, "fps": [60, 1], "scenes": timeline})
    save(folder/"qa.json", qa)
    save(folder/"manifest.json", {"schema_version": 2, "project_sha256": hashes[project],
        "renderer_sha256": digest(__file__), "tools": BINARY_HASHES, "assets": sources,
        "origin_sha256": hashes.get(origin),
        "audio_asset": len(sources)-1 if "audio" in doc else None,
        "outputs": {p.name: digest(p) for p in sorted(folder.iterdir())}})


def verify(project, folder, runtime, expected):
    """Recheck a complete render against a digest kept outside the output."""
    tool = tools(runtime)
    project, folder = local(project), local(folder)
    manifest = local(folder/"manifest.json")
    require(digest(manifest) == expected, "Manifest changed")
    record = load(manifest)
    require(record["schema_version"] == 2 and record["tools"] == BINARY_HASHES
            and record["renderer_sha256"] == digest(__file__)
            and record["project_sha256"] == digest(project), "Stale render")
    doc = load(project)
    origin = local(project.parent/"origin.json")
    require(record["origin_sha256"] == (digest(origin) if origin.exists() else None),
            "Origin changed")
    names = []
    for scene in doc["scenes"]:
        names.append(scene["source"])
        if "pip" in scene:
            names.append(scene["pip"]["source"])
    if "audio" in doc:
        names.append(doc["audio"])
    for name, meta in zip(names, record["assets"], strict=True):
        require(digest(asset(project.parent, name, FORMATS)) == meta["sha256"], "Changed source")
    require(set(record["outputs"]) == {"final.mp4", "timeline.json", "qa.json",
                                        "preview.png", "captions.srt", "captions.vtt"}, "Outputs")
    for name, expected_hash in record["outputs"].items():
        require(digest(local(folder/name)) == expected_hash, "Changed output")
    frames = sum(scene["frames"] for scene in doc["scenes"])
    fresh = validate(tool, folder/"final.mp4", frames, "audio" in doc)
    require(load(folder/"qa.json") == fresh, "QA mismatch")


def build(project, output, runtime):
    project, output = local(project), local(output)
    require(output.parent.is_dir() and not output.exists(), "Choose a new output directory")
    tool = tools(runtime)
    stage = Path(tempfile.mkdtemp(prefix=".studio-", dir=output.parent))
    try:
        compose(project, stage, tool)
        require(not output.exists(), "Destination exists")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("output")
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--check", metavar="MANIFEST_SHA256", help="Revalidate without writing")
    args = parser.parse_args()
    try:
        if args.check is not None:
            verify(args.project, args.output, args.runtime, args.check)
            print("Verified")
        else:
            build(args.project, args.output, args.runtime)
            print(digest(Path(args.output)/"manifest.json"))
    except (ValueError, KeyError, OSError, TypeError, EOFError, wave.Error, subprocess.SubprocessError) as exc:
        print(f"Studio failed ({type(exc).__name__}). Check project, media and runtime.", file=sys.stderr)
        sys.exit(1)
