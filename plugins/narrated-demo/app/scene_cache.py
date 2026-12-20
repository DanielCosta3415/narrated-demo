"""Incremental Studio v2 visual scenes. Use a private trusted cache per project.

No imported origins or animated presenters. The optional cancellation marker
is checked between stages, not during individual media subprocesses. A repeated
invocation can reuse completed scenes, but must choose a new output directory.
Cached clips are encoded separately before the final H.264 composition.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import studio
from studio import asset, count, digest, fields, load, local, require, save


class Cancelled(Exception):
    pass


def signature(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def copy_checked(source, target, expected):
    with source.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    require(digest(target) == expected, "Media changed")


def visual_plan(root, scene, dependencies, hashes):
    fields(scene, ("source", "frames"), ("start", "caption", "caption_frames", "pip"))
    require("caption_frames" not in scene or "caption" in scene, "Missing caption")
    frames = count(scene["frames"])
    start = count(scene.get("start", 0), 36000, 0)
    src = asset(root, scene["source"], (".mp4", ".png"))
    require(not start or src.suffix == ".mp4", "Trimmed slide")
    visual = {"source": "source"+src.suffix, "frames": frames, "start": start}
    sources = {visual["source"]: src}
    if "pip" in scene:
        pip = scene["pip"]
        fields(pip, ("source", "frames"))
        visual["pip"] = {"source": "pip.png", "frames": count(pip["frames"], frames)}
        sources["pip.png"] = asset(root, pip["source"], (".png",))
    for path in sources.values():
        if path not in hashes:
            hashes[path] = digest(path)
    key = signature({"schema_version": 1, "renderer": dependencies, "visual": visual,
                     "inputs": {name: hashes[path] for name, path in sources.items()}})
    return key, visual, sources


def ensure_clip(cache, plan, hashes, runtime, check, verify_only):
    key, visual, sources = plan
    entry = local(cache/key)
    hit = entry.exists()
    if not hit:
        require(not verify_only, "Cache entry unavailable")
        with tempfile.TemporaryDirectory(dir=cache, prefix=".scene-") as temp:
            workspace = Path(temp)
            for name, path in sources.items():
                copy_checked(path, workspace/name, hashes[path])
            doc = workspace/"scene.json"
            save(doc, {"schema_version": 2, "scenes": [visual]})
            check()
            studio.build(doc, workspace/"render", runtime)
            check()
            ready = workspace/"ready"
            ready.mkdir()
            (workspace/"render"/"final.mp4").rename(ready/"clip.mp4")
            save(ready/"receipt.json", {"schema_version": 1, "key": key,
                                        "sha256": digest(ready/"clip.mp4")})
            require(not entry.exists(), "Concurrent cache writer")
            ready.rename(entry)
    clip = asset(entry, "clip.mp4", (".mp4",))
    receipt = load(local(entry/"receipt.json"))
    require(receipt == {"schema_version": 1, "key": key, "sha256": digest(clip)},
            "Corrupt cache, choose a new cache directory")
    return clip, receipt["sha256"], hit


def build(project, output, runtime, cache, cancel_file=None, expected=None):
    """Render, or verify with a trusted cache.json digest. Never retry a failure."""
    project, output, runtime, cache = map(local, (project, output, runtime, cache))
    marker = local(cancel_file) if cancel_file is not None else None

    def check():
        if marker is not None and marker.exists():
            raise Cancelled()

    check()
    verify_only = expected is not None
    if verify_only:
        audit = local(output/"cache.json")
        require(digest(audit) == expected, "Cache audit changed")
        previous = load(audit)
    else:
        require(output.parent.is_dir() and not output.exists(), "New output required")
    require(cache != output and output not in cache.parents and cache not in output.parents
            and cache != project.parent and cache not in project.parents, "Separate cache required")
    root = project.parent
    require(not local(root/"origin.json").exists() and not local(root/"presenter.json").exists(),
            "Use the dedicated provenance-aware pipeline")
    hashes = {project: digest(project), runtime: digest(runtime)}
    doc = load(project)
    fields(doc, ("schema_version", "scenes"), ("audio",))
    require(type(doc["schema_version"]) is int and doc["schema_version"] == 2
            and type(doc["scenes"]) is list and 1 <= len(doc["scenes"]) <= 12, "Studio v2 only")
    studio.tools(runtime)
    dependencies = {"studio": digest(studio.__file__), "adapter": digest(__file__),
                    "tools": studio.BINARY_HASHES}
    plans = [visual_plan(root, scene, dependencies, hashes) for scene in doc["scenes"]]
    count(sum(scene["frames"] for scene in doc["scenes"]))
    if "audio" in doc:
        audio = asset(root, doc["audio"], (".wav",))
        hashes[audio] = digest(audio)
    if not verify_only:
        cache.mkdir(exist_ok=True)
    report = {"schema_version": 1, "project_sha256": hashes[project],
              "renderer": dependencies, "scenes": []}
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".assembly-") as temp:
        work = Path(temp)
        assembled = {"schema_version": 2, "scenes": []}
        if "audio" in doc:
            assembled["audio"] = "master.wav"
            copy_checked(audio, work/"master.wav", hashes[audio])
        for index, (scene, plan) in enumerate(zip(doc["scenes"], plans, strict=True)):
            check()
            clip, checksum, hit = ensure_clip(cache, plan, hashes, runtime, check, verify_only)
            name = f"scene-{index}.mp4"
            copy_checked(clip, work/name, checksum)
            item = {k: scene[k] for k in ("frames", "caption", "caption_frames") if k in scene}
            assembled["scenes"].append(dict(item, source=name))
            report["scenes"].append({"key": plan[0], "sha256": checksum, "hit": hit})
        save(work/"assembled.json", assembled)
        stage = work/"render"
        check()
        if verify_only:
            for fresh, old in zip(report["scenes"], previous["scenes"], strict=True):
                fresh["hit"] = old["hit"]
            report["manifest_sha256"] = previous["manifest_sha256"]
            require(report == previous, "Cached dependencies changed")
            studio.verify(work/"assembled.json", output, runtime, report["manifest_sha256"])
            check()
            require(all(digest(path) == h for path, h in hashes.items()), "Source changed")
            return report
        studio.build(work/"assembled.json", stage, runtime)
        check()
        report["manifest_sha256"] = digest(stage/"manifest.json")
        save(stage/"cache.json", report)
        require(all(digest(path) == expected for path, expected in hashes.items()), "Source changed")
        require(not output.exists(), "Destination exists")
        check()
        stage.rename(output)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("output")
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--cache", required=True)
    parser.add_argument("--cancel-file")
    parser.add_argument("--check", metavar="CACHE_JSON_SHA256",
                        help="Verify against the original receipt and retained private cache")
    args = parser.parse_args()
    try:
        result = build(args.project, args.output, args.runtime, args.cache, args.cancel_file, args.check)
        print(json.dumps(dict(result, cache_json_sha256=digest(Path(args.output)/"cache.json"))))
    except (KeyboardInterrupt, Cancelled):
        print("Cancelled", file=sys.stderr)
        sys.exit(130)
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError, EOFError, wave.Error) as exc:
        print(f"Scene cache failed ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
