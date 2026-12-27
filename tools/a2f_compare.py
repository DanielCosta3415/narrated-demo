"""M23. Offline preflight and paired, time-aligned comparison of exported controls."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
from statistics import median
import sys

if __package__ in (None, ""):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio.consent import plain_local

CHANNELS = ("jawOpen", "mouthPucker", "mouthFunnel")
GROUPS = ("closed", "open", "round", "narrow")


def preflight():
    checks = {name: bool(shutil.which(name)) for name in
              ("nvcc", "cmake", "msbuild", "cl", "trtexec")}
    return {"windows_build_tools_on_path": checks, "nvidia_inference": "NOT VERIFIED",
            "sdk_detected_on_path": bool(shutil.which("audio2x.dll", mode=4)),
            "missing_on_path": [k for k,v in checks.items() if not v]}


def exported(path, duration):
    plain_local(Path(os.path.abspath(path)))
    if not path.is_file() or path.stat().st_size > 32_000_000:
        raise ValueError("Expected bounded local export")
    rows = []
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["seconds",*CHANNELS]:
            raise ValueError("Expected normalized CSV in seconds")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Incomplete row")
            t, *values = [float(row[k]) for k in reader.fieldnames]
            if not math.isfinite(t) or not 0 <= t <= duration+.05 or any(
                    not 0 <= v <= 1 for v in values):
                raise ValueError("Invalid control or timestamp")
            if rows and not 0 < t-rows[-1][0] <= .051:
                raise ValueError("Invalid sample spacing")
            if len(rows) >= 40000:
                raise ValueError("Excessive samples")
            rows.append((t,values))
    if not rows or rows[0][0] > .05 or rows[-1][0] < duration-.05:
        raise ValueError("Incomplete coverage")
    return rows


def events(timeline):
    if timeline["fps"] != 60 or timeline["sample_rate"] != 48000:
        raise ValueError("Expected 60 fps and 48 kHz")
    result = []
    for cut, speech in zip(timeline["cuts"],timeline["speech"],strict=True):
        base = speech["start_sample"]
        if (cut["id"] != speech["id"] or base != (cut["start_frame"]+6)*800 or
                base+speech["samples"] > cut["end_frame"]*800):
            raise ValueError("Speech clock mismatch")
        last = 0
        for start,end,kind in cut.get("visemes",[]):
            if not last <= start < end <= speech["samples"]:
                raise ValueError("Misaligned event")
            last = end
            if kind in GROUPS:
                result.append(((base+(start+end)/2)/48000,kind))
    return result


def summarize(rows, marks):
    groups = {k:[] for k in GROUPS}
    i = 0
    for t,kind in marks:
        while i+1 < len(rows) and rows[i+1][0] <= t:
            i += 1
        nearest = min(rows[i:i+2],key=lambda r: abs(r[0]-t))
        if abs(nearest[0]-t) > .026:
            raise ValueError("Missing event sample")
        groups[kind].append(nearest[1])
    if any(not g for g in groups.values()):
        raise ValueError("Insufficient phonetic coverage")
    return {kind: {name:median(col) for name,col in zip(CHANNELS,zip(*group))}
            for kind,group in groups.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline",type=Path)
    parser.add_argument("--a2f",type=Path)
    parser.add_argument("--liveportrait",type=Path)
    args = parser.parse_args()
    report = preflight()
    if bool(args.a2f) != bool(args.liveportrait) or args.a2f and not args.timeline:
        parser.error("Provide both exports and their shared timeline")
    if args.timeline:
        plain_local(Path(os.path.abspath(args.timeline)))
        doc = json.loads(args.timeline.read_text(encoding="utf8"))
        duration = doc["frames"]/60
        if not 0 < duration <= 300:
            raise ValueError("Invalid duration")
        marks = events(doc)
        report["timeline_sha256"] = hashlib.sha256(args.timeline.read_bytes()).hexdigest()
        report["events"] = {k:sum(g==k for _,g in marks) for k in GROUPS}
        if args.a2f:
            for name,path in (("a2f",args.a2f),("liveportrait",args.liveportrait)):
                report[name] = summarize(exported(path,duration),marks)
            report["delta_a2f_minus_liveportrait"] = {
                kind:{c:report["a2f"][kind][c]-report["liveportrait"][kind][c]
                      for c in CHANNELS} for kind in GROUPS}
            report["same_audio"] = "NOT VERIFIED from CSV alone"
    print(json.dumps(report,allow_nan=False))


if __name__ == "__main__":
    main()
