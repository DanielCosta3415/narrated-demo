"""Check trusted Studio receipts and decoded QA evidence for long local renders."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re

from studio import __main__ as studio
from studio.consent import plain_local
from studio.lam import REVISION


def check(ok, message):
    if not ok:
        raise ValueError(message)


def validate_duration(qa, seconds):
    check(qa["decode"] == qa["cadence"] == qa["status"] == "pass", "Incomplete decode")
    check(type(qa["decoded_frames"]) is int and qa["decoded_frames"] == seconds*60,
          "Unexpected decoded frame count")
    video, audio = qa["metadata"]["streams"]
    check((video["codec_type"], video["codec_name"], video["width"], video["height"]) ==
          ("video", "h264", 1920, 1080) and video["nb_frames"] == str(seconds*60)
          and video["avg_frame_rate"] == video["r_frame_rate"] == "60/1", "Unexpected video")
    check((audio["codec_type"], audio["codec_name"], audio["sample_rate"], audio["channels"]) ==
          ("audio", "aac", "48000", 1), "Unexpected audio")
    bounds = qa["decoded_bounds"]
    for stream, tolerance in ((video, 1e-5), (audio, 1024/48000+1e-5)):
        kind = stream["codec_type"]
        check(stream["start_pts"] == 0
              and type(stream["duration_ts"]) is int
              and Fraction(stream["time_base"])*stream["duration_ts"] == seconds
              and abs(bounds[kind+"_start"]) <= tolerance
              and abs(bounds[kind+"_end"]-seconds) <= tolerance, "Stream duration mismatch")
    check(float(qa["metadata"]["format"]["duration"]) == seconds, "Container duration mismatch")
    loud = qa["loudness"]
    check(all(math.isfinite(float(v)) for k,v in loud.items() if k != "normalization_type")
          and -17 <= float(loud["input_i"]) <= -15 and float(loud["input_tp"]) <= -1,
          "Invalid loudness")


def coverage(doc, tl, seconds):
    neural = tl["neural"]
    motion = neural["motion"]
    sizes = neural.get("metrics", {}).get("window_batches")
    valid_batch = motion["batch"] == 2 if sizes is None else (
        motion["version"] == 8 and type(sizes) is list and len(sizes) == motion["windows"] > 0
        and all(type(n) is int and n in (1,2) for n in sizes)
        and sizes == sorted(sizes, reverse=True) and sizes[-1] == motion["batch"])
    check(motion["version"] in (4,5,6,7,8) and valid_batch
          and neural["alignment"] == "kokoro-visemes-v1", "Unexpected motion profile")
    check(1 <= len(doc["scenes"]) <= 24 and tl["captions"] == tl["speech"]
          and (tl["fps"],tl["sample_rate"],tl["channels"]) == (60,48000,1),
          "Invalid scene or caption coverage")
    windows, cursor, poses, samples = [], 0, 0, 0
    for scene,cut,row,media,lam in zip(doc["scenes"],tl["cuts"],tl["speech"],
                                       tl["native"],neural["lam"],strict=True):
        start, end = cut["start_frame"], cut["end_frame"]
        check(type(start) is int and type(end) is int and cursor == start < end <= seconds*60
              and scene["id"] == cut["id"] == row["id"], "Non-contiguous scene clock")
        length = end-start
        n = (length+1)//2
        check(n <= 1800 and "presenter" in scene and lam["revision"] == REVISION
              and n == lam["frames"] == cut["portrait"]["frames"]
              and length == media["frames"] == media["overlay"]["frames"],
              "Inconsistent neural coverage")
        first, size = row["start_sample"], row["samples"]
        check(type(first) is int and type(size) is int and size > 0 and first == start*800+4800
              and first+size <= end*800-4800 and row["start"] == first/48000
              and row["end"] == (first+size)/48000 and scene["text"] == row["text"]
              and re.fullmatch("[0-9a-f]{64}",row["sha256"]), "Invalid global speech clock")
        if not windows or windows[-1]["poses"]+n > 1800:
            windows.append(dict(start_frame=start,poses=0))
        windows[-1]["poses"] += n
        windows[-1]["end_frame"] = end
        cursor = end
        poses += n
        samples += size
    check(cursor == tl["frames"] == seconds*60 and tl["duration"] == seconds,
          "Incomplete presentation")
    check(len(windows) == motion["windows"] and neural["metrics"]["frames"] == poses,
          "Window accounting mismatch")
    return windows, poses, samples


def audit(folder, seconds, voice):
    check(seconds in (180,300) and voice in ("Alex","Dora"), "Unsupported long test")
    plain_local(folder,directory=True)
    for name in ("receipt.json","project.json","timeline.json","final.mp4",
                 "captions.srt","captions.vtt","qa.json"):
        plain_local(folder/name)
    studio.verify(folder)
    receipt,doc,tl,qa = [studio.p.read(folder/(k+".json"))
                         for k in ("receipt","project","timeline","qa")]
    json.dumps([receipt,doc,tl,qa],allow_nan=False)
    check(doc["voice"] == voice and doc["presenter_engine"] == "liveportrait"
          and receipt["encoder"] == "h264_nvenc" and receipt["preview"] is False,
          "Unexpected voice or encoder")
    validate_duration(qa["technical"],seconds)
    windows,poses,samples = coverage(doc,tl,seconds)
    metrics = tl["neural"]["metrics"]
    timings = receipt["seconds"]
    check(metrics["gpu"] == "NVIDIA GeForce RTX 4050 Laptop GPU"
          and 0 < metrics["peak_allocated_mib"] <= metrics["peak_reserved_mib"]
          and metrics["load_seconds"] > 0 and metrics["render_seconds"] > 0
          and set(timings) == {"preparation_voice","avatar","render","qa"}
          and all(type(v) in (float,int) and v > 0 for v in timings.values()),
          "Invalid GPU or timing evidence")
    return dict(scope="receipt and stored decode QA, no independent re-decode",
                seconds=seconds,frames=tl["frames"],voice=voice,speaker=receipt["profile"]["speaker"],
                receipt_sha256=studio.p.digest(folder/"receipt.json"),files=receipt["files"],
                lam_revision=REVISION,motion=tl["neural"]["motion"],windows=windows,
                poses=poses,speech_samples=samples,scenes=len(tl["cuts"]),
                metrics=metrics,stage_seconds=timings,elapsed_seconds=sum(timings.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder","out"):
        parser.add_argument("--"+name,type=lambda p: Path(os.path.abspath(p)),required=True)
    parser.add_argument("--seconds",type=int,choices=(180,300),required=True)
    parser.add_argument("--voice",choices=("Dora","Alex"),required=True)
    args = parser.parse_args()
    plain_local(args.out.parent,directory=True)
    check(not args.out.is_relative_to(args.folder), "Keep evidence outside delivery")
    result = json.dumps(audit(args.folder,args.seconds,args.voice),allow_nan=False,indent=2)
    with args.out.open("x",encoding="utf8") as stream:
        stream.write(result+"\n")
    print("Long-form delivery verified",args.voice,args.seconds)
