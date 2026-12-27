"""Provision an isolated LivePortrait asset folder from a reviewed local mirror or official URLs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import shutil


MANIFEST = Path(__file__).resolve().parents[1]/"studio/liveportrait.json"


def url_for(manifest, name):
    if name.startswith("upstream/"):
        return ("https://raw.githubusercontent.com/KlingAIResearch/LivePortrait/"
                + manifest["code"] + "/" + name.removeprefix("upstream/"))
    model = Path(name).name
    subdir = "retargeting_models" if model == "stitching_retargeting_module.pth" else "base_models"
    return ("https://huggingface.co/KwaiVGI/LivePortrait/resolve/" + manifest["weights"]
            + "/liveportrait/" + subdir + "/" + model)


def prepare(dest, source=None, download=False):
    if bool(source) == download or dest.exists() or dest.is_symlink() or not dest.parent.is_dir():
        raise ValueError("Select one source and an unused local destination")
    manifest = json.loads(MANIFEST.read_text())
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        staged = Path(tmp)/"runtime"
        for name, expected in manifest["files"].items():
            path = staged/name
            if not path.resolve().is_relative_to(staged.resolve()):
                raise ValueError("Invalid manifest")
            path.parent.mkdir(parents=True, exist_ok=True)
            if download:
                subprocess.run(["curl.exe","-q","--proto","=https","--proto-redir","=https",
                                "--max-time","240","--max-filesize","240000000","-fsSL",
                                url_for(manifest,name),"-o",str(path)],check=True,timeout=250)
            else:
                shutil.copyfile(source/name,path)
            with path.open("rb") as stream:
                if hashlib.file_digest(stream,"sha256").hexdigest() != expected:
                    raise ValueError(f"SHA-256 mismatch for {name}")
        if dest.exists():
            raise FileExistsError("Destination appeared while provisioning")
        staged.rename(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    origins = parser.add_mutually_exclusive_group(required=True)
    origins.add_argument("--source",type=Path)
    origins.add_argument("--download",action="store_true")
    options = parser.parse_args()
    prepare(options.out,options.source,options.download)
    print("Verified local LivePortrait assets")
