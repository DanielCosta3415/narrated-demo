"""Import the trusted local Windows labs into a fresh private directory, offline."""
import json
from pathlib import Path
import shutil
import sys
from uuid import uuid4


def copy(source, dest):
    if source.is_symlink() or source.is_junction() or source.resolve() != source:
        raise ValueError(f"Redirected dependency: {source}")
    if source.is_file():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    elif source.is_dir():
        dest.mkdir(parents=True)
        for item in source.iterdir():
            if item.name not in {"__pycache__", ".links", ".temp"} and item.suffix != ".pyc":
                copy(item, dest/item.name)
    else:
        raise ValueError(f"Missing dependency: {source}")


def prepare(source, dest):
    if dest.exists() or dest.resolve() != dest or dest.is_relative_to(source):
        raise ValueError("Use a fresh local destination outside the source")
    runtime = json.loads((source/"rt/runtime.json").read_text(encoding="utf-8-sig"))
    version = Path(runtime["python"]).parents[2]
    if version.parent != source/"rt/versions":
        raise ValueError("Unknown runtime location")
    final = dest
    dest = final.with_name("import-" + uuid4().hex)
    dest.mkdir(parents=True)
    for folder in ("python", "venv", "media", "node", "node-deps", "browsers"):
        print("Import", folder, flush=True)
        copy(version/folder, dest/folder)
    for key in ("model", "voices"):
        file = Path(runtime[key])
        if file.parent != source/"rt/downloads":
            raise ValueError("Unexpected model path")
        copy(file, dest/file.name)
        runtime[key] = str(final/file.name)
    for key in ("python", "ffmpeg", "ffprobe", "node", "node_deps", "browsers"):
        runtime[key] = str(final/Path(runtime[key]).relative_to(version))
    for item in ("voice-lab3/venv/Lib/site-packages", "voice-lab3/weights", "voice-lab3/vendor",
                 "portrait-runtime5", "avatar-lab4/packages", "lam7", "mp7/venv",
                 "mp7/face_landmarker.task"):
        print("Import", item, flush=True)
        copy(source/item, dest/item)
    for item in ("venv", "mp7/venv"):
        cfg = dest/item/"pyvenv.cfg"
        home = final/"python/cpython-3.12.10-windows-x86_64-none"
        cfg.write_text(f"home = {home}\ninclude-system-site-packages = false\nversion = 3.12.10\n",
                       encoding="utf8")
    (dest/"runtime.json").write_text(json.dumps(runtime, indent=2), encoding="utf8")
    dest.rename(final)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(), Path.home()/"AppData/Local"/"NarratedDemo/desktop/assets")
