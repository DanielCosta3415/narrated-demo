"""Small release and sentence-ending controls on the shared PT-BR timeline."""
import math
import re
import unicodedata

import ptbr_motion
from studio import require


def marks(tracks, captions, size):
    """Return 3000 Hz ticks. Keep vowel and punctuation evidence inside a take."""
    require(0 < size <= 1800 and len(tracks) == len(captions) > 0, "Invalid phrase inputs")
    releases, stops = [], []
    last = -1
    for track, caption in zip(tracks, captions, strict=True):
        words, _ = ptbr_motion.lexicon(caption)
        # Match the same broad PT-BR words as lexicon, even when a clause
        # consists only of punctuation. Questions keep their existing lift.
        text = unicodedata.normalize("NFC", caption.lower())
        tokens = list(re.finditer(r"[a-záéíóúàâêôãõüç]+", text))
        require(len(tokens) == len(words), "Invalid sentence boundaries")
        endings = {i for i, token in enumerate(tokens)
                   if re.match(r"[.!]+(?=\s|$)", text[token.end():])}
        offset = track["start_frame"]*50
        events = track["events"]
        require(events and offset >= last, "Invalid phrase track")
        for i, (ms, symbol, group, source, word) in enumerate(events):
            tick = offset+3*ms
            require(last < tick < size*100 and 0 <= ms < track["duration_ms"]
                    and 0 <= word < len(words), "Invalid phrase event")
            last = tick
            following = events[i+1] if i+1 < len(events) else None
            if (group == "MBP" and symbol in ("p", "b") and source == "ctc" and following
                    and following[4] == word and following[2] in ("O", "U")
                    and following[3] == "ctc" and 0 < following[0]-ms <= 140):
                releases.append(tick)
            if word in endings and (not following or following[0]-ms >= 260):
                if not following or following[4] != word:
                    if not stops or tick-stops[-1] >= 2700:
                        stops.append(tick)
    return releases, stops


def prepare(tracks, captions, rows, driver):
    """Keep seals and lid controls intact. No propagation between renders."""
    require(all(len(row) == 18 and all(map(math.isfinite, row)) for row in rows),
            "Expected finite cadence controls")
    releases, stops = marks(tracks, captions, len(rows))
    result = list(rows)
    nods = {}
    for tick in releases:
        # The sample time is the center of a 30 Hz frame. Only reinforce
        # voiced rounding after the seal, without shifting the consonant.
        for i in range(tick//100, min(len(rows), tick//100+4)):
            dt = (100*i+50-tick)/3
            jaw, spread, contact, seal = rows[i][:4]
            if 0 < dt < 100 and seal == 0 and contact < .1 and jaw > .04 and spread < -.15:
                lift = .12*min(1., -2*spread)*math.sin(math.pi*dt/100)
                result[i] = (min(1.25, jaw+lift), *result[i][1:])
    for tick in stops:
        center = (tick-50)/100
        for i in range(max(0, math.floor(center)-9), min(len(rows), math.ceil(center)+17)):
            # Ease out at global boundaries, including the smoothing support.
            edge = min(i, len(rows)-1-i)
            fade = max(0., min(1., (edge-8)/8))
            def pulse(offset, radius):
                phase = min(1., abs(i-center-offset)/radius)
                return fade*(.5+.5*math.cos(math.pi*phase))
            row = list(result[i])
            settle = pulse(4, 12)
            row[13] *= 1-.46*settle
            row[14] *= 1-.46*settle
            row[16] *= 1-.32*settle
            result[i] = tuple(row)
            nods[i] = (pulse(1, 9), settle)

    def express(t, cue, delta):
        pitch, yaw, roll = driver(t, cue, delta)
        nod, settle = nods.get(round(t*30), (0., 0.))
        delta[0, 2, 1] += .0025*settle
        delta[0, (3, 7), 1] += .002*settle
        return pitch+.95*nod-.32*settle, yaw, roll

    return result, express
