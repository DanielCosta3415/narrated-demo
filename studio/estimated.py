"""Experimental cross-speaker viseme transfer. No reference audio goes into the mix."""
from importlib.metadata import version
import wave

from . import original, visemes

ALIGNMENT = "qwen-estimated-dtw-v1"
HOP = 960  # 20 ms at 48 kHz


def features(pcm, rate):
    """Short-time log filterbank energies, channel normalized within an utterance."""
    import numpy as np
    x = np.asarray(pcm, dtype="f4")
    if (x.ndim != 1 or rate not in (24000, 48000) or not rate//5 <= len(x) <= rate*30
            or not np.isfinite(x).all() or np.std(x) < .0001):
        raise ValueError("Check alignment speech")
    hop = rate//50
    width = hop*2
    pad = np.pad(x, (hop, width))
    blocks = np.lib.stride_tricks.sliding_window_view(pad, width)[::hop][:(len(x)+hop-1)//hop]
    power = abs(np.fft.rfft(blocks*np.hanning(width)))**2
    # Both rates have a 25 Hz bin spacing. Ignore high frequencies beyond 8 kHz.
    bands = [2, 6, 10, 15, 21, 28, 37, 48, 62, 80, 102, 130, 165, 210, 265, 320]
    energy = np.column_stack([power[:, a:b].sum(axis=1) for a,b in zip(bands, bands[1:])])
    log = np.log(np.maximum(energy, energy.max()*1e-7 + 1e-12))
    return (log-log.mean(axis=0))/np.maximum(log.std(axis=0), .25)


def transfer(guide, target, rows):
    """Bounded DTW with a diagonal prior. These are estimates, never native token times."""
    import numpy as np
    visemes.validate(rows, len(guide)*2)
    if not .5 <= len(target)/(2*len(guide)) <= 2:
        raise ValueError("Incompatible guide and clone durations")
    a, b = features(guide, 24000), features(target, 48000)
    n, m = len(a), len(b)
    back = np.zeros((n, m), dtype="uint8")
    prev = np.full(m+1, np.inf)
    prev[0] = 0
    band = max(6, min(70, round(m*.25)))
    for i, frame in enumerate(a, 1):
        mid = round(i*m/n)
        lo, hi = max(1, mid-band), min(m, mid+band)
        costs = np.mean((b[lo-1:hi]-frame)**2, axis=1)
        current = np.full(m+1, np.inf)
        for j, cost in enumerate(costs, lo):
            choices = (prev[j-1], prev[j]+.18, current[j-1]+.18)
            best = min(choices)
            current[j] = best + cost + .1*abs(mid-j)/band
            back[i-1,j-1] = choices.index(best)
        prev = current
    i,j = n,m
    matches = [[] for _ in range(n)]
    while i and j:
        matches[i-1].append(j-.5)
        step = back[i-1,j-1]
        i -= int(step != 2)
        j -= int(step != 1)
    if i or j or not np.isfinite(prev[m]):
        raise ValueError("Incomplete alignment")
    # The final analysis block can be shorter than a hop. Use the actual
    # centre of every block and pin both ends to the decoded sample counts.
    source = (np.arange(n)+.5)*HOP
    source[-1] = ((n-1)*HOP + len(guide)*2)/2
    last_center = ((m-1)*HOP + len(target))/2
    destination = np.array([sum(min(x*HOP, last_center) for x in v)/len(v) for v in matches])
    source = np.r_[0., source, len(guide)*2]
    destination = np.r_[0., destination, len(target)]

    # A small linear component keeps brief contacts distinct on compressed paths.
    def map_time(sample):
        u = sample/(len(guide)*2)
        position = np.interp(sample, source, destination)
        return round(.9*position + .1*u*len(target))

    track = [[map_time(s), map_time(e), k] for s,e,k in rows]
    visemes.validate(track, len(target))
    return track


def apply(pipeline, config, tl, scenes, work, authorized):
    import native_runtime
    native_runtime.prepare()
    import numpy as np
    from kokoro_onnx import Kokoro
    guide = dict(config, voice="Dora")
    profile = pipeline.profile(guide)
    original.validate_profile("Dora", profile)
    if version("kokoro-onnx") != profile["engine_version"]:
        raise ValueError("Unverified guide engine")
    engine = Kokoro(config["model"], config["voices"])
    for i, (scene, cut, row) in enumerate(zip(scenes, tl["cuts"], tl["speech"], strict=True)):
        if "presenter" not in scene:
            continue
        if not authorized():
            raise ValueError("Permission changed")
        audio, rate, tokens = engine.create_timed(row["text"], profile["speaker"], speed=1,
            lang="pt-br", trim=False, sentence_pause=0, clause_pause=0)
        if rate != 24000:
            raise ValueError("Wrong guide sample rate")
        with wave.open(str(work/f"voice{i}.wav")) as wav:
            if wav.getparams()[:4] != (1,2,48000,row["samples"]):
                raise ValueError("Wrong target audio")
            pcm = np.frombuffer(wav.readframes(row["samples"]), dtype="<i2").astype("f4")/32768
        cut["visemes"] = transfer(audio, pcm, visemes.timings(tokens,len(audio)*2))
