"""Voiced accents for synthetic Dora at 30 Hz, between quiet returns."""
import math

import pause_motion


def accents(tracks, rows):
    quiet = pause_motion.pauses(tracks, rows)
    candidates = []
    for track in tracks:
        start = track["start_frame"] / 2
        first = math.ceil(start + track["events"][0][0]*.03)
        last = math.floor(start + track["events"][-1][0]*.03)
        for i in range(first+9, last-8):
            stress, pitch = rows[i][8:10]
            if not (stress >= .38 and rows[i-1][8] < stress >= rows[i+1][8]):
                continue
            if any(abs(i-end) < 38 for end, _, _ in quiet):
                continue
            # Avoid unvoiced noise and accents hidden by a blink or a question.
            window = rows[i-6:i+5]
            if (max(max(r[4], r[5]) for r in window) > .65 or
                    max(abs(r[9]) for r in window) < .06):
                continue
            slope = rows[i+4][9]-rows[i-4][9]
            strength = min(1., .85*stress+.35*abs(slope)+.20*abs(pitch))
            candidates.append((strength, i, slope+.35*pitch))
    chosen = []
    for strength, i, contour in sorted(candidates, reverse=True):
        if all(abs(i-j) >= 39 for j, _, _ in chosen):
            chosen.append((i, strength, contour))
    marks = []
    for i, strength, contour in sorted(chosen):
        # Discourage repeated glances in the same direction on weak contours.
        if marks:
            j, weight, previous = marks[-1]
            contour -= .55*previous*weight*math.exp(-(i-j)/105)
        marks.append((i, float(strength), 1 if contour >= 0 else -1))
    return marks


def prepare(tracks, rows, driver):
    marks = accents(tracks, rows)
    if not marks:
        return rows, driver
    result = list(rows)
    motion = {}
    for center, strength, side in marks:
        for i in range(max(0, center-14), min(len(rows), center+21)):
            # Preserve endpoints even after torso (radius 5) and pose
            # (radius 3) filtering. Internal scene cuts remain continuous.
            margin = min(i, len(rows)-1-i)
            fade = max(0., min(1., (margin-8)/8))
            fade = fade*fade*(3-2*fade)
            def pulse(offset, attack, release):
                dt = i-center-offset
                phase = min(1., abs(dt)/(attack if dt < 0 else release))
                return fade*strength*(.5+.5*math.cos(math.pi*phase))
            row = list(rows[i])
            # Stagger clavicle lift and weight transfer behind the gaze.
            for axis, sign in ((13, -1), (14, 1)):
                lead = side*sign
                rise = pulse(2-2*lead, 12, 16)
                row[axis] += (1-row[axis])*(.42+.23*lead)*rise
            turn = .55*pulse(4, 14, 16)
            row[16] += (side-row[16])*turn
            result[i] = tuple(row)
            motion[i] = (side, pulse(-5, 6, 8), pulse(-3, 7, 9),
                         pulse(1, 10, 13), pulse(5, 7, 10))

    def express(t, cue, delta):
        pitch, yaw, roll = driver(t, cue, delta)
        mark = motion.get(round(t*30))
        if mark is None:
            return pitch, yaw, roll
        side, glance, brow, turn, nod = mark
        delta[0, (11, 15), 0] += .0045*side*glance*(1-cue[4])
        delta[0, 2, 1] -= .005*brow
        delta[0, 3 if side < 0 else 7, 1] -= .007*brow
        return (pitch+1.15*nod-.65*brow, yaw+1.35*side*turn,
                roll-.65*side*turn)

    return result, express
