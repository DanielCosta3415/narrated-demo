"""Compare two locally pinned PT-BR Dora deliveries with identical takes."""
import argparse
import hashlib
import json
import wave

import numpy as np

from check_gestures import edges
from check_ptbr_sync import composite_lag, lag
import studio
from studio import digest, load, local, require, run


def controls(folder, dialogue=False, replies=False):
    """Replay current Python controls only. Does not re-run ONNX or identify pixels."""
    import cadence
    import neural_face
    import ptbr_motion
    import ptbr_show
    import upper_body

    tracks = ptbr_show.read_track(folder/"host/phones.json")["tracks"]
    with wave.open(str(folder/"speech.wav")) as audio:
        pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
    pcm = np.pad(pcm, (0, len(pcm) % 1600))
    cues = ptbr_motion.choreography(tracks, neural_face.controls(pcm), ptbr_motion.intonation(pcm))
    previous, current = upper_body, cadence
    if dialogue:
        import dialogue as current
        previous = cadence
    if replies:
        import dialogue as previous
        import replies as current
        captions = [s["caption"] for s in load(local(folder/"project.json"))["scenes"]]
        new = current.schedule(tracks, cues, captions)
    else:
        new = current.schedule(tracks, cues)
    old = previous.schedule(tracks, cues)
    lips = [14, 17, 19, 20]
    for i, (a, b) in enumerate(zip(old, new, strict=True)):
        first, second = np.zeros((2, 1, 21, 3), dtype=np.float32)
        previous.express(i/30, a, first)
        current.express(i/30, b, second)
        require(np.array_equal(first[:, lips], second[:, lips]), "Changed lip targets")

    def brow_peaks(rows):
        values = [row[10] for row in rows]
        return [[i, round(float(v), 3)] for i, v in enumerate(values[1:-1], 1)
                if v > .09 and values[i-1] <= v > values[i+1]]

    report = dict(equal_lip_frames=len(new), baseline_brow=brow_peaks(old),
                  candidate_brow=brow_peaks(new), cadence_sha256=digest(cadence.__file__),
                  controls_sha256=hashlib.sha256(np.asarray(new, dtype="<f8").tobytes()).hexdigest())
    if replies:
        report.update(replies_sha256=digest(current.__file__), replies=[])
        for begin, finish, yes, strength in current.marks(tracks, cues, captions):
            indices = [i for i in range(len(new)) if begin < (i+.5)/30 < finish]
            axis = 15 if yes else 16
            report["replies"].append(dict(kind="nod" if yes else "shake",
                first=indices[0], last=indices[-1], weight=round(float(strength), 3),
                positive_peak=max(indices, key=lambda i: new[i][axis]),
                negative_peak=min(indices, key=lambda i: new[i][axis])))
    elif dialogue:
        report.update(dialogue_sha256=digest(current.__file__), turns=[])
        for end, reply, center, blink, weight in current.turns(tracks, cues):
            start = max(0, int(end*30)-6)
            stop = min(len(new), int(reply*30)+10)
            def peak(column):
                return max(range(start, stop), key=lambda i: new[i][column])
            report["turns"].append(dict(question_ms=round(end*1000), reply_ms=round(reply*1000),
                                        weight=round(float(weight), 3),
                                        focus_frame=peak(13) if weight else None,
                                        reply_frame=peak(14) if weight else None,
                                        blink_frame=peak(4) if blink else None))
    return report


def checked(folder, expected, mode):
    path = local(folder/"delivery/manifest.json")
    require(digest(path) == expected, "Unexpected delivery")
    doc = load(path)
    host = doc["host"]
    require(host["motion"] == mode and host["kind"] == "synthetic_dora_ptbr",
            "Wrong motion mode or order")
    receipt = local(folder/"host/presenter.json")
    require(digest(receipt) == doc["presenter_manifest"] and load(receipt) == host,
            "Stale host receipt")
    names = {"badge.png", "captions.srt", "captions.vtt", "final.mp4",
             "phones.json", "qa.json", "timeline.json"}
    require(set(doc["outputs"]) == names and all(
        digest(local(path.parent/name)) == doc["outputs"][name] for name in names),
        "Stale delivery")
    require(digest(local(folder/"speech.wav")) == host["audio_sha256"] and
            digest(local(folder/"host/phones.json")) == host["phones_sha256"] ==
            doc["outputs"]["phones.json"] and
            digest(local(folder/"host/presenter.mp4")) == host["video_sha256"],
            "Stale performance")
    return doc


