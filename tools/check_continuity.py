"""Paired synthetic cadence/posture QA and optional fixed-cue RGB repeatability test."""
import argparse
import json
import wave

import numpy as np

from check_cadence import checked, observe, patches
import cadence
import continuity
import host_profiles
import neural_face
import pause_motion
import posture
import ptbr_motion
import ptbr_show
import speech_focus
import studio
import upper_body
from studio import digest, local, require


def replay(folder):
    tracks = ptbr_show.read_track(folder/"host/phones.json")["tracks"]
    with wave.open(str(folder/"speech.wav")) as audio:
        pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
    pcm = np.pad(pcm, (0, len(pcm) % 1600))
    cues = ptbr_motion.choreography(tracks, neural_face.controls(pcm), ptbr_motion.intonation(pcm))
    rows = posture.schedule(tracks, cadence.schedule(tracks, cues))
    driver = posture.wrap(cadence.express)
    return (rows, driver), continuity.prepare(rows, driver)


def measure(pair):
    stats, targets = [], []
    for rows, driver in pair:
        delta = np.zeros((len(rows), 1, 21, 3), dtype=np.float32)
        pose = [driver(i/30, row, delta[i]) for i, row in enumerate(rows)]
        # A zero reference alone cannot detect replacing the source expression.
        seeded = np.empty_like(delta)
        seeded[:] = np.linspace(-.02, .02, 63, dtype=np.float32).reshape(1, 21, 3)
        for i, row in enumerate(rows):
            driver(i/30, row, seeded[i])
        targets.append(np.column_stack([
            channel for source in (delta, seeded) for channel in (
                source[:, 0, [14, 17, 19, 20]].reshape(len(rows), -1),
                source[:, 0, [11, 13, 15, 16], 1])]))
        def rms(values):
            return float(np.sqrt(np.mean(np.diff(values, n=2, axis=0)**2)))
        stats.append(dict(pose=rms(pose), brow=rms(delta[:, 0, [1, 2, 3, 7], 1]),
                          shoulders=rms(np.asarray(rows)[:, -5:-3]),
                          lean=rms(np.asarray(rows)[:, -2])))
    require(np.array_equal(*targets), "Changed lip or eyelid targets")
    return stats


def repeat(models, portrait, device, rows, driver, *, profile):
    photo = neural_face.checked(portrait, profile.portrait, 3_000_000)
    index = int(np.argmax(np.abs(np.asarray(rows)[:, -2])))
    def fixed(t, cue, delta):
        return driver(index/30, cue, delta)
    def session():
        return np.stack([np.asarray(im) for im in neural_face.frames(
            models, photo, [rows[index]]*4, device, fixed, posture.volume)])
    first, second = session(), session()
    def mae(a, b):
        return np.mean(abs(a.astype(np.int16)-b), axis=(1, 2, 3)).tolist()
    return dict(frame=index, within=mae(first[1:], first[:1]),
                fresh=mae(second[1:], second[:1]), across=mae(first, second))


def pixels(tool, folder, frames):
    """Temporal variation in fixed portrait crops, including motion and codec noise."""
    raw = studio.run(tool, "-nostdin", "-xerror", "-i", folder/"host/presenter.mp4",
                     "-vf", "scale=128:128:flags=area,format=gray", "-fps_mode",
                     "passthrough", "-f", "rawvideo", "-")
    images = np.frombuffer(raw, dtype=np.uint8).reshape(frames, 128, 128)
    second = abs(np.diff(images.astype(np.int16), n=2, axis=0))
    return dict(brow=float(second[:, 38:47, 44:88].mean()),
                torso=float(second[:, 96:, :].mean()),
                mouth=float(second[:, 66:80, 52:80].mean()))


