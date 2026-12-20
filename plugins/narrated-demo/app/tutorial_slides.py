"""Build a Studio project from a trusted single-unit v1 tutorial with three cues."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import wave

from studio import digest, load, local, require, save


def prepare(source, opening, closing, target):
    source, target = local(source), local(target)
    require(target.parent.is_dir() and not target.exists(), "Choose a new project directory")
    qa = load(local(source/"qa.json"))
    manifest = load(local(source/"manifest.json"))
    timeline = load(local(source/"timeline.json"))
    require(qa["technical"]["status"] == manifest["status"] == "pass"
            and manifest["output_sha256"] == qa["sha256"] == digest(local(source/"final.mp4")),
            "Invalid v1 export")
    signature = hashlib.sha256(json.dumps(timeline, sort_keys=True, ensure_ascii=False).encode())
    require(signature.hexdigest() == qa["timeline_sha256"] and timeline["schema_version"] == 1,
            "Invalid v1 timeline")
    config = manifest["config"]
    require((config["width"], config["height"], config["fps"]) == (1920, 1080, 60),
            "Unsupported v1 profile")
    part, = timeline["parts"]
    require([u["phase"] for u in part["utterances"]] == ["before", "during", "after"]
            and len(timeline["captions"]) == 3, "Expected three cues")
    total = round(timeline["duration"]*60)
    require(0 < total <= 3600, "Duration")
    start = round(part["lead"]*60)
    end = start + round(part["visual_duration"]*60)
    require(0 < start < end < total, "Invalid visual span")
    paths = {"opening.png": local(opening), "closing.png": local(closing),
             "master.mp4": local(source/"master.mp4"), "narration.wav": local(source/"narration.wav")}
    require(all(p.is_file() and p.suffix == Path(k).suffix and p.stat().st_size <= 512*1024**2
                for k, p in paths.items()), "Unsupported inputs")
    with wave.open(str(paths["narration.wav"]), "rb") as track:
        require(track.getparams()[:4] == (1, 2, 48000, total*800), "PCM mismatch")
    scenes = []
    spans = [("opening.png", 0, start), ("master.mp4", start, end), ("closing.png", end, total)]
    for (name, first, last), caption in zip(spans, timeline["captions"], strict=True):
        a, b = [round(caption[k]*60) for k in ("start", "end")]
        require(first <= a < b <= last, "Cue crosses cut")
        scenes.append({"source": name, "frames": last-first, "start": first if first == start else 0,
                       "caption": " ".join(caption["text"].split()), "caption_frames": [a-first, b-first]})
    stage = Path(tempfile.mkdtemp(prefix=".import-", dir=target.parent))
    try:
        for name, path in paths.items():
            shutil.copyfile(path, stage/name)
        save(stage/"project.json", {"schema_version": 2, "scenes": scenes, "audio": "narration.wav"})
        save(stage/"origin.json", {"v1_final": qa["sha256"], "v1_timeline": qa["timeline_sha256"],
             "intermediates_authenticated_by_v1": False,
             "files": {k: digest(stage/k) for k in paths}})
        stage.rename(target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "opening", "closing", "target"):
        parser.add_argument(name)
    args = parser.parse_args()
    try:
        prepare(args.source, args.opening, args.closing, args.target)
    except (ValueError, OSError, KeyError, TypeError, wave.Error, EOFError) as exc:
        print(f"Cannot prepare project ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
