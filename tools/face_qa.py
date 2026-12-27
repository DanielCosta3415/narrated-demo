"""Offline MediaPipe QA of local Studio videos. No landmark tracks are saved."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
from threading import Timer

if __package__ in (None, ""):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio.consent import plain_local


MODEL = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
KEYS = ("mouthPucker", "mouthFunnel", "mouthClose", "jawOpen",
        "eyeBlinkLeft", "eyeBlinkRight", "browInnerUp", "browOuterUpLeft",
        "browOuterUpRight", "mouthSmileLeft", "mouthSmileRight")


def box(corner, w, h):
    if corner == "panel":
        side = h*3//10*2
        return round(w*1151/3840)*2, (h-side)//2, side
    if corner not in ("top-left","top-right","bottom-left","bottom-right"):
        raise ValueError("Invalid portrait position")
    side = h*3//20*2
    x, y = round(w*.015)*2, round(h*.015)*2
    return (x if corner.endswith("left") else w-side-x,
            y if corner.startswith("top") else h-side-y, side)


def label(cut, speech, frame):
    t = min(frame*800+800, cut["end_frame"]*800-1) - speech["start_sample"]
    for a,b,key in cut.get("visemes",[]):
        if a <= t < b:
            return key
    return "unassigned"


def aggregate(rows):
    valid = [row for row in rows if row is not None]
    result = dict(expected=len(rows),detected=len(valid),
                  coverage=len(valid)/len(rows) if rows else 0)
    if valid:
        for key in valid[0]:
            data = [row[key] for row in valid]
            result[key] = dict(mean=statistics.fmean(data),median=statistics.median(data),
                               std=statistics.pstdev(data), maximum=max(data))
    return result


def measure(result):
    if not result.face_landmarks or not result.face_blendshapes:
        return None
    scores = {s.category_name:s.score for s in result.face_blendshapes[0]}
    row = {key:float(scores[key]) for key in KEYS}
    pts = result.face_landmarks[0]
    def distance(i,j):
        return math.hypot(pts[i].x-pts[j].x,pts[i].y-pts[j].y)
    span = distance(33,263)
    if span < 1e-6:
        return None
    row.update(lipGap=distance(13,14)/span,lipWidth=distance(61,291)/span)
    if not all(math.isfinite(x) for x in row.values()):
        raise ValueError("Non-finite measurement")
    return row


def runs(timeline, w, h, frames):
    """Reuse one decoder for adjacent shots with the same crop and frame parity."""
    group = []
    for cut,media,speech in zip(timeline["cuts"],timeline["native"],timeline["speech"],strict=True):
        if "portrait" not in cut:
            continue
        a,b = cut["start_frame"],cut["end_frame"]
        if not (type(a) is int and type(b) is int and 0 <= a < b <= frames):
            raise ValueError("Invalid cut")
        roi = box(media["overlay"]["corner"],w,h)
        if group and (roi != group[-1][2] or a != group[-1][0]["end_frame"] or
                      (a-group[0][0]["start_frame"])%2):
            yield group
            group = []
        group.append((cut,speech,roi))
    if group:
        yield group


def differences(rows):
    """Absolute second differences over consecutive detected poses (30 Hz)."""
    values = []
    for a,b,c in zip(rows,rows[1:],rows[2:]):
        if a is None or b is None or c is None:
            continue
        values.append(abs(a["lipGap"]-2*b["lipGap"]+c["lipGap"]))
    return values


def dynamics(values):
    if not values:
        return {"triplets":0}
    return dict(triplets=len(values), mean=statistics.fmean(values),
                p95=sorted(values)[math.ceil(len(values)*.95)-1])


def complete(report):
    return bool(report["cuts"]) and all(
        c["overall"]["detected"] == c["overall"]["expected"] > 2
        and c["lip_dynamics"]["triplets"] == c["overall"]["expected"]-2
        for c in report["cuts"])


def analyze(opts):
    base = Path(os.path.abspath(opts.video_dir))
    plain_local(base,directory=True)
    plain_local(Path(os.path.abspath(opts.ffmpeg)))
    plain_local(Path(os.path.abspath(opts.model)))
    plain_local(Path(os.path.abspath(opts.out)).parent,directory=True)
    for name in ("final.mp4","qa.json","timeline.json","receipt.json"):
        plain_local(base/name)
    video = base/"final.mp4"
    hashes = json.loads((base/"receipt.json").read_bytes())["files"]
    for name in ("final.mp4","qa.json","timeline.json"):
        with (base/name).open("rb") as src:
            if hashlib.file_digest(src,"sha256").hexdigest() != hashes[name]:
                raise ValueError("Changed Studio input")
    timeline = json.loads((base/"timeline.json").read_bytes())
    qa = json.loads((base/"qa.json").read_bytes())["technical"]
    stream = next(x for x in qa["metadata"]["streams"] if x["codec_type"]=="video")
    w,h = stream["width"],stream["height"]
    if (not 0 < qa["decoded_frames"] <= 18000 or len(timeline["cuts"])>24 or
            (w,h) not in ((1920,1080),(960,540)) or timeline["fps"] != 60 or
            timeline["sample_rate"] != 48000 or qa["status"] != "pass"):
        raise ValueError("Unsupported Studio format")
    model = opts.model.read_bytes()
    if hashlib.sha256(model).hexdigest() != MODEL:
        raise ValueError("Wrong Face Landmarker model")
    import mediapipe as mp
    import numpy as np
    vision = mp.tasks.vision
    settings = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=model),
        num_faces=1, output_face_blendshapes=True)
    totals, groups, cuts, deltas, seams = [], defaultdict(list), [], [], []
    with vision.FaceLandmarker.create_from_options(settings) as detector:
        for group in runs(timeline,w,h,qa["decoded_frames"]):
            a,b = group[0][0]["start_frame"],group[-1][0]["end_frame"]
            x,y,side = group[0][2]
            vf = (f"trim=start_frame={a}:end_frame={b},select='not(mod(n,2))',"
                  f"crop={side}:{side}:{x}:{y},scale=320:320,format=rgb24")
            cmd = [str(opts.ffmpeg.resolve()),"-nostdin","-v","error","-xerror",
                   "-protocol_whitelist","file","-f","mov","-i",str(video),"-an",
                   "-vf",vf,"-fps_mode","passthrough","-f","rawvideo","-"]
            with subprocess.Popen(cmd,stdout=subprocess.PIPE) as child:
                deadline = Timer(180+(b-a)/20,child.kill)
                deadline.daemon = True
                deadline.start()
                try:
                    for cut,speech,roi in group:
                        rows,by = [],defaultdict(list)
                        for frame in range(cut["start_frame"],cut["end_frame"],2):
                            buf = child.stdout.read(320*320*3)
                            pixels = np.frombuffer(buf,dtype=np.uint8).reshape(320,320,3)
                            image = mp.Image(image_format=mp.ImageFormat.SRGB,data=pixels)
                            obs = measure(detector.detect(image))
                            key = label(cut,speech,frame)
                            rows.append(obs)
                            by[key].append(obs)
                            groups[key].append(obs)
                        local = differences(rows)
                        deltas.extend(local)
                        if cuts and cuts[-1]["end"] == cut["start_frame"]:
                            edge = dict(frame=cut["start_frame"],detected=False)
                            if totals[-1] is not None and rows[0] is not None:
                                edge.update(detected=True,changes={key:abs(totals[-1][key]-rows[0][key])
                                            for key in ("lipGap","lipWidth","eyeBlinkLeft","eyeBlinkRight")})
                            seams.append(edge)
                        cuts.append(dict(start=cut["start_frame"],end=cut["end_frame"],roi=list(roi),
                                         overall=aggregate(rows),lip_dynamics=dynamics(local),
                                         visemes={k:aggregate(v) for k,v in by.items()}))
                        totals.extend(rows)
                    if child.stdout.read(1) or child.wait(timeout=30):
                        raise ValueError("Unexpected FFmpeg output")
                finally:
                    deadline.cancel()
                    if child.poll() is None:
                        child.kill()
    return dict(model_sha256=MODEL,mediapipe=mp.__version__,video_sha256=hashes["final.mp4"],seams=seams,
                timeline_sha256=hashes["timeline.json"],overall=aggregate(totals),cuts=cuts,lip_dynamics=dynamics(deltas),
                visemes={k:aggregate(v) for k,v in groups.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-all",action="store_true",help="Fail on any missing pose or triplet")
    for name in ("video-dir","out","model","ffmpeg"):
        parser.add_argument("--"+name,required=True,type=Path)
    opts = parser.parse_args()
    report = analyze(opts)
    report["complete"] = complete(report)
    if opts.require_all and not report["complete"]:
        raise SystemExit("Incomplete detections or consecutive triplets")
    if not report["cuts"] or any(not c["overall"]["detected"] for c in report["cuts"]):
        raise SystemExit("No face in one or more cuts")
    with opts.out.open("x",encoding="utf8") as out:
        json.dump(report,out,allow_nan=False,indent=2)
    print(report["overall"]["detected"],"/",report["overall"]["expected"])
