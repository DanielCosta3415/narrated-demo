"""Bounded nods and head shakes for isolated synthetic PT-BR replies."""
import math
import re
import unicodedata

import dialogue
from ptbr_motion import lexicon
from studio import require


def marks(tracks, cues, captions):
    """Use approved text and aligned word indices, never a guessed transcript."""
    require(len(captions) == len(tracks), "Missing reply captions")
    eligible = {end: strength for end, _, _, _, strength in dialogue.turns(tracks, cues)}
    result = []
    for track, caption in zip(tracks, captions, strict=True):
        text = unicodedata.normalize("NFC", caption).strip().lower()
        match = re.fullmatch(r"[^?]+\?\s+(sim|não)[.!]?", text)
        if not match:
            continue
        words, _ = lexicon(text)
        start = track["start_frame"]/60
        for before, after in zip(track["events"], track["events"][1:]):
            if (before[4], after[4]) != (len(words)-2, len(words)-1):
                continue
            strength = eligible.get(start+before[0]/1000, 0.)
            if not strength:
                continue
            # A short preparation precedes the first aligned sound. End inside
            # the take even with a zero-pause cut on an odd 60 Hz frame.
            onset = start+after[0]/1000
            begin = max(start+before[0]/1000, onset-.18)
            finish = min(start+track["duration_ms"]/1000-.035, onset+.61)
            if finish-begin >= .36:
                result.append((begin, finish, match[1] == "sim", strength))
    return result


def schedule(tracks, cues, captions):
    rows = dialogue.schedule(tracks, cues)
    windows = marks(tracks, cues, captions)
    result = []
    for i, row in enumerate(rows):
        t = (i+.5)/30
        nod = shake = engage = lean = 0.
        for begin, finish, yes, strength in windows:
            if not begin < t < finish:
                continue
            duration = finish-begin
            u = (t-begin)/duration
            # Smooth endpoints. Shorten the travel when the available time shrinks.
            engage = strength*min(1., duration/.68)*math.sin(math.pi*u)**2
            if yes:
                nod = engage*math.cos(2*math.pi*(u-.42))
            else:
                shake = engage*math.sin(2*math.pi*u)
            # Shoulder response lags the head and shifts weight to the other side.
            lean = engage*math.sin(2*math.pi*(u-.10))*(.38 if yes else 1.)
        left, right, breath = row[-3:]
        left += (1-left)*.62*max(0., lean)
        right += (1-right)*.62*max(0., -lean)
        result.append((*row[:-3], nod, shake, engage, left, right, breath))
    return result


def express(t, cue, delta):
    nod, shake, engage = cue[15:18]
    base = (*cue[:14], cue[14]*(1-engage), *cue[-3:])
    pitch, yaw, roll = dialogue.express(t, base, delta)
    # Brief eyelid tightening and asymmetric brow motion. Preserve lip targets.
    delta[0, (13, 16), 1] -= .0024*engage*(1-cue[4])
    delta[0, (11, 15), 0] -= .0022*shake*(1-cue[4])
    delta[0, 3, 1] -= .0032*(nod+shake)
    delta[0, 7, 1] -= .0032*(nod-shake)
    return pitch+3.5*nod, yaw+6.8*shake, roll-.85*shake