def validate_filter(old, new, recovery, emphasis=False):
    require(all("phrasing" not in h and "phrasing_sha256" not in h for h in (old, new)),
            "Sentence releases change the jaw and require separate analysis")
    require(new["continuity"] == "centered_v1" and new["posture"] == "phrase_lean_v1"
            and new["continuity_sha256"] == digest(continuity.__file__), "Unexpected filter")
    require(not (recovery and emphasis), "Choose one comparison")
    require("emphasis" not in old and "emphasis_sha256" not in old, "Wrong baseline")
    if emphasis:
        require(new.get("recovery") == "quiet_return_v1" and
                new.get("recovery_sha256") == digest(pause_motion.__file__) and
                new.get("emphasis") == "speech_focus_v1" and
                new.get("emphasis_sha256") == digest(speech_focus.__file__),
                "Unexpected emphasis driver")
        return {"emphasis", "emphasis_sha256"}
    require("emphasis" not in new and "emphasis_sha256" not in new, "Unexpected emphasis")
    require("recovery" not in old and "recovery_sha256" not in old, "Wrong baseline")
    if recovery:
        require(new.get("recovery") == "quiet_return_v1" and
                new.get("recovery_sha256") == digest(pause_motion.__file__),
                "Unexpected recovery driver")
        return {"recovery", "recovery_sha256"}
    require("continuity" not in old and "continuity_sha256" not in old and
            "recovery" not in new and "recovery_sha256" not in new, "Unexpected direction")
    return {"continuity", "continuity_sha256"}


def compare(before, after, baseline, candidate, runtime, models=None, portrait=None,
            recovery=False, emphasis=False):
    require(bool(models) == bool(portrait), "Supply both models and portrait")
    a, b = [checked(folder, sha, "ptbr_cadence_v1") for folder, sha in
            ((before, baseline), (after, candidate))]
    old, new = a["host"], b["host"]
    skip = validate_filter(old, new, recovery, emphasis) | {"elapsed_seconds", "video_sha256"}
    def shared(host):
        return {k: v for k, v in host.items() if k not in skip}
    require(shared(old) == shared(new) and a["source_manifest"] == b["source_manifest"],
            "Different inputs")
    for name, module in dict(body=upper_body, cadence=cadence, renderer=neural_face,
                             posture=posture, driver=ptbr_motion, adapter=ptbr_show).items():
        require(new[name+"_sha256"] == digest(module.__file__), "Stale replay "+name)
    count = studio.count(new["audio_samples"]//800, minimum=60)
    require(new["frames"] == (count+1)//2, "Frame mismatch")
    tools = studio.tools(runtime)
    reports = [observe(folder, tools, count) for folder in (before, after)]
    for folder, report in zip((before, after), reports):
        report["gray_second_difference_mae"] = pixels(tools["ffmpeg"], folder, new["frames"])
    require(reports[0]["aac"] == reports[1]["aac"], "Changed AAC")
    pair = replay(after)
    require(len(pair[0][0]) == new["frames"], "Unexpected replay length")
    if recovery or emphasis:
        tracks = ptbr_show.read_track(after/"host/phones.json")["tracks"]
        resumed = pause_motion.prepare(tracks, *pair[0])
        if emphasis:
            marks = speech_focus.accents(tracks, resumed[0])
            require(marks, "No speech accents to compare")
            pair = continuity.prepare(*resumed), continuity.prepare(*speech_focus.prepare(tracks, *resumed))
        else:
            marks = pause_motion.pauses(tracks, pair[0][0])
            require(marks, "No quiet returns to compare")
            pair = pair[1], continuity.prepare(*resumed)
    result = dict(frames=count, baseline=reports[0], candidate=reports[1],
                  second_difference_rms=measure(pair))
    if recovery or emphasis:
        offsets = (-5, -3, 1, 5) if emphasis else (-9, -4, -2, 1)
        indices = [dict(frame=end+offset, onset=end, side=side, depth=depth)
                   for end, depth, side in marks for offset in offsets]
        patches(tools["ffmpeg"], before, after, new["frames"], indices)
        result["paired_patches"] = indices
    if models:
        require(new["models"] == neural_face.MODELS, "Unexpected reference")
        result["rgb_mae"] = repeat(models, portrait, new["device"], *pair[1],
                                   profile=host_profiles.from_receipt(new))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=local)
    parser.add_argument("after", type=local)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--models", type=local)
    parser.add_argument("--portrait", type=local)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--recovery", action="store_true", help="Compare smooth to quiet returns")
    modes.add_argument("--emphasis", action="store_true", help="Compare quiet returns to speech accents")
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))
