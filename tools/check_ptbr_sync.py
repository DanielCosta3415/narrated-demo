"""Measure fixed synthetic PT-BR renders with independent audio and visual annotations."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import studio
from studio import digest, local, require, run

AUDIO = "a2a346150387892c0e5be97364af30a92903cfa232a9511c31fab2110d9b8aa7"
# S16: acoustic bursts and approximate nasal centres from the PCM only.
STOPS = [("Para", 449, 444, 453), ("pedido", 1141, 1138, 1145),
         ("pressione", 2662, 2660, 2666), ("botão", 3202, 3198, 3206),
         ("pronto", 4683, 4680, 4688)]
NASALS = [("confirme", 2100), ("nome", 2480), ("mensagem", 6275), ("confirmação", 7255)]


def lag(reference, decoded):
    """Positive lags mean delayed audio. Linear cross-correlation within +/- 250 ms."""
    require(len(decoded) >= len(reference) >= 48000 and np.std(reference) > 0 and np.std(decoded) > 0,
            "Short or silent track")
    size = 1 << (len(reference)+len(decoded)-2).bit_length()
    corr = np.fft.irfft(np.fft.rfft(decoded, size)*np.fft.rfft(reference, size).conj(), size)
    offsets = np.arange(-12000, 12001)
    peak = corr[offsets].argmax()
    # Score just the overlapping samples. The signal outside the overlap cannot match.
    delay = int(offsets[peak])
    start = max(0, -delay)
    stop = min(len(reference), len(decoded)-delay)
    norm = np.linalg.norm(reference[start:stop])*np.linalg.norm(decoded[start+delay:stop+delay])
    require(norm > 0, "No audio overlap")
    score = corr[delay]/norm
    require(score > .90, "Unrelated audio")
    return delay, round(float(score), 5)


def composite_lag(native, rendered):
    n = len(native)
    require(native.shape == rendered.shape and 30 <= n <= studio.MAX_FRAMES, "Bad video trace")
    errors = {k:float(np.abs(native[6:-6]-rendered[6+k:n-6+k]).mean()) for k in range(-6, 7)}
    shift = min(errors, key=errors.get)
    require(abs(shift) < 6 and sum(v == errors[shift] for v in errors.values()) == 1,
            "Ambiguous or out-of-range video lag")
    return shift, round(errors[shift], 3)


def release_report(indices, audio_ms=0, moderate=()):
    """First visible separation PTS minus burst. Do not impute ambiguous openings."""
    rows, residuals = [], []
    for (word, center, lower, upper), index in zip(STOPS, indices, strict=True):
        if index is None:
            rows.append(dict(word=word, status="unresolved"))
            continue
        require(type(index) is int and 0 <= index < 244, "Invalid visual annotation")
        visual = index*1000/30
        delta = visual-center-audio_ms
        residuals.append(delta)
        uncertain = index in moderate
        rows.append(dict(word=word, frame=index, delta_ms=round(delta, 1),
                         confidence="moderate" if uncertain else "high",
                         interval_ms=[round(visual-1000/30-upper-audio_ms, 1),
                                      round(visual+uncertain*1000/30-lower-audio_ms, 1)]))
    require(residuals, "No visible releases")
    return dict(events=rows, measured=len(residuals),
                median_ms=round(statistics.median(residuals), 1),
                mean_absolute_ms=round(statistics.mean(map(abs, residuals)), 1))


def verify(folder, runtime):
    tools = studio.tools(runtime)
    wav = local(folder/"speech.wav")
    host = local(folder/"host/presenter.mp4")
    final = local(folder/"delivery/final.mp4")
    refs = studio.load(local(Path(__file__).with_name("ptbr_sync.json")))
    entry = refs[digest(host)]
    require(digest(wav) == AUDIO and digest(final) == entry["delivery"], "Changed media")
    studio.validate(tools, final, 488, True)
    with wave.open(str(wav)) as track:
        reference = np.frombuffer(track.readframes(390400), dtype="<i2").astype(float)
    pcm = run(tools["ffmpeg"], "-nostdin", "-xerror", "-i", final, "-map", "0:a",
              "-f", "s16le", "-")
    shift, score = lag(reference, np.frombuffer(pcm, dtype="<i2").astype(float))
    pts = json.loads(run(tools["ffprobe"], "-select_streams", "v:0", "-show_frames",
                         "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", host))
    require(len(pts["frames"]) == 244 and all(
        abs(float(frame["best_effort_timestamp_time"])-i/30) < .00001
        for i, frame in enumerate(pts["frames"])), "Bad host timestamps")
    crop = run(tools["ffmpeg"], "-nostdin", "-xerror", "-i", host,
               "-vf", "crop=64:36:228:276,format=gray", "-f", "rawvideo", "-")
    area = (np.frombuffer(crop, dtype=np.uint8).reshape(244, 36, 64) < 55).sum(axis=(1, 2))
    # The visual annotations belong to the native host. Check the actual composite too.
    def trace(path, filters):
        raw = run(tools["ffmpeg"], "-nostdin", "-xerror", "-i", path, "-vf",
                  filters+",format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-")
        return np.frombuffer(raw, dtype=np.uint8).reshape(244, 96*56).astype(float)
    native = trace(host, "scale=448:448,crop=96:56:176:228")
    rendered = trace(final, "select=not(mod(n\\,2)),crop=96:56:1616:490")
    video_shift, error = composite_lag(native, rendered)
    offset = shift/48-video_shift*1000/30
    paired = [None, *entry["frames"][1:]]
    return dict(host_sha256=digest(host), audio_lag_samples=shift, correlation=score,
                composite_lag_frames=video_shift, mouth_mae=error,
                nasal_dark_pixels={word:int(area[int(ms*.03)]) for word, ms in NASALS},
                paired_mae_ms=release_report(paired, offset)["mean_absolute_ms"],
                releases=release_report(entry["frames"], offset, entry["moderate"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--runtime", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(local(args.folder), args.runtime), ensure_ascii=False, indent=2))
