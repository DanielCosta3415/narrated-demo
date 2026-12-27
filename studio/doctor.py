"""Preflight for the trusted, local Windows Studio runtimes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

from .consent import plain_local


def graphics(folder):
    plain_local(folder, directory=True)
    expected = json.loads(Path(__file__).with_name("graphics.json").read_text())
    found = set()
    for path in folder.rglob("*"):
        if path.is_symlink() or path.is_junction():
            raise ValueError("Graphics package links are not allowed")
        if path.is_file() and path.suffix.lower() in {".pyd", ".py", ".dll", ".pyc", ".zip", ".pth"}:
            name = path.relative_to(folder).as_posix()
            plain_local(path)
            with path.open("rb") as fp:
                if hashlib.file_digest(fp,"sha256").hexdigest() != expected.get(name):
                    raise ValueError("Graphics package differs from reviewed runtime")
            found.add(name)
    if found != set(expected):
        raise ValueError("Missing graphics modules")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice-lab", type=Path)
    parser.add_argument("--avatar-runtime", type=Path)
    parser.add_argument("--liveportrait",type=Path)
    args = parser.parse_args()
    if not (args.voice_lab or args.avatar_runtime or args.liveportrait):
        parser.error("Select a provider")
    if args.liveportrait:
        import tempfile
        from .portrait_worker import stage
        lab = Path(os.path.abspath(args.liveportrait))
        plain_local(lab, directory=True)
        with tempfile.TemporaryDirectory() as tmp:
            models = stage(lab,Path(tmp))
            print(f"Verified LivePortrait modules, configuration, license and {len(models)} weights")
    if args.voice_lab:
        from .clone import _verify_install, _vclibs
        lab = Path(os.path.abspath(args.voice_lab))
        plain_local(lab, directory=True)
        plain_local(lab/"venv/Lib/site-packages/qwen_tts", directory=True)
        _verify_install(lab)
        _vclibs()
        print("Qwen weights, tokenizer, wrapper and Microsoft VCLibs verified")
    if args.avatar_runtime:
        lab = Path(os.path.abspath(args.avatar_runtime))
        graphics(lab)
        sys.path.insert(0,str(lab))
        try:
            import moderngl
            ctx = moderngl.create_standalone_context(require=330)
            try:
                base = Path(__file__).parent
                ctx.program(vertex_shader=(base/"face.vert").read_text(),
                            fragment_shader=(base/"face.frag").read_text()).release()
                print("OpenGL and shaders verified", ctx.info["GL_RENDERER"])
            finally:
                ctx.release()
        finally:
            sys.path.pop(0)


if __name__ == "__main__":
    main()
