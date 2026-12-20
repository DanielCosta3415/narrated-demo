"""Optional phrase-driven weight shifts for synthetic Dora at 30 Hz."""
import math

import upper_body
from studio import require


def schedule(tracks, rows):
    """Attach a slow torso shift and a shorter anticipatory facial accent."""
    require(tracks and rows and all(len(r) >= 15 for r in rows), "Missing body controls")
    anchors = []
    for track in tracks:
        start = track["start_frame"]/60
        events = track["events"]
        require(events, "Missing phrase anchors")
        begin = start+events[0][0]/1000
        finish = start+events[-1][0]/1000
        require(0 <= begin <= finish <= len(rows)/30+.001, "Invalid phrase timing")
        if begin == finish:
            continue
        # Rank pitch changes and stress locally. Avoid cueing every syllable.
        candidates = []
        for i in range(max(0, int(begin*30)), min(len(rows), math.ceil(finish*30))):
            energy, pitch = rows[i][8:10]
            change = pitch-rows[max(int(begin*30), i-4)][9]
            score = .65*energy+.25*abs(change)+.10*abs(pitch)
            if energy > .32 and score > .39:
                candidates.append((score, i, change+.4*pitch))
        for score, i, slope in sorted(candidates, reverse=True):
            if all(abs(i-j) >= 45 for j, _, _ in anchors):
                strength = min(1., score*1.25)*min(1., (finish-begin)/.7)
                anchors.append((i, strength, 1 if slope >= 0 else -1))
    result = []
    for i, row in enumerate(rows):
        lean = focus = 0.
        for j, strength, sign in anchors:
            # Smooth finite pulses with a zero derivative at both ends.
            def pulse(center, width):
                return .5+.5*math.cos(math.pi*min(1., abs(i-center)/width))
            lean += sign*strength*pulse(j+4, 22)
            focus += sign*strength*pulse(j-3, 8)
        fade = min(1., i/10, (len(rows)-1-i)/10)
        fade = fade**2*(3-2*fade)
        result.append((*row, lean*fade, focus*fade))
    return result


def wrap(driver):
    def express(t, cue, delta):
        pitch, yaw, roll = driver(t, cue[:-2], delta)
        lean, focus = cue[-2:]
        visible = 1-cue[4]
        delta[0, (11, 15), 0] += (.0028*focus-.0016*lean)*visible
        delta[0, (13, 16), 1] -= .0015*abs(focus)*visible
        delta[0, 3, 1] -= .0042*max(focus, 0.)
        delta[0, 7, 1] -= .0042*max(-focus, 0.)
        return pitch-.55*abs(focus), yaw+1.35*lean, roll-.85*lean
    return express


def volume(features, cue):
    return upper_body.volume(features, cue[:-2], lean=cue[-2])
