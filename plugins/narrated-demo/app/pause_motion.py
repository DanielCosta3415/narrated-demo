"""Quiet phrase transitions for synthetic Dora's smoothed cadence at 30 Hz."""
import math

from studio import require


def pauses(tracks, rows):
    """Require phonetic separation and low sustained acoustic stress."""
    require(tracks and rows and len(rows) <= 1800 and all(
        len(row) == 18 and all(map(math.isfinite, row)) for row in rows),
        "Invalid cadence posture")
    previous = None
    accepted = []
    for track in tracks:
        require(track["events"], "Missing phrase")
        for event in track["events"]:
            # 3000 ticks/s represents milliseconds and 60 Hz scene starts exactly.
            now = track["start_frame"]*50 + event[0]*3
            require(0 <= now <= 100*len(rows) and (previous is None or previous <= now),
                    "Invalid pause timing")
            if previous is not None and now-previous >= 1260:
                end = round(now/100)
                last = math.ceil(previous/100)
                start = max(last, end-23)
                quiet = [r[8] for r in rows[start+3:end-3]]
                if (quiet and max(quiet) < .18 and end+4 < len(rows)
                        and max(r[8] for r in rows[max(0, last-10):last+1]) > .25
                        and max(r[8] for r in rows[end:end+10]) > .25
                        and (not accepted or end-accepted[-1][0] >= 42)):
                    # A plosive at onset may have no pitch. Follow the most
                    # prominent voiced contour in the next third of a second.
                    contour = max((r[9] for r in rows[end:end+10]), key=abs)
                    side = 1 if contour >= 0 else -1
                    accepted.append((end, min(1., (end-start)/21), side))
            previous = now
    return accepted


def prepare(tracks, rows, driver):
    """Glance, expand the chest, then lift a brow as speech resumes."""
    marks = pauses(tracks, rows)
    if not marks:
        return rows, driver
    result = list(rows)
    accents = {}
    for end, depth, side in marks:
        for i in range(max(0, end-20), min(len(rows), end+22)):
            def pulse(peak, rise, fall):
                x = i-end-peak
                width = rise if x < 0 else fall
                return .5+.5*math.cos(math.pi*min(1., abs(x)/width))
            weight = depth*min(1., i/7, (len(rows)-1-i)/9)
            glance = weight*pulse(-9, 7, 7)
            inhale = weight*pulse(-4, 12, 19)
            accent = weight*pulse(-2, 6, 9)
            settle = weight*pulse(1, 14, 20)
            row = list(rows[i])
            for axis, sign in ((13, -1), (14, 1)):
                lift = weight*pulse(-4+2*sign*side, 10, 17)
                row[axis] += (1-row[axis])*(.49-.17*sign*side)*lift
            row[15] += (1-row[15])*.82*inhale
            row[16] = (1-.45*settle)*row[16] + .45*side*settle
            result[i] = tuple(row)
            accents[i] = (side, glance, inhale, accent)

    def express(t, cue, delta):
        pitch, yaw, roll = driver(t, cue, delta)
        key = round(t*30)
        if key not in accents:
            return pitch, yaw, roll
        side, glance, inhale, accent = accents[key]
        # The original cadence gaze also moves the lids. Compensate in X
        # only, leaving its vertical trajectory and closures intact.
        horizontal = (-.88*side-cue[11])*glance
        delta[0, (11, 15), 0] += .0032*horizontal*(1-cue[4])
        delta[0, 2, 1] -= .005*accent
        delta[0, 3 if side > 0 else 7, 1] -= .006*accent
        return pitch-.85*inhale, yaw-1.45*side*glance, roll+.48*side*accent

    return result, express
