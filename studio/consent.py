"""Validate an operator-supplied local declaration, never a credential from project JSON.

Use private directories and a trusted local clock. Recheck immediately before
publishing and compare the returned snapshots with those used for inference.
An attacker able to rewrite the declaration can also change its permissions.
"""
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import wave


def _check(condition):
    if not condition:
        raise ValueError("Local authorization denied")


def _local(path):
    # Reject network syntax and device names before any filesystem access.
    _check(isinstance(path, Path) and path.is_absolute())
    if os.name == "nt":
        _check(re.fullmatch(r"[A-Za-z]:", path.drive))
        import ctypes
        # Only local removable, fixed and RAM volumes are eligible.
        _check(ctypes.windll.kernel32.GetDriveTypeW(path.anchor) in (2, 3, 6))
    _check(not str(path).startswith(("//", "\\\\")))
    for part in path.parts[1:]:
        _check(part not in {".", ".."} and not part.endswith((" ", "."))
               and not set(part).intersection(':<>|?*"\\/')
               and part.isprintable() and not PureWindowsPath(part).is_reserved())


def plain_local(path, *, directory=False):
    """Reject remote volumes and every reparse ancestor before loading operators' inputs."""
    _local(path)
    for item in (*reversed(path.parents), path):
        info = item.lstat()
        _check(not stat.S_ISLNK(info.st_mode) and
               not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    _check(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
    return info


def local_job(file, runtime, output, grant, voice_lab, graphics, reuse, probe):
    _local(output)
    plain_local(output.parent, directory=True)
    plain_local(file)
    plain_local(runtime)
    _check(not runtime.is_relative_to(file.parent))
    for folder in (voice_lab, graphics):
        if folder is not None:
            plain_local(folder, directory=True)
            _check(not folder.is_relative_to(file.parent) and not file.is_relative_to(folder))
    if grant is not None:
        plain_local(grant)
    if reuse is not None or probe is not None:
        raise ValueError("Protected jobs require fresh isolated inputs")


def _inspect(path):
    info = plain_local(path)
    _check(info.st_nlink == 1)
    return info


def _read(path, limit):
    _local(path)
    before = _inspect(path)
    _check(0 < before.st_size <= limit)
    with path.open("rb") as source:
        opened = os.fstat(source.fileno())
        _check(os.path.samestat(before, opened))
        data = source.read(limit + 1)
        after = _inspect(path)
        _check(os.path.samestat(opened, after) and before.st_size == len(data) == after.st_size
               and before.st_mtime_ns == after.st_mtime_ns)
    return data


def _object(pairs):
    _check(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def _json(data):
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=_object)


def _matches(data, digest):
    _check(type(digest) is str and hashlib.sha256(data).hexdigest() == digest.lower())


def _asset(folder, profile, suffix, fields, limit):
    _check(type(profile) is dict and set(profile) == {"file", "sha256"} | fields)
    name = profile["file"]
    _check(type(name) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,72}\." + suffix, name))
    data = _read(folder / name, limit)
    _matches(data, profile["sha256"])
    return data


def _voice(folder, profile):
    data = _asset(folder, profile, "wav", {"transcript"}, 2_000_000)
    text = profile["transcript"]
    _check(type(text) is str and text.strip() and len(text) <= 500 and text.isprintable()
           and not set(text).intersection("<>"))
    _check(int.from_bytes(data[4:8], "little") + 8 == len(data))
    with wave.open(BytesIO(data)) as audio:
        _check(audio.getnchannels() == 1 and audio.getsampwidth() == 2
               and audio.getcomptype() == "NONE")
        rate, frames = audio.getframerate(), audio.getnframes()
        _check(16000 <= rate <= 48000 and 3 * rate <= frames <= 15 * rate)
        pcm = audio.readframes(frames + 1)
        _check(len(pcm) == 2 * frames and any(pcm))
    return {"voice": data, "transcript": text}


def _photo(folder, profile):
    from PIL import Image
    data = _asset(folder, profile, "png", {"mouth", "eyes"}, 16 * 1024**2)
    size = int.from_bytes(data[16:20], "big")
    _check(256 <= size <= 2048 and size == int.from_bytes(data[20:24], "big"))
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        _check(image.size == (size, size) and image.n_frames == 1 and image.mode in ("RGB", "RGBA"))
        image.verify()
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        image.load()
    mouth, eyes = profile["mouth"], profile["eyes"]
    _check(type(mouth) is list and len(mouth) == 3 and type(eyes) is list and len(eyes) == 4)
    _check(all(type(v) is int and 0 < v < size for v in mouth + eyes))
    x, y, width = mouth
    left, ly, right, ry = eyes
    _check(left < x < right and max(ly, ry) < y and width / 2 < min(x, size - x))
    return {"photo": data, "mouth": mouth, "eyes": eyes}


def _authorize(file, grant, project, needs_voice, needs_photo):
    _check(type(needs_voice) is bool and type(needs_photo) is bool)
    if not (needs_voice or needs_photo):
        _check(grant is None)
        return {}
    _local(file)
    _local(grant)
    _check(not grant.is_relative_to(file.parent))
    declaration = _json(_read(grant, 16384))
    inputs = set()
    for scene in project["scenes"]:
        if "source" in scene:
            inputs.add(scene["source"])
        if "overlay" in scene:
            inputs.add(scene["overlay"]["source"])
    keys = {"schema_version", "purpose", "authorized", "revoked", "expires_at", "project_sha256"}
    if inputs:
        keys.add("assets")
    if needs_voice:
        keys.add("voice")
    if needs_photo:
        keys.add("photo")
    _check(type(declaration) is dict and set(declaration) == keys)
    _check(type(declaration["schema_version"]) is int and declaration["schema_version"] == 1
           and declaration["purpose"] == "local-studio-render"
           and declaration["authorized"] is True and declaration["revoked"] is False)
    deadline = datetime.fromisoformat(declaration["expires_at"])
    _check(deadline.tzinfo is not None and datetime.now(timezone.utc) < deadline)
    source = _read(file, 65536)
    _matches(source, declaration["project_sha256"])
    _check(type(project) is dict and json.dumps(_json(source), sort_keys=True, allow_nan=False)
           == json.dumps(project, sort_keys=True, allow_nan=False))
    result = {}
    if inputs:
        assets = declaration["assets"]
        _check(type(assets) is dict and set(assets) == inputs)
        for name in inputs:
            _check(re.fullmatch(r"[A-Za-z0-9_-]{1,72}\.(png|mp4)", name))
            info = _inspect(file.parent/name)
            _check(0 < info.st_size <= 256 * 1024**2)
            with (file.parent/name).open("rb") as stream:
                digest = hashlib.file_digest(stream,"sha256").hexdigest()
            _check(type(assets[name]) is str and digest == assets[name].lower())
        result["assets"] = {k:v.lower() for k,v in assets.items()}
    if needs_voice:
        result.update(_voice(grant.parent, declaration["voice"]))
    if needs_photo:
        result.update(_photo(grant.parent, declaration["photo"]))
    _check(datetime.now(timezone.utc) < deadline)
    return result


def authorize(file: Path, grant: Path | None, project: dict,
              needs_voice: bool, needs_photo: bool) -> dict:
    """Return the approved snapshots or fail without exposing private paths or text."""
    try:
        return _authorize(file, grant, project, needs_voice, needs_photo)
    except (ValueError, TypeError, OSError, EOFError, SyntaxError, wave.Error,
            OverflowError, RecursionError):
        raise ValueError("Local authorization denied") from None
