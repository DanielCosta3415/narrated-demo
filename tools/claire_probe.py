"""Offline Claire regression vs LAM. Compare response to the same decoded audio.

Does not render a 3D avatar or equate geometry coordinates to ARKit controls.
Run with python -B -m tools.claire_probe in a trusted Studio checkout.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from studio import __main__ as studio
from studio.consent import plain_local
from studio.lam import Driver, REVISION
from tools.a2f_compare import events, GROUPS

CLAIRE = "6bb7a3a3c22491960e71a14742891e0d7205d7c80414aebe326cad82fd6867c3"


def summarize_response(signal, marks):
    import numpy as np
    if signal.ndim != 2 or not np.isfinite(signal).all():
        raise ValueError("Expected finite frame vectors")
    # Last row is the same network evaluated with zero audio.
    deviation = np.linalg.norm(signal[:-1].astype(float)-signal[-1],axis=1)
    scale = np.percentile(deviation,95)
    if scale <= 1e-9:
        raise ValueError("No measurable response")
    relative = deviation / scale
    groups = {}
    for g in GROUPS:
        group = [float(relative[min(int(t*30),len(relative)-1)]) for t,k in marks if k==g]
        if not group:
            raise ValueError("Insufficient event coverage")
        groups[g] = dict(events=len(group),relative_median=float(np.median(group)))
    return groups,relative


def probe(folder, model, lam, ffmpeg):
    import numpy as np
    import onnxruntime as ort
    plain_local(folder,directory=True)
    for name in ("receipt.json","timeline.json","final.mp4","qa.json","project.json","captions.vtt","captions.srt"):
        plain_local(folder/name)
    studio.verify(folder)
    timeline = json.loads((folder/"timeline.json").read_bytes())
    marks = events(timeline)
    if not 0 < timeline["frames"] <= 1800:
        raise ValueError("Use a short, at most 30 second, comparison clip")
    plain_local(ffmpeg)
    raw = subprocess.check_output([str(ffmpeg),"-nostdin","-v","error","-xerror","-protocol_whitelist","file",
            "-f","mov","-i",str(folder/"final.mp4"),"-vn","-ac","1","-ar","16000","-t","30","-f","f32le","-"],timeout=60)
    audio = np.frombuffer(raw,dtype="<f4")
    if abs(len(audio)-timeline["frames"]*16000/60)>1024 or not np.isfinite(audio).all():
        raise ValueError("Unexpected PCM coverage")
    count = (timeline["frames"]+1)//2
    if plain_local(model).st_size != 159044772:
        raise ValueError("Unexpected NVIDIA model")
    data = model.read_bytes()
    if hashlib.sha256(data).hexdigest()!=CLAIRE:
        raise ValueError("Unverified NVIDIA model")
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    claire = ort.InferenceSession(data,opts,providers=["CPUExecutionProvider"])
    driver = Driver(lam)
    pcm = np.pad(audio,(4160,4160+1024))
    start = time.monotonic()
    results = []
    for i in range(0,count,8):
        positions = [round((j+.5)*16000/30) for j in range(i,min(i+8,count))]
        batch = np.stack([pcm[pos:pos+8320] for pos in positions])
        if i==0:
            batch = np.vstack((np.zeros((1,8320),dtype="f4"),batch))
        y = claire.run(["result"],{"input":batch[:,None,:],
                        "emotion":np.zeros((len(batch),1,26),dtype="f4")})[0]
        if len(y)!=len(batch):
            raise ValueError("Unexpected NVIDIA batch")
        results.append(y.reshape(len(batch),-1))
    y = np.concatenate(results)
    elapsed = time.monotonic()-start
    cg,cv = summarize_response(np.roll(y,-1,axis=0),marks)
    start = time.monotonic()
    x = np.pad(audio,(0,1024))
    z = driver.session.run(["blendshapes"],{"audio_waveform":x[None]})[0][0,:count]
    silence = driver.session.run(["blendshapes"],{"audio_waveform":np.zeros((1,16000),dtype="f4")})[0][0,15]
    if z.shape != (count,52):
        raise ValueError("Unexpected LAM coverage")
    lg,lv = summarize_response(np.vstack((z,silence)),marks)
    return dict(pcm16k_sha256=hashlib.sha256(raw).hexdigest(),frames=count,source=studio.p.digest(folder/"final.mp4"),
                claire=dict(sha256=CLAIRE,dims=y.shape[1],seconds=elapsed,groups=cg),
                lam=dict(revision=REVISION,dims=52,seconds=time.monotonic()-start,groups=lg),
                response_correlation=float(np.corrcoef(cv,lv)[0,1]))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("folder","model","lam","ffmpeg","out"):
        parser.add_argument("--"+k,type=lambda x:Path(os.path.abspath(x)),required=True)
    opts = parser.parse_args()
    plain_local(opts.out.parent,directory=True)
    import native_runtime
    native_runtime.prepare()
    result = probe(opts.folder,opts.model,opts.lam,opts.ffmpeg)
    with opts.out.open("x",encoding="utf8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
    print(result["frames"],result["claire"]["dims"],result["response_correlation"])
