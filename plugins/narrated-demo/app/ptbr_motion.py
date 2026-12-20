"""Script-guided visual alignment for synthetic Brazilian Portuguese takes."""
import math
import re
import unicodedata

from studio import require
from visemes import SHAPES, classify

VOWELS = "aeiouáéíóúàâêôãõü"
LABIAL = {"MBP", "FV"}


def lexicon(text):
    """Broad visual targets, not a phonetic transcription. Keep word indices for QA."""
    words = re.findall(r"[a-záéíóúàâêôãõüç]+[?!]?", unicodedata.normalize("NFC", text.lower()))
    require(words and not any(c.isdigit() for c in text), "Spell numbers out in Portuguese")
    targets = []
    for index, token in enumerate(words):
        word = token.rstrip("?!")
        i = 0
        while i < len(word):
            letter = word[i]
            pair = word[i:i+2]
            nxt = word[i+1:i+2]
            i += 1
            if pair in ("ão", "õe"):
                group = "AO" if pair == "ão" else "OE"
                i += 1
            elif pair in ("ch", "lh", "nh", "rr", "ss"):
                group = {"ch":"SH", "lh":"TD", "nh":"TD", "rr":"R", "ss":"SZ"}[pair]
                i += 1
            elif pair in ("qu", "gu") and word[i+1:i+2] in ("e", "i", "ê", "é", "í"):
                group = "KG"
                i += 1
            elif letter in "mn" and i > 1 and word[i-2] in VOWELS and (not nxt or nxt not in VOWELS):
                continue  # Nasal coda, including final -em and -im.
            elif letter == "h":
                continue
            elif letter in "cg" and nxt in ("e", "i", "ê", "é", "í"):
                group = "SZ" if letter == "c" else "SH"
            elif letter in "dt" and (nxt == "i" or (nxt == "e" and i+1 == len(word))):
                group = "SH"
            elif (letter == "l" and (not nxt or nxt not in VOWELS)) or (letter == "o" and not nxt):
                group = "U"
            elif letter == "e" and not nxt:
                group = "I"
            else:
                group = next(g for g, chars in (
                    ("MBP","mpb"), ("FV","fv"), ("A","aáàâã"), ("E","eêé"), ("I","iíy"),
                    ("O","oôóõ"), ("U","uúüw"), ("SH","jx"), ("SZ","szç"),
                    ("TD","tdln"), ("KG","cqkg"), ("R","r")) if letter in chars)
            targets.append((index, group))
    return words, targets


def acoustic(phone):
    base = unicodedata.normalize("NFD", phone)
    if base.startswith(("ɐ̃ʊ", "ãʊ", "ãw")):
        return "AO"
    try:
        return classify(base)
    except ValueError:
        return "?"


def cost(a, b):
    if a == b:
        return 0
    if a in LABIAL or b in LABIAL:
        return 2.2
    if any(a in family and b in family for family in
           (("A","AO","O","OE"), ("E","I"), ("O","U","AO"), ("SH","SZ","TD"))):
        return .35
    return 1.45


def align(text, peaks, duration):
    """Monotone edit alignment to CTC anchors. Never cross a take boundary."""
    words, targets = lexicon(text)
    require(0 < len(peaks) <= 1200 and all(
        type(t) is int and 0 <= t < duration and (not i or peaks[i-1][0] < t)
        for i, (t, _) in enumerate(peaks)), "Invalid acoustic anchors")
    groups = [acoustic(phone) for _, phone in peaks]
    n, m = len(targets), len(groups)
    table = [[(i+j, None) for j in range(m+1)] for i in range(n+1)]
    for i, (_, target) in enumerate(targets, 1):
        for j, observed in enumerate(groups, 1):
            table[i][j] = min((table[i-1][j-1][0]+cost(target, observed), 0),
                              (table[i-1][j][0]+1, 1), (table[i][j-1][0]+1, 2))
    require(table[n][m][0] <= .56*max(n, m), "Speech and script diverge")
    anchors = {}
    i, j = n, m
    while i and j:
        step = table[i][j][1]
        if step == 0:
            anchors[i-1] = j-1
        i -= step != 2
        j -= step != 1
    events = []
    for i, (word, group) in enumerate(targets):
        if i in anchors:
            j = anchors[i]
            ms, raw = peaks[j]
            source = "ctc" if groups[j] == group else "mapped"
            # Preserve acoustic reductions (e.g. unstressed o -> ʊ) over spelling.
            if (group in ("O", "U", "I", "E") and groups[j] in ("O", "U", "I", "E")
                    or cost(group, groups[j]) > 1 and groups[j] != "?"):
                group = groups[j]
                source = "ctc"
        elif group in LABIAL and i-1 in anchors and i+1 in anchors:
            before, after = peaks[anchors[i-1]][0], peaks[anchors[i+1]][0]
            if not 60 <= after-before <= 260:
                continue
            ms, raw, source = (before+after)//2, "", "estimated"
        else:
            continue
        events.append([ms, raw, group, source, word])
    require(events, "No usable phonemes")
    questions = [ms for k, (ms, _, _, _, w) in enumerate(events)
                 if words[w].endswith("?") and (k+1 == len(events) or events[k+1][4] != w)]
    return events, questions


