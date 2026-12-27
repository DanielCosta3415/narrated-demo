"""Activate a reviewed Studio checkout as a per-user Codex skill on Windows."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
BASE = Path.home()/"AppData/Local"/"NarratedDemo/desktop"
AGENTS = Path.home()/".agents"
ACTIVE = AGENTS/"skills/narrated-demo"
HISTORY = AGENTS/"narrated-demo-history"
SKILL = "desktop/narrated-demo/"


def plain(path):
    if path.is_symlink() or path.is_junction() or path.resolve() != path:
        raise ValueError(f"Unexpected link: {path}")


def files(folder):
    plain(folder)
    result = {}
    for file in folder.rglob("*"):
        plain(file)
        if file.is_file():
            result[file.relative_to(folder).as_posix()] = sha256(file.read_bytes()).hexdigest()
    return result


def managed(folder):
    plain(folder)
    release = (folder/"release.txt").read_text(encoding="ascii")
    if len(release) != 64 or any(c not in "0123456789abcdef" for c in release):
        raise ValueError("Unknown installation")
    root = BASE/"versions"/release
    data = (root/"manifest.json").read_bytes()
    expected = json.loads(data)
    if sha256(data).hexdigest() != release or files(root) != dict(expected, **{"manifest.json": release}):
        raise ValueError("Modified package")
    if files(folder) != dict(files(root/SKILL), **{"release.txt": sha256(release.encode()).hexdigest()}):
        raise ValueError("Refusing to replace an unmanaged or modified skill")
    return release


def check_length(path):
    # Reserve the terminating NUL for Windows tools without long-path support.
    if sys.platform == "win32" and len(str(path).encode("utf-16-le")) >= 520:
        raise ValueError("Windows path too long for installation. Use a shorter local profile.")


def stage():
    versions = BASE/"versions"
    plain(versions)
    temp = versions/uuid4().hex
    entries = []
    with (ROOT/"docs/inventario.csv").open(encoding="utf8", newline="") as fp:
        for row in csv.DictReader(fp):
            name = row["caminho"]
            # Keep the offline docs navigable, including the referenced source and tests.
            if not (name.startswith(("studio/", "plugins/narrated-demo/", "experiments/", "docs/", SKILL))
                    or (name.startswith(("tools/", "tests/")) and name.endswith(".py"))
                    or name in {"README.md", "LICENSE", "CHANGELOG.md", "SECURITY.md", "THIRD_PARTY.md",
                                "desktop/assets.py", "desktop/install.py", "tools/review.html", "Install.cmd",
                                "installer/Install.ps1", "installer/Maintain.ps1",
                                ".github/workflows/test.yml", ".agents/plugins/marketplace.json"}):
                continue
            if not (ROOT/name).resolve().is_relative_to(ROOT) or ".." in Path(name).parts or Path(name).drive:
                raise ValueError("Invalid inventory path")
            check_length(versions/("0"*64)/name)
            entries.append((name, row["sha256_conteudo_lf"]))
    plain(versions)
    temp.mkdir(parents=True)
    for name, expected in entries:
        plain(ROOT/name)
        data = (ROOT/name).read_bytes()
        normalized = data if b"\0" in data[:8000] else data.replace(b"\r\n", b"\n")
        if name != "docs/inventario.csv" and sha256(normalized).hexdigest() != expected:
            raise ValueError("Stale inventory: " + name)
        dest = temp/name
        plain(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)
    for name in (SKILL+"SKILL.md", SKILL+"run.py", SKILL+"agents/openai.yaml",
                 "studio/__main__.py", "studio/intake.py", "studio/voice_reference.py",
                 "plugins/narrated-demo/app/runtime.py", "tools/prepare_photo.py", "tools/face_qa.py",
                 "tools/claire_probe.py", "tools/a2f_compare.py", "docs/REFERENCIAS.md"):
        if not (temp/name).is_file():
            raise ValueError("Incomplete package. Check inventory: " + name)
    raw = json.dumps(files(temp), sort_keys=True).encode()
    (temp/"manifest.json").write_bytes(raw)
    release = sha256(raw).hexdigest()
    package = versions/release
    if package.exists():
        if files(temp) != files(package):
            raise ValueError("Modified existing release")
        # Only discard this invocation's private, identical staging copy.
        shutil.rmtree(temp)
    else:
        temp.rename(package)
    return package


def activate(candidate):
    identity = managed(candidate)
    subprocess.run([sys.executable, "-I", "-B", candidate/"run.py", "doctor"], check=True)
    if managed(candidate) != identity:
        raise ValueError("Candidate changed")
    previous = None
    if ACTIVE.exists():
        managed(ACTIVE)
        previous = archive()
    try:
        candidate.rename(ACTIVE)
    except OSError:
        if previous:
            previous.rename(ACTIVE)
        raise
    print("Active", identity)


def archive():
    managed(ACTIVE)
    target = HISTORY/uuid4().hex
    ACTIVE.rename(target)
    print("Restore ID", target.name)
    return target


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("install", "update", "uninstall", "list"):
        sub.add_parser(name)
    sub.add_parser("restore").add_argument("id")
    args = parser.parse_args()
    for path in (BASE, HISTORY, ACTIVE.parent, ACTIVE):
        plain(path)
    if args.action == "list":
        print("Active", managed(ACTIVE) if ACTIVE.exists() else "none")
        for folder in HISTORY.glob("*"):
            print(folder.name, managed(folder))
        return
    HISTORY.mkdir(parents=True, exist_ok=True)
    ACTIVE.parent.mkdir(parents=True, exist_ok=True)
    if args.action == "uninstall":
        archive()
        return
    if args.action == "restore":
        if len(args.id) != 32 or any(c not in "0123456789abcdef" for c in args.id):
            parser.error("Invalid restore ID")
        activate(HISTORY/args.id)
        return
    if ACTIVE.exists() != (args.action == "update"):
        parser.error("Use install for a new skill or update for an existing installation")
    if ACTIVE.exists():
        managed(ACTIVE)
    if not (BASE/"assets/runtime.json").is_file() and not (BASE.parent/"runtime/runtime.json").is_file():
        parser.error("Run Install.cmd first or prepare the extended assets. See docs/DESKTOP.md")
    package = stage()
    if ACTIVE.exists() and managed(ACTIVE) == package.name:
        subprocess.run([sys.executable, "-I", "-B", ACTIVE/"run.py", "doctor"], check=True)
        print("Already current", package.name)
        return
    candidate = HISTORY/uuid4().hex
    shutil.copytree(package/SKILL, candidate)
    (candidate/"release.txt").write_text(package.name, encoding="ascii")
    activate(candidate)


if __name__ == "__main__":
    main()
