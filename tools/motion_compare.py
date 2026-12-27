"""Compare stored v7 and v8 Kokoro motion evidence. Run as python -m tools.motion_compare."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re

from studio import __main__ as studio
from studio.consent import plain_local
from tools import face_qa


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def counts(row, expected):
    n = row["detected"]
    check(type(n) is int and type(row["expected"]) is int and
          row["expected"] == expected and 0 <= n <= expected and row["coverage"] == n/expected,
          "Invalid pose coverage")
    return n


def bind(report, files, timeline, width, height):
    check(report["model_sha256"] == face_qa.MODEL and
          report["video_sha256"] == files["final.mp4"] and
          report["timeline_sha256"] == files["timeline.json"], "Face QA input mismatch")
    shots = face_qa.runs(timeline,width,height,timeline["frames"])
    targets = (row for group in shots for row in group)
    totals, detected = Counter(), Counter()
    triplets = 0
    for (cut,speech,roi),observed in zip(targets,report["cuts"],strict=True):
        a,b = cut["start_frame"],cut["end_frame"]
        check((observed["start"],observed["end"],observed["roi"]) == (a,b,list(roi)),
              "Face crop or clock mismatch")
        by = Counter(face_qa.label(cut,speech,i) for i in range(a,b,2))
        check(by.keys() == observed["visemes"].keys(), "Wrong viseme classes")
        local = {k:counts(observed["visemes"][k],n) for k,n in by.items()}
        check(sum(local.values()) == counts(observed["overall"],sum(by.values())),
              "Shot count mismatch")
        n = observed["lip_dynamics"]["triplets"]
        maximum = max(0,sum(local.values())-2)
        minimum = max(0,sum(by.values())-2-3*(sum(by.values())-sum(local.values())))
        check(type(n) is int and minimum <= n <= maximum, "Invalid consecutive poses")
        triplets += n
        totals.update(by)
        detected.update(local)
    check(totals and totals.keys() == report["visemes"].keys()
          and sum(detected.values()) == counts(report["overall"],sum(totals.values()))
          and report["complete"] is face_qa.complete(report), "Incomplete QA accounting")
    for k,n in totals.items():
        check(counts(report["visemes"][k],n) == detected[k], "Viseme count mismatch")
    dynamics = report["lip_dynamics"]
    check(type(dynamics["triplets"]) is int and dynamics["triplets"] == triplets,
          "Wrong triplet total")
    result = dict(triplets=triplets)
    if triplets:
        for key in ("mean","p95"):
            x = dynamics[key]
            check(type(x) in (int,float) and math.isfinite(x) and x >= 0, "Invalid lip dynamics")
            result[key] = x
    return result


def load(folder, version):
    plain_local(folder,directory=True)
    for name in ("receipt.json","project.json","timeline.json","qa.json","final.mp4",
                 "captions.srt","captions.vtt"):
        plain_local(folder/name)
    path = folder.with_name(folder.name+"-face.json")
    check(plain_local(path).st_size <= 16*1024**2, "Excessive QA report")
    raw = path.read_bytes()
    report = json.loads(raw)
    studio.verify(folder)
    receipt,project,tl,qa = [studio.p.read(folder/(name+".json"))
                             for name in ("receipt","project","timeline","qa")]
    net = tl["neural"]
    check(project["voice"] in ("Alex","Dora") and project["presenter_engine"] == "liveportrait"
          and net["alignment"] == "kokoro-visemes-v1" and net["motion"]["version"] == version,
          "Unexpected engine or motion version")
    video = next(s for s in qa["technical"]["metadata"]["streams"] if s["codec_type"]=="video")
    size = video["width"],video["height"]
    check(size in ((1920,1080),(960,540)) and qa["technical"]["decoded_frames"] == tl["frames"],
          "Unexpected video format")
    files = receipt["files"]
    dynamics = bind(report,files,tl,*size)
    check(re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}",report["mediapipe"])
          and all(re.fullmatch("[a-f0-9]{64}",s["sha256"]) for s in tl["speech"]),
          "Invalid analysis version or speech digest")
    controls = dict(project=project, size=size, detector=report["mediapipe"],
                    runtime={k:receipt[k] for k in ("profile","model","voices","encoder","preview")},
                    batch=net["motion"]["batch"], lam=[x["revision"] for x in net.get("lam",[])],
                    cuts=tl["cuts"], speech=[{k:v for k,v in s.items() if k!="sha256"} for s in tl["speech"]])
    evidence = dict(receipt_sha256=studio.p.digest(folder/"receipt.json"),
                    face_sha256=hashlib.sha256(raw).hexdigest(),
                    video_sha256=files["final.mp4"], timeline_sha256=files["timeline.json"],
                    complete=report["complete"], lip_dynamics=dynamics)
    return controls,evidence,report,[s["sha256"] for s in tl["speech"]]


def summary(left,right,keys):
    n = left["expected"]
    check(n == right["expected"], "Unequal sampling")
    result = dict(expected=n, detected=[left["detected"],right["detected"]])
    for key in keys:
        pair = [row[key]["mean"] if row["detected"] else None for row in (left,right)]
        check(all(type(x) in (int,float) and math.isfinite(x) and x >= 0
                  for x,row in zip(pair,(left,right)) if row["detected"]),
              "Invalid measured mean")
        result[key] = dict(v7=pair[0],v8=pair[1],
                           delta=pair[1]-pair[0] if result["detected"] == [n,n] else None)
    return result


def compare(v7,v8):
    a,old,left,wav7 = load(v7,7)
    b,new,right,wav8 = load(v8,8)
    for key in a:
        check(a[key] == b[key],"Incompatible comparison: "+key)
    matches = sum(x==y for x,y in zip(wav7,wav8,strict=True))
    metrics = ("lipGap","lipWidth","mouthPucker","mouthFunnel")
    return dict(schema_version=1,voice=a["project"]["voice"],mediapipe=a["detector"],
                scope="Stored descriptive metrics only. Deltas require full detection. No independent decode.",
                all_reported_wav_hashes_match=matches == len(wav7),
                photo_identity="NOT VERIFIED",perceptual_quality="NOT VERIFIED",
                matched_wav_hashes=matches,total_utterances=len(wav7),v7=old,v8=new,
                overall=summary(left["overall"],right["overall"],face_qa.KEYS+("lipGap","lipWidth")),
                visemes={k:summary(row,right["visemes"][k],metrics) for k,row in left["visemes"].items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("v7","v8","out"):
        parser.add_argument("--"+key,type=lambda x:Path(os.path.abspath(x)),required=True)
    args = parser.parse_args()
    plain_local(args.out.parent,directory=True)
    check(args.out.suffix == ".json" and not any(args.out.is_relative_to(p) for p in (args.v7,args.v8)),
          "Write JSON outside both deliveries")
    data = json.dumps(compare(args.v7,args.v8),allow_nan=False,indent=2)
    with args.out.open("x",encoding="utf8") as stream:
        stream.write(data+"\n")
