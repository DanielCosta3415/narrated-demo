"""Offline phonetic motion for the approved, fixed Studio synthetic master."""
import json
import math
from studio import require

GRAPH = "3d1479b5c70836645a4310902479f7f7e8bbc8c16c58745d918804f4f6f9d120"
VOCAB = "d732ab2456c0c017930001dc9af0b41b3b93d25b2eb9740bf9d925508d7d87d0"


def recognize(folder, samples):
    import numpy as np
    import onnxruntime as ort
    from neural_face import checked
    require(ort.__version__ == "1.20.1", "Unsupported phone runtime")
    vocab = json.loads(checked(folder/"vocab.json", VOCAB, 5000))
    phones = {v:k for k, v in vocab.items()}
    graph = checked(folder/"model_quantized.onnx", GRAPH, 318_000_000)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    model = ort.InferenceSession(graph, options, providers=["CPUExecutionProvider"])
    # Symmetric FIR before 48 -> 16 kHz decimation, no delay in same mode.
    taps = np.sinc(np.arange(-60, 61)*.31)*np.hamming(121)
    x = np.convolve(samples, taps/taps.sum(), "same")[::3]
    x = ((x-x.mean())/math.sqrt(x.var()+1e-7)).astype("float32")
    logits, = model.run(["logits"], {"input_values": x[None]})
    positions = 1 + (len(x)-400)//320
    require(logits.shape == (1, positions, 392) and np.isfinite(logits).all(), "Bad phone logits")
    path = logits[0].argmax(axis=1)
    events = []
    for i, token in enumerate(path):
        if token == 0 or (i and token == path[i-1]):
            continue
        j = i+1
        while j < len(path) and path[j] == token:
            j += 1
        # CTC emits peaks. A 400-sample receptive field advances by 320 samples.
        events.append([round(12.5+10*(i+j-1)), phones[token]])
    return events


# Jaw aperture, corner spread (negative = round), upper teeth/lower lip contact.
SHAPES = {
    "MBP": (0., 0., 0.), "FV": (.12, .25, 1.), "A": (1., .1, 0.),
    "E": (.68, .62, 0.), "I": (.35, .96, 0.), "O": (.70, -.76, 0.),
    "U": (.34, -1., 0.), "SH": (.22, -.47, 0.), "SZ": (.17, .58, 0.),
    "TD": (.32, .18, 0.), "KG": (.45, 0., 0.), "R": (.39, -.15, 0.),
}


def classify(phone):
    for group, letters in (("MBP", "mpb"), ("FV", "fv"), ("A", "aɐɑæʌ"),
                           ("E", "ɛeə"), ("I", "ɪiɨj"), ("O", "ɔo"), ("U", "ʊuw"),
                           ("SH", "ʃʒ"), ("SZ", "sz"), ("TD", "tdlnɲ"),
                           ("KG", "kɡgŋ"), ("R", "ɾɹʁrh")):
        if phone and phone[0] in letters:
            return group
    raise ValueError("Unmapped phoneme")


def timeline(events):
    result = []
    for ms, phone in events:
        require(type(ms) is int and 0 <= ms < 17600 and
                (not result or result[-1][0] < ms), "Invalid CTC timing")
        result.append([ms, phone, classify(phone), "ctc"])
    require(result, "No phonemes")
    # Script-specific correction for the approved WAV only. /p/ before "reencho".
    if not any(7750 <= ms <= 7830 and group == "MBP" for ms, _, group, _ in result):
        require(all(ms != 7790 for ms, *_ in result), "Correction conflict")
        result.append([7790, "p", "MBP", "script"])
    return sorted(result)


def drive(events, envelope):
    import numpy as np
    require(len(envelope) == 528, "Wrong duration")
    times = np.array([ms for ms, *_ in events])
    targets = np.array([SHAPES[group] for _, _, group, _ in events])
    closing = np.array([group == "MBP" for _, _, group, _ in events])
    require(closing.any(), "Missing bilabials")
    energy = np.array([e for e, _ in envelope])
    accent = np.convolve(energy, np.hanning(15)/7, mode="same")
    cues = []
    for index, level in enumerate(energy):
        # Sample at frame centre. Blend neighbours and anticipate rounding by 15 ms.
        ms = (index+.5)*1000/30
        dist = times-ms
        weights = np.exp(-.5*((dist-15)/40)**2)
        jaw, spread, contact = weights @ targets / max(weights.sum(), 1e-8)
        seal = np.clip((70-np.min(abs(dist[closing]-10)))/45, 0, 1)
        active = np.clip(level*5, 0, 1)*(1-seal)
        cues.append((jaw*(.43+.70*level)*active, spread*active, contact*active,
                     accent[index], seal))
    return cues


def express(t, cue, delta):
    jaw, spread, contact, accent, seal = cue
    def pulse(center, width):
        return math.exp(-.5*((t-center)/width)**2)

    # Irregular blinks during pauses, asymmetric eyelid travel.
    blink = max(pulse(c, .042 if t < c else .064) for c in (2.68, 5.09, 7.43, 10.72, 13.27, 16.04))
    smile = .52*pulse(.1, .44)+.42*pulse(4.96, .39)+.72*pulse(17.48, .51)
    brow = .5*accent + .45*pulse(5.72, .28) + .40*pulse(13.65, .32)
    delta[0, 19, 1] += .039*jaw-.004*contact-.003*seal
    delta[0, 17, 1] -= .003*jaw+.002*contact
    delta[0, 17, 2] += .008*spread
    delta[0, (14, 20), 1] -= .007*spread+.008*smile
    delta[0, 20, 2] -= .005*spread
    delta[0, (11, 15), 1] += .020*blink
    delta[0, (13, 16), 1] -= .006*blink+.0015*smile
    delta[0, (3, 7), 1] -= .006*brow
    nod = sum(pulse(c, .14)-.52*pulse(c-.23, .17) for c in (1.52, 4.55, 6.21, 9.99, 12.39, 16.57))
    return (1.55*nod+.60*math.sin(t*2.35)+.64*accent,
            1.7*math.sin(t*1.35)+.7*math.sin(t*2.13), .9*math.sin(t*1.62))
