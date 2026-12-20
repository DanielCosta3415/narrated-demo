"""Replay sentence controls against emphasis, then measure the encoded delivery."""
import argparse
import json

import numpy as np

import check_continuity as c
import phrasing
from studio import digest, load, local, require, tools


def trace(rows, driver, seeded=False):
    rows, driver = c.continuity.prepare(rows, driver)
    delta = np.zeros((len(rows), 1, 21, 3), np.float32)
    if seeded:
        delta[:] = np.linspace(-.02, .02, 63, dtype=np.float32).reshape(1, 21, 3)
    pose = [driver(i/30, row, delta[i]) for i, row in enumerate(rows)]
    return np.asarray(rows), delta[:, 0], np.asarray(pose)


def compare(base, candidate, releases):
    before, after = trace(*base), trace(*candidate)
    rows, points, pose = [b-a for a, b in zip(before, after, strict=True)]
    require(not rows[:, 1:13].any() and not rows[:, [15, 17]].any()
            and not points[:, [11, 13, 15, 16], 1:].any(), "Changed protected controls")
    jaw = np.flatnonzero(rows[:, 0])
    for i in jaw:
        opening, spread, contact, seal = before[0][i, :4]
        require(any(0 < 100*i+50-t < 300 for t in releases)
                and opening > .04 and spread < -.15 and contact < .1 and seal == 0
                and 0 < rows[i, 0] <= .120001, "Unsafe release")
    outside = np.ones(len(rows), dtype=bool)
    outside[jaw] = False
    require(not points[outside][:, [14, 17, 19, 20]].any(), "Unexpected mouth motion")
    # A zero origin alone can hide a driver that erases the portrait.
    seeded = trace(*candidate, seeded=True)[1]-trace(*base, seeded=True)[1]
    require(np.allclose(points, seeded, atol=1e-7, rtol=0), "Source expression lost")
    return dict(jaw_frames=jaw.tolist(), max_jaw=float(abs(rows[:, 0]).max()),
                max_brow=float(abs(points[:, [2, 3, 7], 1]).max()),
                max_pose_degrees=abs(pose).max(axis=0).tolist(),
                max_shoulders=abs(rows[:, 13:15]).max(axis=0).tolist(),
                max_lean=float(abs(rows[:, 16]).max()))


def check(plan, folder, delivery, runtime):
    folder, plan = local(folder), local(plan)
    host = c.checked(folder, delivery, "ptbr_cadence_v1")["host"]
    modules = dict(adapter=c.ptbr_show, driver=c.ptbr_motion, renderer=c.neural_face,
                   body=c.upper_body, cadence=c.cadence, posture=c.posture,
                   continuity=c.continuity, recovery=c.pause_motion,
                   emphasis=c.speech_focus, phrasing=phrasing)
    require(host["phrasing"] == "sentence_release_v1" and all(
        host[key+"_sha256"] == digest(module.__file__) for key, module in modules.items()),
        "Stale replay")
    record = c.ptbr_show.read_track(folder/"host/phones.json")
    require(record["audio_sha256"] == host["audio_sha256"]
            and record["plan_sha256"] == host["plan_sha256"] == digest(plan), "Wrong inputs")
    doc = load(plan)
    require(digest(plan) == host["plan_sha256"], "Changed plan")
    captions = [scene["caption"] for scene in doc["scenes"]]
    tracks = record["tracks"]
    raw = c.replay(folder)[0]
    require(len(raw[0]) == host["frames"], "Wrong frame count")
    resumed = c.pause_motion.prepare(tracks, *raw)
    base = c.speech_focus.prepare(tracks, *resumed)
    candidate = phrasing.prepare(tracks, captions, *base)
    releases, stops = phrasing.marks(tracks, captions, host["frames"])
    result = compare(base, candidate, releases)
    return dict(delivery=delivery, releases_3000hz=releases, stops_3000hz=stops,
                pauses=len(c.pause_motion.pauses(tracks, raw[0])),
                accents=len(c.speech_focus.accents(tracks, resumed[0])),
                control_changes=result,
                encoded=c.observe(folder, tools(runtime), host["audio_samples"]//800))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("plan", "folder", "delivery", "runtime"):
        parser.add_argument(key)
    print(json.dumps(check(**vars(parser.parse_args())), indent=2))
