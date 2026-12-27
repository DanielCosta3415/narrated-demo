"""Pin optional Studio motion assets in an unused local directory. No login."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from studio.consent import plain_local
from studio.lam import FILES, REVISION
from tools.face_qa import MODEL
from tools.claire_probe import CLAIRE

NVIDIA_REV = "a46eafb067adfdd7cc8f5c7941586b309004561c"
ASSETS = {
    "lam": {name:(size,sha,"https://huggingface.co/myned-ai/wav2arkit_cpu/resolve/"+REVISION+"/"+name)
            for name,(size,sha) in FILES.items()},
    "mediapipe": {"face_landmarker.task": (3758596,MODEL,
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task")},
    "claire": {"network.onnx": (159044772,CLAIRE,
        "https://huggingface.co/nvidia/Audio2Face-3D-v2.3.1-Claire/resolve/"+NVIDIA_REV+"/network.onnx")},
}


def provision(name,out,source=None,download=False,licensed=False):
    if name not in ASSETS or bool(source)==download or (name=="claire" and not licensed):
        raise ValueError("Select one source and confirm existing NVIDIA terms for Claire")
    plain_local(out.parent,directory=True)
    if not out.name.isascii() or not out.name.replace("-","").replace("_","").isalnum() or os.path.lexists(out):
        raise ValueError("Choose an unused, simple local directory name")
    if source:
        plain_local(source,directory=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as parent:
        folder=Path(parent)/"verified"
        folder.mkdir()
        for filename,(size,digest,url) in ASSETS[name].items():
            target=folder/filename
            if download:
                subprocess.run(["curl.exe","-q","--proto","=https","--proto-redir","=https","-fsSL",
                                "--max-filesize",str(size),"--max-time","240",url,"-o",str(target)],
                               timeout=260,check=True)
            else:
                if plain_local(source/filename).st_size!=size:
                    raise ValueError("Invalid source length")
                shutil.copyfile(source/filename,target)
            with target.open("rb") as fp:
                if target.stat().st_size!=size or hashlib.file_digest(fp,"sha256").hexdigest()!=digest:
                    raise ValueError("Motion asset integrity failure")
        if os.path.lexists(out):
            raise FileExistsError("Destination changed")
        folder.rename(out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine",choices=ASSETS)
    absolute=lambda s:Path(os.path.abspath(s))
    parser.add_argument("--out",type=absolute,required=True)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source",type=absolute)
    mode.add_argument("--download",action="store_true")
    parser.add_argument("--nvidia-terms-confirmed",action="store_true",
                        help="Only after operator acceptance of NVIDIA Open Model License")
    args=parser.parse_args()
    provision(args.engine,args.out,args.source,args.download,args.nvidia_terms_confirmed)
    print("Verified",args.engine)
