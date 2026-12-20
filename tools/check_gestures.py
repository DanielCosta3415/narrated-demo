"""Paired garment-edge observations on the two annotated synthetic Dora renders."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import studio
from studio import digest, local, require, run

BASELINE = "56f9e818d95e2f10436b6ab29adfdf6fcc7965eea3f67a8ef961cf420c6b9dd2"
CANDIDATE = "5ca3a33a43c6b2975351487e305e319a28d52659ad27d3ed618af34b2703a732"


def edges(rgb):
    """Locate jacket/neckline contrast, not anatomical landmarks."""
    require(rgb.ndim == 4 and rgb.shape[1:] == (128, 512, 3) and 0 < len(rgb) <= 1800,
            "Unexpected crop")
    red = rgb[:, :, :, 0].astype(float)
    def edge(x, sign, start, stop):
        line = red[:, :, x:x+12].mean(axis=2)
        diff = sign*(line[:, 4:]-line[:, :-4])
        region = diff[:, start-362:stop-362]
        require(region.max(axis=1).min() > 3, "Weak edge")
        return start+region.argmax(axis=1)
    # Teal blazer: lighter than the background at left, darker on the right.
    return {"left":edge(38, 1, 382, 428), "right":edge(445, -1, 382, 428),
            "collar":edge(245, 1, 416, 457)}


def measure(tool, folder, expected):
    video = local(folder/"host/presenter.mp4")
    refs = studio.load(local(Path(__file__).with_name("ptbr_sync.json")))
    require(digest(video) == expected and expected in refs, "Unknown or reversed host")
    raw = run(tool, "-nostdin", "-xerror", "-i", video, "-vf",
              "crop=512:128:0:360,format=rgb24", "-f", "rawvideo", "-")
    return edges(np.frombuffer(raw, dtype=np.uint8).reshape(244, 128, 512, 3))


def compare(tool, before, after):
    for asset in ("speech.wav", "host/phones.json"):
        require(digest(local(before/asset)) == digest(local(after/asset)), "Changed performance")
    old, new = measure(tool, before, BASELINE), measure(tool, after, CANDIDATE)
    report = dict(baseline=BASELINE, candidate=CANDIDATE)
    for name, y in new.items():
        lift = old[name]-y
        report[name] = dict(question_median_px=float(np.median(lift[144:153])),
                            peak_lift_px=int(lift.max()), peak_frame=int(lift.argmax()),
                            maximum_step_px=int(np.abs(np.diff(y)).max()))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--runtime", required=True)
    args = parser.parse_args()
    print(json.dumps(compare(studio.tools(args.runtime)["ffmpeg"], local(args.before),
                             local(args.after)), indent=2))
