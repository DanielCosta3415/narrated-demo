"""Offline project inspection and explicitly inactive reference drafts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import wave

from . import consent
from .__main__ import project, require


def inspect(file):
    consent.plain_local(file)
    doc = project(file)
    require(doc["voice"] != "QwenLab", "QwenLab requires the fixed synthetic probe")
    scenes = doc["scenes"]
    clone = doc["voice"] == "QwenClone"
    avatar = any("presenter" in s for s in scenes)
    neural = doc.get("presenter_engine") == "liveportrait"
    require(not neural or avatar, "LivePortrait requires presenter scenes")
    require(not clone or all(len(s["text"]) <= 160 for s in scenes), "Clone narration exceeds 160 characters")
    limit = 3600 if neural else 1800
    require(all("presenter" not in s or s["frames"] <= limit for s in scenes), "Presenter scene too long")
    return doc, dict(voice=doc["voice"], scenes=len(scenes),
                     declared_frames=sum(s["frames"] for s in scenes),
                     voice_batches=(len(scenes)+7)//8 if clone else 0,
                     avatar=doc.get("presenter_engine", "relief") if avatar else None,
                     grant_required=clone or avatar)


def draft(file, output, voice=None, photo=None):
    doc, summary = inspect(file)
    clone, avatar = doc["voice"] == "QwenClone", bool(summary["avatar"])
    require(summary["grant_required"] and clone == bool(voice) and avatar == bool(photo),
            "Select only the required reference profiles")
    consent.plain_local(output.parent, directory=True)
    consent._local(output)
    require(not output.is_relative_to(file.parent) and not os.path.lexists(output),
            "Use a new private directory outside the project")
    raw = consent._read(file, 65536)
    require(consent._json(raw) == doc, "Project changed")
    data = dict(schema_version=1, purpose="local-studio-render", authorized=False, revoked=False,
                expires_at="1970-01-01T00:00:00Z", project_sha256=hashlib.sha256(raw).hexdigest())
    assets = {}
    for scene in doc["scenes"]:
        for item in (scene, scene.get("overlay", {})):
            if "source" in item:
                name = item["source"]
                source = file.parent/name
                info = consent._inspect(source)
                require(0 < info.st_size <= 256*1024**2, "Invalid asset")
                with source.open("rb") as stream:
                    assets[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if assets:
        data["assets"] = assets
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)/"private"
        folder.mkdir()
        for key, profile, load in (("voice", voice, consent._voice), ("photo", photo, consent._photo)):
            if profile:
                entry = consent._json(consent._read(profile, 16384))
                result = load(profile.parent, entry)
                (folder/entry["file"]).write_bytes(result[key])
                data[key] = entry
        (folder/"grant.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
        require(not os.path.lexists(output), "Output already exists")
        folder.rename(output)
    return dict(summary, authorized=False)


def preflight(file, grant=None):
    doc, summary = inspect(file)
    consent.authorize(file, grant, doc, doc["voice"] == "QwenClone", bool(summary["avatar"]))
    return dict(summary, inputs_checked=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("action", choices=("draft", "preflight"))
    parser.add_argument("project", type=Path)
    for name in ("out", "photo", "voice", "grant"):
        parser.add_argument("--"+name, type=Path)
    args = parser.parse_args()
    for key, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, key, Path(os.path.abspath(value)))
    file = args.project
    if args.action == "draft":
        if not args.out or args.grant:
            parser.error("draft requires --out and cannot authorize")
        result = draft(file, args.out, args.voice and args.voice,
                       args.photo and args.photo)
    else:
        if args.out or args.voice or args.photo:
            parser.error("preflight takes a project and optional --grant")
        result = preflight(file, args.grant and args.grant)
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, wave.Error, EOFError, RecursionError) as exc:
        raise SystemExit(str(exc) if isinstance(exc, ValueError) else "Invalid local input") from None