def intonation(samples):
    """Relative pitch accents from 50 ms windows, one per native video frame."""
    import numpy as np
    require(len(samples) >= 1600 and len(samples) % 1600 == 0, "Expected padded PCM")
    windows = np.pad(samples.astype(float), 400)
    contour = np.zeros(len(samples)//1600)
    for i in range(len(contour)):
        window = windows[i*1600:i*1600+2400]
        x = window-window.mean()
        if x.std() < 180:
            continue
        spectrum = np.fft.rfft(x*np.hanning(len(x)), 8192)
        corr = np.fft.irfft(abs(spectrum)**2)[:535]
        maxima = np.flatnonzero((corr[1:-1] > corr[:-2]) & (corr[1:-1] >= corr[2:]))+1
        candidates = maxima[(maxima >= 120) & (corr[maxima] > .48*corr[0])]
        if candidates.size:
            contour[i] = 48000/candidates[0]
    voiced = contour > 0
    if voiced.sum() < 4:
        return np.zeros_like(contour)
    contour[voiced] = np.clip(2.4*np.log2(contour[voiced]/np.median(contour[voiced])), -1, 1)
    return np.convolve(np.pad(contour, 4), np.hanning(9)/4, "valid")


def choreography(tracks, envelope, pitch=None):
    import numpy as np
    points, seals, blinks, questions, endings = [], [], [], [], []
    if pitch is None:
        pitch = np.zeros(len(envelope))
    require(len(pitch) == len(envelope) and np.isfinite(pitch).all(), "Bad pitch contour")
    for track in tracks:
        start = track["start_frame"]*1000/60
        events = track["events"]
        questions.extend(start+t for t in track["questions"])
        endings.append(start+events[-1][0])
        for i, (ms, symbol, group, _, _) in enumerate(events):
            now = start+ms
            following = events[i+1][0]-ms if i+1 < len(events) else track["duration_ms"]-ms
            if group == "MBP":
                seals.append((now, symbol in ("p", "b")))
            if group in ("AO", "OE"):
                points.append((now, SHAPES["A" if group == "AO" else "O"]))
                points.append((now+min(95, following*.62), SHAPES["U" if group == "AO" else "I"]))
            else:
                points.append((now, SHAPES[group]))
            if following > 245 and now-(blinks[-1] if blinks else 0) > 2100:
                blinks.append(now+min(195, following*.54))
    times, shapes = map(np.array, zip(*points))
    energy = np.array([level for level, _ in envelope])
    stress = np.convolve(np.pad(energy, 6), np.hanning(13)/6, "valid")
    beats = []
    for i in range(2, len(energy)-2):
        if stress[i] > .53 and stress[i] == max(stress[i-2:i+3]) and (not beats or i-beats[-1] > 24):
            beats.append(i)
    cues = []
    for i, level in enumerate(energy):
        ms = (i+.5)*1000/30
        def peak(centers, width):
            return max((math.exp(-.5*((ms-c)/width)**2) for c in centers), default=0.)
        weights = np.exp(-.5*((times-ms-12)/38)**2)
        jaw, spread, contact = weights @ shapes / max(weights.sum(), 1e-6)
        # Stop bursts mark the release, whereas /m/ can sustain a closed mouth.
        seal = release = 0.
        for center, stop in seals:
            dt = ms-center
            if stop:
                seal = max(seal, min((dt+85)/42, (29-dt)/29))
                if 0 < dt < 95:
                    release = max(release, math.sin(math.pi*dt/95))
            else:
                seal = max(seal, (67-abs(dt+9))/44)
        seal = min(1., seal)
        active = min(1, level*5)*(1-seal)
        beat = peak([b*1000/30+50 for b in beats], 124)
        blink = max((math.exp(-.5*((ms-c)/(38 if ms < c else 72))**2)
                     for c in blinks), default=0.)
        cues.append(((jaw*(.47+.64*level)+.17*release)*active, spread*active, contact*active, seal,
                     blink, peak(questions, 240), beat, max(peak([0], 365), peak(endings, 300)),
                     stress[i], pitch[i]))
    return cues


def express(t, cue, delta):
    jaw, spread, contact, seal, blink, question, beat, smile, stress, lift = cue
    delta[0, 19, 1] += .038*jaw-.004*contact-.003*seal
    delta[0, 17, 1] -= .003*jaw+.002*contact
    delta[0, 17, 2] += .009*spread
    delta[0, (14, 20), 1] -= .007*spread+.009*smile*(1-seal)
    delta[0, 20, 2] -= .005*spread
    delta[0, (11, 15), 1] += .019*blink-.001*question
    delta[0, (13, 16), 1] -= .006*blink+.002*smile
    delta[0, (3, 7), 1] -= .005*question+.002*beat+.002*stress+.005*lift
    delta[0, 3, 1] -= .002*question
    delta[0, (11, 15), 0] += .0016*math.tanh(3*math.sin(1.8*t))*(1-blink)
    return (1.4*beat-1.65*question-.95*lift+.42*math.sin(2*t),
            1.35*math.sin(1.55*t)+.9*math.sin(2.1*t)+.85*smile,
            .75*math.sin(1.9*t)+1.25*question+.48*lift)
