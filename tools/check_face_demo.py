"""Measure a motion proxy on the fixed synthetic M8 fixture, not phonetic sync."""
import argparse
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import hybrid
import neural_face
from studio import digest, load, local, require, run, tools


def mouth(folder, audio, receipt, runtime):
    report, video = local(folder/"presenter.json"), local(folder/"presenter.mp4")
    require(digest(report) == receipt, "Unexpected receipt")
    info = load(report)
    hybrid.neural_contract(info, digest(audio), 1056, folder)
    require(digest(video) == info["video_sha256"], "Changed host")
    raw = run(tools(runtime)["ffmpeg"], "-nostdin", "-xerror", "-protocol_whitelist", "file",
              "-f", "mov", "-i", video, "-vf", "crop=64:36:228:276,format=gray",
              "-f", "rawvideo", "-")
    region = np.frombuffer(raw, dtype=np.uint8).reshape(528, 36, 64)
    # Dark interior of the mouth in this fixed framing. Pose and shadows confound it.
    area = (region < 55).sum(axis=(1, 2))
    require(area.std() > 0, "Static mouth proxy")
    return area, info


def measure(host, audio, receipt, runtime, baseline=None):
    folder, audio = local(host), local(audio)
    area, info = mouth(folder, audio, receipt, runtime)
    with wave.open(str(audio)) as file:
        pcm = np.frombuffer(file.readframes(844800), dtype="<i2").astype(float)
    rms = np.sqrt(np.mean(pcm.reshape(528, 1600)**2, axis=1))
    if baseline is not None:
        require(info["phonetic_lipsync"], "Need a CTC render for comparison")
        old, _ = mouth(local(baseline), audio,
                       "6a33ac3b55e5e2a88de460fd23dacb16963c7d36a1d30cb68579ff5df4d7857a",
                       runtime)
        track = local(folder/"phones.json")
        require(digest(track) == info["phones_sha256"], "Phone track changed")
        events = load(track)["events"]
        # Same decoded ROI and same CTC anchors in both videos, excluding script edits.
        for group in ("MBP", "A", "I", "U", "FV"):
            indices = [ms*30//1000 for ms, _, name, origin in events
                       if group == name and origin == "ctc"]
            require(indices, "Missing phone class")
            print(group, len(indices), "mean dark pixels (old/new)",
                  round(old[indices].mean(), 2), round(area[indices].mean(), 2))
            if group == "MBP":
                print("bilabial samples", list(zip(old[indices].tolist(), area[indices].tolist())))
    for lag in range(-6, 7):
        score = np.corrcoef(rms[6:-6], area[6+lag:522+lag])[0, 1]
        print(f"{lag:+d} frames {score:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("host", "audio", "receipt", "runtime"):
        parser.add_argument(arg)
    parser.add_argument("--baseline", help="Checkpoint 7 Neural-Host directory")
    measure(**vars(parser.parse_args()))
