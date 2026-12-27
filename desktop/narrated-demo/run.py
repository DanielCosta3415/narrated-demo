"""Per-user Narrated Demo launcher. Run with python -I -B."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path.home()/"AppData/Local" / "NarratedDemo/desktop"
ASSETS = BASE / "assets"
RUNTIME = ASSETS / "runtime.json"
PYTHON = ASSETS / "venv/Scripts/python.exe"
LAB = ASSETS / "voice-lab3"
LIVE = ASSETS / "portrait-runtime5"
GL = ASSETS / "avatar-lab4/packages"
LAM = ASSETS / "lam7"
MP = ASSETS / "mp7"


def verify(folder):
    release = (folder / "release.txt").read_text(encoding="ascii").strip()
    if not re.fullmatch("[0-9a-f]{64}", release):
        raise ValueError("Invalid release")
    root = BASE / "versions" / release
    raw = (root / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != release:
        raise ValueError("Invalid manifest")
    expected = json.loads(raw)
    if root.resolve() != root or {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} != set(expected) | {"manifest.json"}:
        raise ValueError("Unexpected installation contents")
    for name, digest in expected.items():
        path = root / name
        if not path.resolve().is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Modified installation: " + name)
    return root


def check_job_path(path):
    resolved = path.resolve()
    for folder in (BASE, Path.home()/".agents/skills", Path.home()/".agents/narrated-demo-history"):
        if resolved.is_relative_to(folder.resolve()):
            raise ValueError("Keep job files outside the installation")


def check_config(path, runtime):
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    check_job_path(path.resolve().parent/config["output_dir"])
    for key in ("ffmpeg", "ffprobe", "model", "voices"):
        if key in config and (path.resolve().parent/config[key]).resolve() != Path(runtime[key]).resolve():
            raise ValueError("Use configure with installed dependencies: " + key)


def cli():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    sub = parser.add_subparsers(required=True, dest="action")
    for name in ["info", "doctor"]:
        sub.add_parser(name)
    for name in ["verify", "self-test"]:
        sub.add_parser(name).add_argument("directory", type=Path)
    face = sub.add_parser("face-qa")
    face.add_argument("directory", type=Path)
    face.add_argument("report", type=Path)
    capture = sub.add_parser("capture")
    capture.add_argument("plan", type=Path)
    capture.add_argument("output", type=Path)
    config = sub.add_parser("configure")
    for name in ("recording", "units", "output", "config"):
        config.add_argument("--" + name, type=Path, required=True)
    config.add_argument("--voice", choices=("Dora", "Alex"), required=True)
    for name in ("sample", "build", "validate", "review"):
        sub.add_parser(name).add_argument("config", type=Path)
    studio = sub.add_parser("studio", allow_abbrev=False)
    studio.add_argument("project", type=Path)
    studio.add_argument("--out", type=Path, required=True)
    studio.add_argument("--encoder", choices=("h264_nvenc", "libx264"), default="h264_nvenc")
    for flag in ("preview", "lam", "keep-speech", "clone"):
        studio.add_argument("--" + flag, action="store_true")
    studio.add_argument("--avatar", choices=("liveportrait", "relief"))
    studio.add_argument("--batch", type=int, choices=(1, 2, 3))
    studio.add_argument("--grant", type=Path)
    studio.add_argument("--reuse", type=Path)
    studio.add_argument("--synthetic-probe", type=Path)
    args = parser.parse_args()
    for key, val in vars(args).items():
        if isinstance(val, Path):
            path = Path(os.path.abspath(val))
            check_job_path(path)
            setattr(args, key, path)
    return args


def options(args):
    if bool(args.grant) != bool(args.clone or args.avatar):
        raise ValueError("Provide a separate grant for protected operations only")
    if (args.lam or args.batch) and args.avatar != "liveportrait":
        raise ValueError("LAM and batch require LivePortrait")
    flags = [args.project, "--runtime", RUNTIME, "--out", args.out, "--encoder", args.encoder]
    for key in ("grant", "reuse", "synthetic_probe"):
        if getattr(args, key):
            flags.extend(["--" + key.replace("_", "-"), getattr(args, key)])
    if args.preview:
        flags.append("--preview")
    if args.keep_speech:
        flags.append("--keep-speech")
    if args.clone:
        flags.extend(["--voice-lab", LAB])
    if args.avatar:
        flags.extend(["--avatar-runtime", LIVE if args.avatar == "liveportrait" else GL])
    if args.avatar == "liveportrait":
        flags.extend(["--torch-packages", LAB/"venv/Lib/site-packages",
                      "--portrait-batch", str(args.batch or 2)])
    if args.lam:
        flags.extend(["--lam-runtime", LAM])
    return flags


def main():
    args = cli()
    root = verify(Path(__file__).resolve().parent)
    plugin = root / "plugins/narrated-demo"
    runtime = json.loads(RUNTIME.read_text(encoding="utf8"))
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PYTHON", "NODE_"))}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", HF_HUB_OFFLINE="1",
               PLAYWRIGHT_BROWSERS_PATH=runtime["browsers"])

    def run(*cmd):
        subprocess.run(cmd, cwd=root, env=env, check=True)

    py = [PYTHON, "-E", "-s", "-B", "-X", "utf8"]
    app = [*py, plugin/"app/runtime.py", args.action, "--runtime", RUNTIME]
    if args.action in ("info", "doctor"):
        print(json.dumps(dict(version="3.0.0-preview", root=str(root), runtime=str(RUNTIME),
                              plugin=str(plugin), guardian=(Path.home()/".codex/guardian-system/tools/guardian.py").is_file())))
        if args.action == "doctor":
            run(*app)
            run(*py, "-m", "studio.doctor", "--voice-lab", LAB, "--liveportrait", LIVE,
                "--avatar-runtime", GL)
            run(*py, "-c", "from studio.lam import verify; from pathlib import Path; import sys; verify(Path(sys.argv[1]))", LAM)
            run(runtime["ffmpeg"], "-v", "error", "-f", "lavfi", "-i", "color=s=320x240",
                "-frames:v", "2", "-c:v", "h264_nvenc", "-f", "null", "-")
            run(MP/"venv/Scripts/python.exe", "-I", "-B", "-c", "import mediapipe; print('MediaPipe', mediapipe.__version__)")
            print("LAM and NVENC OK")
    elif args.action == "studio":
        run(*py, "-m", "studio", *options(args))
    elif args.action == "verify":
        run(*py, "-m", "studio", "--verify", args.directory)
    elif args.action == "face-qa":
        run(MP/"venv/Scripts/python.exe", "-I", "-B", root/"tools/face_qa.py",
            "--video-dir", args.directory, "--out", args.report, "--model", MP/"face_landmarker.task",
            "--ffmpeg", runtime["ffmpeg"])
    elif args.action == "self-test":
        run(*py, plugin/"app/self_test.py", RUNTIME, args.directory)
    elif args.action == "configure":
        run(*py, plugin/"app/configure.py", "--runtime", RUNTIME, "--recording", args.recording,
            "--units", args.units, "--output", args.output, "--config", args.config, "--voice", args.voice)
    elif args.action == "capture":
        run(*app, "--plan", args.plan, "--output", args.output)
    else:
        check_config(args.config, runtime)
        run(*app, "--config", args.config)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
