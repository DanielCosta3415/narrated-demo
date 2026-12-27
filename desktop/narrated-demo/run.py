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
CORE_RUNTIME = BASE.parent / "runtime/runtime.json"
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
    for folder in (BASE, CORE_RUNTIME.parent, Path.home()/".agents/skills", Path.home()/".agents/narrated-demo-history"):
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
    book = sub.add_parser("chapters", allow_abbrev=False)
    book.add_argument("folders", type=Path, nargs="+")
    book.add_argument("--out", type=Path, required=True)
    for name in ["verify", "verify-book", "self-test"]:
        sub.add_parser(name).add_argument("directory", type=Path)
    for name in ("prepare-photo", "prepare-voice"):
        setup = sub.add_parser(name, allow_abbrev=False)
        setup.add_argument("source", type=Path)
        setup.add_argument("--out", type=Path, required=True)
        if name == "prepare-photo":
            setup.add_argument("--framing", choices=("balanced", "wide"), default="balanced")
        if name == "prepare-voice":
            setup.add_argument("--transcript", type=Path, required=True)
            setup.add_argument("--start-ms", type=int, default=0)
            setup.add_argument("--end-ms", type=int)
            setup.add_argument("--auto", action="store_true")
    draft = sub.add_parser("draft", allow_abbrev=False)
    draft.add_argument("project", type=Path)
    draft.add_argument("--out", type=Path, required=True)
    draft.add_argument("--voice", type=Path)
    draft.add_argument("--photo", type=Path)
    inspect = sub.add_parser("preflight", allow_abbrev=False)
    inspect.add_argument("project", type=Path)
    inspect.add_argument("--grant", type=Path)
    compare = sub.add_parser("compare-claire", allow_abbrev=False)
    compare.add_argument("directory", type=Path)
    compare.add_argument("--model", type=Path, required=True)
    compare.add_argument("--out", type=Path, required=True)
    face = sub.add_parser("face-qa")
    face.add_argument("directory", type=Path)
    face.add_argument("report", type=Path)
    face.add_argument("--require-all", action="store_true")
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
    studio.add_argument("--encoder", choices=("h264_nvenc", "libx264"), default=None)
    for flag in ("preview", "lam", "keep-speech", "clone"):
        studio.add_argument("--" + flag, action="store_true")
    studio.add_argument("--avatar", choices=("liveportrait", "relief"))
    studio.add_argument("--estimate-visemes", action="store_true")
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
    if args.action == "chapters":
        args.folders = [Path(os.path.abspath(f)) for f in args.folders]
        for folder in args.folders:
            check_job_path(folder)
    return args


def options(args, runtime_path=None):
    if bool(args.grant) != bool(args.clone or args.avatar):
        raise ValueError("Provide a separate grant for protected operations only")
    if (args.lam or args.batch) and args.avatar != "liveportrait":
        raise ValueError("LAM and batch require LivePortrait")
    path = runtime_path or RUNTIME
    encoder = args.encoder or ("libx264" if path == CORE_RUNTIME else "h264_nvenc")
    flags = [args.project, "--runtime", path, "--out", args.out, "--encoder", encoder]
    for key in ("grant", "reuse", "synthetic_probe"):
        if getattr(args, key):
            flags.extend(["--" + key.replace("_", "-"), getattr(args, key)])
    if args.estimate_visemes:
        if not (args.clone and args.lam):
            raise ValueError("Estimated visemes require clone and LAM")
        flags.append("--estimate-visemes")
    if args.preview:
        flags.append("--preview")
    if args.keep_speech:
        flags.append("--keep-speech")
    if args.clone:
        flags.extend(["--voice-lab", LAB])
    if args.avatar:
        flags.extend(["--avatar-runtime", LIVE if args.avatar == "liveportrait" else GL])
    if args.avatar == "liveportrait":
        flags.extend(["--torch-packages", LAB/"venv/Lib/site-packages"])
        if args.batch:
            flags.extend(["--portrait-batch", str(args.batch)])
    if args.lam:
        flags.extend(["--lam-runtime", LAM])
    return flags


