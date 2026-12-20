"""Optional phrase direction for synthetic Dora, sampled at 30 Hz."""
import math
from statistics import median

import ptbr_motion
from studio import require


def _pulse(t, center, rise, fall):
    return math.exp(-.5*((t-center)/(rise if t < center else fall))**2)


def _accents(cues, questions):
    """Rank beat maxima before suppression so a weak onset cannot mask a peak."""
    candidates = []
    for i in range(1, len(cues)-1):
        beat, _, energy, pitch = cues[i][6:]
        if beat < .98 or not cues[i-1][6] < beat >= cues[i+1][6]:
            continue
        t = (i+.5)/30
        local = median(c[8] for c in cues[max(0, i-12):i+13])
        score = .65*energy+.35*abs(pitch)+.3*max(0., energy-local)
        if score >= .49 and all(abs(t-q) > 1.05 for q in questions):
            slope = cues[min(i+4, len(cues)-1)][9]-cues[max(0, i-4)][9]
            candidates.append((score, t, slope+.25*pitch))
    selected = []
    for score, t, direction in sorted(candidates, reverse=True):
        if all(abs(t-other[0]) >= 1.75 for other in selected):
            selected.append((t, min(1., (score-.25)*1.5), math.tanh(3*direction)))
    # Reduce consecutive lifts of the same side, without enforcing alternation.
    directed = []
    for t, strength, side in sorted(selected):
        if directed:
            last, weight, previous = directed[-1]
            side = math.tanh(1.4*side-1.8*previous*weight*math.exp(-(t-last)/5))
        directed.append((t, strength, side))
    return directed


def schedule(tracks, cues):
    require(tracks and cues and all(len(c) == 10 and all(map(math.isfinite, c))
                                    for c in cues), "Invalid cadence controls")
    questions, pauses = [], []
    previous = 0.
    for track in tracks:
        require(track["events"], "Missing phrase")
        start = track["start_frame"]/60
        questions.extend(start+ms/1000 for ms in track["questions"])
        for event in track["events"]:
            now = start+event[0]/1000
            gap = now-previous
            require(gap >= 0 and now <= len(cues)/30+.001, "Bad phrase timing")
            # Missing classifier peaks alone do not imply a quiet pause.
            center = round((now-min(.36, gap*.52))*30)
            # Round to the common 3000 Hz grid of 60 Hz scene starts and integer ms.
            if round(gap*3000) >= 1440 and max(c[8] for c in cues[center-2:center+2]) < .18:
                pauses.append((previous, now, min(1., gap/1.1)))
            previous = now
    accents = _accents(cues, questions)
    result = []
    for i, cue in enumerate(cues):
        t = (i+.5)/30
        brow = gaze = breath = left = right = nod = 0.
        for begin, end, depth in pauses:
            breath = max(breath, depth*_pulse(t, end-.14, .22, .46))
            # Look away briefly, return before speech. Suppress eye travel in a blink.
            offset = min(.36, (end-begin)*.52)
            shift = depth*_pulse(t, end-offset, .075, offset*.38)
            if shift > abs(gaze):
                gaze = shift if depth > .78 else -shift
        for q in questions:
            brow = max(brow, _pulse(t, q-.16, .09, .18))
            left = max(left, .78*_pulse(t, q-.11, .23, .36))
            right = max(right, .64*_pulse(t, q-.04, .21, .41))
        for center, strength, side in accents:
            # Pitch direction biases the leading shoulder. Both sides settle slowly.
            def shoulder(lead):
                return strength*(.47+.27*lead)*_pulse(
                    t, center-.035-.06*lead, .15+.08*strength, .26+.13*strength)
            left = max(left, shoulder(-side))
            right = max(right, shoulder(side))
            brow = max(brow, (.22+.55*strength)*_pulse(t, center-.12, .075, .15))
            nod = max(nod, strength*_pulse(t, center+.045, .09, .16))
        # Ease into/out of the take, never reset at internal scene cuts.
        fade = min(1., (i+1)/6, (len(cues)-i)/6)
        fade = fade**2*(3-2*fade)
        result.append((*cue, brow*fade, gaze*fade, nod*fade,
                       left*fade, right*fade, breath*fade))
    return result


def express(t, cue, delta):
    brow, gaze, nod, left, right, breath = cue[10:]
    # Soften the regular beat from the base driver while preserving mouth controls.
    base = (*cue[:6], .32*cue[6], *cue[7:10])
    pitch, yaw, roll = ptbr_motion.express(t, base, delta)
    open_eye = 1-cue[4]
    bias = right-left
    delta[0, 2, 1] -= .007*brow
    delta[0, 1, 1] += .0018*brow
    delta[0, 3, 1] -= .003*brow*(1-bias)
    delta[0, 7, 1] -= .003*brow*(1+bias)
    delta[0, (11, 15), 0] += .0032*gaze*open_eye
    delta[0, (11, 15), 1] += (.0018*abs(gaze)-.0014*brow)*open_eye
    delta[0, (13, 16), 1] -= .0012*cue[7]*open_eye
    return pitch+1.12*nod-.68*breath, yaw+1.1*bias+.65*gaze, roll-.92*bias