def panel_lag(native, panel):
    """Compare every output frame, including the second copy of each 30 Hz frame."""
    require(len(native) == (len(panel)+1)//2, "Unexpected panel length")
    expected = np.repeat(native, 2, axis=0)[:len(panel)]
    return composite_lag(expected.astype(np.float32), panel.astype(np.float32))


def observe(folder, tools, count):
    host, final = folder/"host/presenter.mp4", folder/"delivery/final.mp4"
    studio.validate(tools, final, count, True)
    n = (count+1)//2

    def decode(path, *args):
        return run(tools["ffmpeg"], "-nostdin", "-xerror", "-i", path, *args, "-")

    def pixels(path, filters, channels, frames=n):
        raw = decode(path, "-vf", filters, "-fps_mode", "passthrough", "-f", "rawvideo")
        return np.frombuffer(raw, dtype=np.uint8).reshape(frames, channels)

    with wave.open(str(folder/"speech.wav")) as audio:
        require(audio.getnframes() == count*800 and audio.getframerate() == 48000 and
                audio.getnchannels() == 1 and audio.getsampwidth() == 2, "Bad PCM")
        samples = audio.readframes(count*800)
    pcm = decode(final, "-map", "0:a", "-f", "s16le")
    shift, score = lag(*(np.frombuffer(x, dtype="<i2").astype(float) for x in (samples, pcm)))
    aac = decode(final, "-map", "0:a", "-c:a", "copy", "-f", "hash", "-hash", "sha256")
    native = pixels(host, "scale=448:448,crop=96:56:176:228,format=gray", 96*56)
    panel = pixels(final, "crop=96:56:1616:490,format=gray", 96*56, count)
    offset, error = panel_lag(native, panel)
    garment = pixels(host, "crop=512:128:0:360,format=rgb24", 128*512*3)
    positions = edges(garment.reshape(n, 128, 512, 3))
    stats = {key: dict(span_px=int(np.ptp(y)), max_step_px=int(abs(np.diff(y)).max()))
             for key, y in positions.items()}
    return dict(audio_lag_samples=shift, correlation=score, composite_lag_frames_60hz=offset,
                mouth_mae=error, garment=stats, aac=aac.decode("ascii").strip())


def compare(before, after, baseline, candidate, runtime, dialogue=False, replies=False):
    require(not (dialogue and replies), "Choose one comparison")
    modes = ("ptbr_shoulders_v1", "ptbr_cadence_v1", "ptbr_dialogue_v1", "ptbr_replies_v1")
    index = 2 if replies else int(dialogue)
    old = checked(before, baseline, modes[index])
    new = checked(after, candidate, modes[index+1])
    if replies:
        source = local(after/"studio/manifest.json")
        require(old["host"]["dialogue_sha256"] == new["host"]["dialogue_sha256"]
                and digest(source) == new["source_manifest"]
                and digest(local(after/"project.json")) == load(source)["project_sha256"],
                "Changed dialogue driver or captions")
    if dialogue or replies:
        require(old["host"]["cadence_sha256"] == new["host"]["cadence_sha256"],
                "Changed cadence driver")
    require(old["source_manifest"] == new["source_manifest"] and all(
        old["host"][k] == new["host"][k] for k in (
            "audio_sha256", "phones_sha256", "portrait_sha256", "plan_sha256",
            "models", "frames", "audio_samples", "body_sha256", "driver_sha256",
            "renderer_sha256", "visuals", "takes")), "Different inputs")
    count = studio.count(new["host"]["audio_samples"]//800, minimum=60)
    require(new["host"]["frames"] == (count+1)//2, "Frame mismatch")
    tools = studio.tools(runtime)
    reports = [observe(folder, tools, count) for folder in (before, after)]
    require(reports[0]["aac"] == reports[1]["aac"], "Changed AAC")
    report = dict(frames=count, baseline=reports[0], candidate=reports[1],
                  rendered_cadence_sha256=new["host"]["cadence_sha256"],
                  current_control_replay=controls(after, dialogue, replies))
    if replies:
        report["rendered_replies_sha256"] = new["host"]["replies_sha256"]
    if dialogue or replies:
        report["rendered_dialogue_sha256"] = new["host"]["dialogue_sha256"]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=local)
    parser.add_argument("after", type=local)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--runtime", required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--dialogue", action="store_true", help="Compare cadence to dialogue")
    modes.add_argument("--replies", action="store_true", help="Compare dialogue to short replies")
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))
