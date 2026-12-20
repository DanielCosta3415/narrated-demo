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


def measure(host, audio, receipt, runtime):
    folder, audio = local(host), local(audio)
    report, video = local(folder/"presenter.json"), local(folder/"presenter.mp4")
    require(digest(report) == receipt, "Unexpected receipt")
    info = load(report)
    hybrid.neural_contract(info, digest(audio), 1056)
    require(digest(video) == info["video_sha256"], "Changed host")
    with wave.open(str(audio)) as file:
        pcm = np.frombuffer(file.readframes(844800), dtype="<i2").astype(float)
    rms = np.sqrt(np.mean(pcm.reshape(528, 1600)**2, axis=1))
    raw = run(tools(runtime)["ffmpeg"], "-nostdin", "-xerror", "-protocol_whitelist", "file",
              "-f", "mov", "-i", video, "-vf", "crop=64:36:228:276,format=gray",
              "-f", "rawvideo", "-")
    region = np.frombuffer(raw, dtype=np.uint8).reshape(528, 36, 64)
    # Dark interior of the mouth in this fixed framing. Pose and shadows confound it.
    area = (region < 55).sum(axis=(1, 2))
    require(area.std() > 0, "Static mouth proxy")
    for lag in range(-6, 7):
        score = np.corrcoef(rms[6:-6], area[6+lag:522+lag])[0, 1]
        print(f"{lag:+d} frames {score:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("host", "audio", "receipt", "runtime"):
        parser.add_argument(arg)
    measure(**vars(parser.parse_args()))