def main():
    args = cli()
    root = verify(Path(__file__).resolve().parent)
    plugin = root / "plugins/narrated-demo"
    extended = RUNTIME.is_file()
    path = RUNTIME if extended else CORE_RUNTIME
    if not extended and (args.action in {"prepare-photo", "face-qa", "compare-claire"}
                         or args.action == "studio" and (args.avatar or args.clone or args.lam)):
        raise ValueError("Experimental assets required. See docs/DESKTOP.md")
    runtime = json.loads(path.read_text(encoding="utf-8-sig"))
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PYTHON", "NODE_"))}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", HF_HUB_OFFLINE="1",
               PLAYWRIGHT_BROWSERS_PATH=runtime["browsers"])

    def run(*cmd):
        subprocess.run(cmd, cwd=root, env=env, check=True)

    py = [PYTHON if extended else runtime["python"], "-E", "-s", "-B", "-X", "utf8"]
    app = [*py, plugin/"app/runtime.py", args.action, "--runtime", path]
    if args.action in ("info", "doctor"):
        print(json.dumps(dict(version=json.loads((plugin/"plugin.json").read_bytes())["version"],
                              mode="extended" if extended else "core", root=str(root), runtime=str(path),
                              plugin=str(plugin), guardian=(Path.home()/".codex/guardian-system/tools/guardian.py").is_file())))
        if args.action == "doctor":
            run(*app)
            if not extended:
                print("Core runtime OK. Experimental models are optional.")
                return
            run(*py, "-m", "studio.doctor", "--voice-lab", LAB, "--liveportrait", LIVE,
                "--avatar-runtime", GL)
            run(*py, "-c", "from studio.lam import verify; from pathlib import Path; import sys; verify(Path(sys.argv[1]))", LAM)
            run(runtime["ffmpeg"], "-v", "error", "-f", "lavfi", "-i", "color=s=320x240",
                "-frames:v", "2", "-c:v", "h264_nvenc", "-f", "null", "-")
            run(*py, "-c", "from tools.face_qa import MODEL; from studio.consent import _read; "
                "from pathlib import Path; import hashlib, sys; "
                "sys.exit(0 if hashlib.sha256(_read(Path(sys.argv[1]),4194304)).hexdigest()==MODEL "
                "else 'Invalid Face Landmarker model')", MP/"face_landmarker.task")
            run(MP/"venv/Scripts/python.exe", "-I", "-B", "-c",
                "import mediapipe, PIL; from PIL import Image, ImageOps; "
                "print('MediaPipe', mediapipe.__version__, 'Pillow', PIL.__version__)")
            print("LAM and NVENC OK")
    elif args.action == "prepare-photo":
        run(MP/"venv/Scripts/python.exe", "-I", "-B", root/"tools/prepare_photo.py",
            args.source, "--out", args.out, "--model", MP/"face_landmarker.task", "--framing", args.framing)
    elif args.action == "prepare-voice":
        end = [] if args.end_ms is None else ["--end-ms", str(args.end_ms)]
        run(*py, "-m", "studio.voice_reference", args.source, "--out", args.out,
            "--transcript", args.transcript, "--start-ms", str(args.start_ms), *end, *(["--auto"] if args.auto else []))
    elif args.action in ("preflight", "draft"):
        extra = []
        for key in ("out", "voice", "photo", "grant"):
            if getattr(args, key, None):
                extra.extend(["--" + key, getattr(args, key)])
        run(*py, "-m", "studio.intake", args.action, args.project, *extra)
    elif args.action == "chapters":
        run(*py, "-m", "studio.chapters", "--runtime", path, "--out", args.out, *args.folders)
    elif args.action == "verify-book":
        run(*py, "-m", "studio.chapters", "--verify", args.directory)
    elif args.action == "studio":
        run(*py, "-m", "studio", *options(args, path))
    elif args.action == "verify":
        run(*py, "-m", "studio", "--verify", args.directory)
    elif args.action == "compare-claire":
        run(*py, "-m", "tools.claire_probe", "--folder", args.directory, "--model", args.model,
            "--out", args.out, "--lam", LAM, "--ffmpeg", runtime["ffmpeg"])
    elif args.action == "face-qa":
        run(MP/"venv/Scripts/python.exe", "-I", "-B", root/"tools/face_qa.py",
            "--video-dir", args.directory, "--out", args.report, "--model", MP/"face_landmarker.task",
            "--ffmpeg", runtime["ffmpeg"], *(["--require-all"] if args.require_all else []))
    elif args.action == "self-test":
        run(*py, plugin/"app/self_test.py", path, args.directory)
    elif args.action == "configure":
        run(*py, plugin/"app/configure.py", "--runtime", path, "--recording", args.recording,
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
