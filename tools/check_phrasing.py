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


def scene_changes(base, candidate, tracks):
    before, after = trace(*base), trace(*candidate)
    rows, points, pose = [b-a for a, b in zip(before, after, strict=True)]
    require(not rows[:, [0, *range(2, 13), 15, 17]].any()
            and not points[:, [11, 13, 15, 16], 1:].any(), "Changed articulation or lids")
    spread = np.flatnonzero(rows[:, 1])
    for i in spread:
        require(0 < i < len(rows)-1 and -.120001 <= rows[i, 1] < 0
                and any(tr["start_frame"]*50 <= i*100-50
                        and i*100+150 < tr["start_frame"]*50+round(tr["duration_ms"]*3/50)*50
                        for tr in tracks), "Unsafe lip easing")
        window = before[0][i-1:i+2]
        require(all(r[0] > .04 and r[1] > 0 and r[2] < .1 and r[3] == 0 for r in window)
                and window[1, 1] > max(window[0, 1], window[2, 1]), "Not a free lip peak")
    # Only the changed spread cue may affect the lips, even at the peak.
    expected = trace(candidate[0], base[1])[1]
    lips = [14, 17, 19, 20]
    require(np.array_equal(after[1][:, lips], expected[:, lips]), "Unexpected mouth motion")
    seeded = trace(*candidate, seeded=True)[1]-trace(*base, seeded=True)[1]
    require(np.allclose(points, seeded, atol=1e-7, rtol=0), "Source expression lost")
    return dict(spread_frames=spread.tolist(), max_reduction=float(abs(rows[:, 1]).max()),
                max_brow=float(abs(points[:, [3, 7], 1]).max()),
                max_pose_degrees=abs(pose).max(axis=0).tolist(),
                max_shoulders=abs(rows[:, 13:15]).max(axis=0).tolist(),
                max_lean=float(abs(rows[:, 16]).max()))


def lip_peaks(before, after, indices, host, models, portrait):
    """Measure isolated spread peaks on synthetic RGB, before H.264 encoding."""
    profile = c.host_profiles.from_receipt(host)
    photo = c.neural_face.checked(local(portrait), profile.portrait, 3_000_000)
    require(type(host["device"]) is int and 0 <= host["device"] <= 15, "Wrong adapter")
    pairs = [c.continuity.prepare(*pair) for pair in (before, after)]
    change = np.array(pairs[0][0])-np.array(pairs[1][0])
    eligible = [i for i in indices if not change[i-1:i+2, 13:].any()
                and not change[i-1, 1] and not change[i+1, 1]]
    peaks = sorted(eligible, key=lambda i: -change[i, 1])[:4]
    require(peaks, "No isolated lip peaks")
    jobs = []
    for i in peaks:
        # Keep head, shoulders and adjacent frames fixed across the pair.
        for j in (i-1, i, i+1):
            a, b = np.zeros((2, 1, 21, 3), np.float32)
            old = pairs[0][1](j/30, pairs[0][0][j], a)
            new = pairs[1][1](j/30, pairs[1][0][j], b)
            if j == i:
                a[:, [14, 17, 19, 20]] = b[:, [14, 17, 19, 20]]
            require(old == new and np.array_equal(a, b), "Confounded lip peak")
        jobs.extend(((i-1, 0), (i, 0), (i, 1), (i+1, 0)))

    def fixed(t, cue, delta):
        index, version = jobs[round(t*30)]
        return pairs[version][1](index/30, cue, delta)

    frames = c.neural_face.frames(local(models), photo, [pairs[m][0][i] for i, m in jobs],
                                  host["device"], fixed, c.posture.volume)
    crops = [np.asarray(frame)[252:318, 200:312].astype(float) for frame in frames]
    require(len(crops) == len(jobs), "Incomplete RGB comparison")
    result = []
    for k, index in enumerate(peaks):
        left, original, eased, right = crops[4*k:4*k+4]
        result.append(dict(frame=index, reduction=round(float(change[index, 1]), 5),
                           pixel_mae=round(float(abs(original-eased).mean()), 4),
                           before=round(float(abs(2*original-left-right).mean()), 4),
                           after=round(float(abs(2*eased-left-right).mean()), 4)))
    return result


def check(plan, folder, delivery, runtime, lip_peaks_args=None):
    folder, plan = local(folder), local(plan)
    host = c.checked(folder, delivery, "ptbr_cadence_v1")["host"]
    modules = dict(adapter=c.ptbr_show, driver=c.ptbr_motion, renderer=c.neural_face,
                   body=c.upper_body, cadence=c.cadence, posture=c.posture,
                   continuity=c.continuity, recovery=c.pause_motion,
                   emphasis=c.speech_focus, phrasing=phrasing)
    if "narrative" in host or "narrative_sha256" in host:
        import narrative
        require(host.get("narrative") == "scene_lead_v1", "Unknown narrative")
        modules["narrative"] = narrative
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
    extra = {}
    if "narrative" in modules:
        directed = narrative.prepare(tracks, *candidate)
        extra["narrative_changes"] = scene_changes(candidate, directed, tracks)
        if lip_peaks_args:
            extra["lip_peaks"] = lip_peaks(candidate, directed,
                                           extra["narrative_changes"]["spread_frames"],
                                           host, *lip_peaks_args)
    else:
        require(not lip_peaks_args, "Lip replay requires narrative motion")
    return dict(**extra, delivery=delivery, releases_3000hz=releases, stops_3000hz=stops,
                pauses=len(c.pause_motion.pauses(tracks, raw[0])),
                accents=len(c.speech_focus.accents(tracks, resumed[0])),
                control_changes=result,
                encoded=c.observe(folder, tools(runtime), host["audio_samples"]//800))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("plan", "folder", "delivery", "runtime"):
        parser.add_argument(key)
    parser.add_argument("--lip-peaks", nargs=2, metavar=("MODELS", "PORTRAIT"),
                        dest="lip_peaks_args", help="Render up to four matching local RGB pairs")
    print(json.dumps(check(**vars(parser.parse_args())), indent=2))
