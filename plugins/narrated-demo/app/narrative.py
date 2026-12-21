"""Lead a new scene with a glance and ease short lateral mouth peaks."""
import math

from studio import require


def prepare(tracks, rows, driver):
    require(tracks and 0 < len(rows) <= 1800 and all(
        len(row) == 18 and all(map(math.isfinite, row)) for row in rows),
        "Invalid narrative controls")
    result = list(rows)
    motion = {}
    last = 0
    for index, track in enumerate(tracks):
        # 3000 ticks per second, sample at the center of a native frame.
        start = track["start_frame"]*50
        # Recover exact 60 Hz boundaries from rounded millisecond receipts.
        end = start+round(track["duration_ms"]*3/50)*50
        events = track["events"]
        require(last <= start < end <= len(rows)*100 and events
                and 0 <= events[0][0] < track["duration_ms"], "Invalid scene timing")
        last = end
        first = max(0, math.ceil((start-50)/100))
        stop = min(len(rows), math.ceil((end-50)/100))
        for i in range(first+1, stop-1):
            window = rows[i-1:i+2]
            if all(r[0] > .04 and r[1] > 0 and r[2] < .1 and r[3] == 0 for r in window):
                left, middle, right = (r[1] for r in window)
                if middle > max(left, right):
                    reduction = min(.12, .25*(2*middle-left-right))
                    result[i] = (rows[i][0], middle-reduction, *rows[i][2:])
        if not index:
            continue
        # Settle the gaze before shifting the shoulders. Use the first
        # acoustic event rather than a fixed delay from the slide cut.
        anchor = (start+events[0][0]*3-50)/100
        side = -1 if index % 2 else 1
        for i in range(first, min(stop, math.ceil(anchor)+31)):
            edge = min(1., max(0., min(i-first, stop-1-i)/6))
            def pulse(delay, width):
                distance = min(1., abs(i-anchor-delay)/width)
                return edge*.5*(1+math.cos(math.pi*distance))
            row = list(result[i])
            axis = 13 if side < 0 else 14
            row[axis] += .24*(1-row[axis])*pulse(8, 12)
            row[16] += (.65*side-row[16])*.36*pulse(12, 16)
            result[i] = tuple(row)
            motion[i] = side, pulse(2, 7), pulse(5, 10), pulse(9, 13)

    def express(t, cue, delta):
        pitch, yaw, roll = driver(t, cue, delta)
        mark = motion.get(round(t*30))
        if mark is None:
            return pitch, yaw, roll
        side, glance, brow, turn = mark
        delta[0, (11, 15), 0] += .003*side*glance*(1-cue[4])
        delta[0, 3 if side < 0 else 7, 1] -= .0035*brow
        return pitch-.42*brow, yaw+1.05*side*turn, roll-.36*side*turn

    return result, express
