"""Import trusted Windows labs offline. --check performs only a structural survey."""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile


HOME = Path("python/cpython-3.12.10-windows-x86_64-none")
FOLDERS = ("python", "venv", "media", "node", "node-deps", "browsers")
LABS = ("voice-lab3/venv/Lib/site-packages", "voice-lab3/weights", "voice-lab3/vendor",
        "portrait-runtime5", "avatar-lab4/packages", "lam7", "mp7/venv", "mp7/face_landmarker.task")
CONFIGS = ("venv/pyvenv.cfg", "mp7/venv/pyvenv.cfg")


def plain(path):
    if not path.is_absolute() or path.drive.startswith("\\\\") or ".." in path.parts:
        raise ValueError(f"Expected local path: {path}")
    if os.name == "nt" and any(":" in s or s.endswith((" ", ".")) for s in path.parts[1:]):
        raise ValueError(f"Ambiguous Windows path: {path}")
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            break
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Redirected path: {part}")


def layout(source, dest):
    plain(source/"rt/runtime.json")
    plain(dest)
    if dest.is_relative_to(source) or source.is_relative_to(dest):
        raise ValueError("Use a destination outside the source")
    runtime = json.loads((source/"rt/runtime.json").read_text(encoding="utf-8-sig"))
    version = Path(runtime["python"]).parents[2]
    if version.parent != source/"rt/versions" or Path(runtime["python"]) != version/"venv/Scripts/python.exe":
        raise ValueError("Unknown runtime location")
    roots = [(version/item, Path(item)) for item in FOLDERS]
    roots.extend((source/item, Path(item)) for item in LABS)
    for key, suffix in (("model", ".onnx"), ("voices", ".bin")):
        file = Path(runtime[key])
        if file.parent != source/"rt/downloads" or file.suffix.lower() != suffix:
            raise ValueError("Unexpected model path")
        roots.append((file, Path(file.name)))
        runtime[key] = str(dest/file.name)
    for key, folder in (("python", "venv"), ("ffmpeg", "media"), ("ffprobe", "media"),
                        ("node", "node"), ("node_deps", "node-deps"), ("browsers", "browsers")):
        file = Path(runtime[key])
        rel = file.relative_to(version)
        if not rel.is_relative_to(folder):
            raise ValueError(f"Unexpected runtime dependency: {key}")
        plain(file)
        if not (file.is_dir() if key in ("browsers", "node_deps") else file.is_file()):
            raise FileNotFoundError(key)
        runtime[key] = str(dest/rel)
    for file in (version/HOME/"python.exe", source/"mp7/venv/Scripts/python.exe"):
        plain(file)
        if not file.is_file():
            raise FileNotFoundError(file)
    return roots, runtime


def walk(source, rel):
    info = source.lstat()
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Redirected dependency: {source}")
    if stat.S_ISREG(info.st_mode):
        yield source, rel, info.st_size
    elif stat.S_ISDIR(info.st_mode):
        yield source, rel, None
        for item in source.iterdir():
            if item.name not in {"__pycache__", ".links", ".temp"} and item.suffix != ".pyc":
                yield from walk(item, rel/item.name)
    else:
        raise ValueError(f"Unexpected dependency: {source}")


def survey(roots, dest, inventory):
    size = count = 0
    for source, rel in roots:
        plain(source)
        expect_file = rel.suffix in (".task", ".onnx", ".bin")
        if not (source.is_file() if expect_file else source.is_dir()):
            raise FileNotFoundError(source)
        before = size
        for _, name, length in walk(source, rel):
            inventory[name] = length
            if length is not None:
                size += length
                count += 1
        if size == before:
            raise ValueError(f"Empty dependency: {rel}")
    free = shutil.disk_usage(next(p for p in dest.parents if p.is_dir())).free
    occupied = dest.exists()
    return dict(files=count, source_bytes=size, free_bytes=free, destination_exists=occupied,
                enough_space=free >= size, ready=not occupied and free >= size,
                scope="structure and logical size only")


def populate(roots, runtime, stage, final, inventory):
    for source, rel in roots:
        plain(source)
        for file, name, length in walk(source, rel):
            if name not in inventory or inventory.pop(name) != length:
                raise ValueError(f"Source changed after preflight: {name}")
            if name.as_posix() in CONFIGS:
                continue
            target = stage/name
            if length is None:
                plain(target)
                target.mkdir(parents=True)
            else:
                if name == rel:
                    plain(target.parent)
                    target.parent.mkdir(parents=True, exist_ok=True)
                # Detect redirects since the survey. The lab must remain quiescent.
                if file.resolve(strict=True) != file or target.parent.resolve(strict=True) != target.parent:
                    raise ValueError("Redirected import")
                with file.open("rb") as src, target.open("xb") as out:
                    shutil.copyfileobj(src, out)
                    if out.tell() != length:
                        raise ValueError(f"Source changed: {name}")
    if inventory:
        raise ValueError("Source changed after preflight")
    for item in CONFIGS:
        plain(stage/item)
        with (stage/item).open("x", encoding="utf8") as cfg:
            cfg.write(f"home = {final/HOME}\ninclude-system-site-packages = false\nversion = 3.12.10\n")
    plain(stage/"runtime.json")
    with (stage/"runtime.json").open("x", encoding="utf8") as fp:
        json.dump(runtime, fp, indent=2)


def prepare(source, dest, check=False):
    roots, runtime = layout(source, dest)
    if dest.exists() and not check:
        raise FileExistsError("Preserve existing assets. Use a fresh destination.")
    inventory = {}
    report = survey(roots, dest, inventory)
    if check:
        return report
    if not report["enough_space"]:
        raise OSError("Insufficient free space for the local labs")
    plain(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix="import-", dir=dest.parent))
    identity = stage.lstat()
    try:
        populate(roots, runtime, stage, dest, inventory)
        plain(dest)
        plain(stage)
        if dest.exists() or not os.path.samestat(stage.lstat(), identity):
            raise ValueError("Import target changed")
        stage.rename(dest)
    except BaseException:
        plain(stage)
        if stage.exists() and os.path.samestat(stage.lstat(), identity):
            shutil.rmtree(stage)
        raise
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check", action="store_true", help="Show source inventory and space without copying")
    args = parser.parse_args()
    try:
        result = prepare(Path(os.path.abspath(args.source)),
                         Path.home()/"AppData/Local/NarratedDemo/desktop/assets", args.check)
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result))
    if args.check and not result["ready"]:
        raise SystemExit(1)
