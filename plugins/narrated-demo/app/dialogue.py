"""Question-to-answer direction layered on the synthetic Dora cadence controls."""
import cadence
from studio import require


def turns(tracks, cues):
    """Return spaced intratake turns. Never infer an answer from a scene cut."""
    result = []
    blinks = [(i+.5)/30 for i, c in enumerate(cues) if c[4] > .25]
    for track in tracks:
        start = track["start_frame"]/60
        events = track["events"]
        questions = set(track["questions"])
        require(questions <= {e[0] for e in events}, "Unanchored question")
        for before, after in zip(events, events[1:]):
            if before[0] not in questions or before[4] == after[4]:
                continue
            gap = after[0]-before[0]
            end, reply = start+before[0]/1000, start+after[0]/1000
            if not 180 <= gap <= 1250 or (result and end-result[-1][1] < .65):
                continue
            # A follow-up question during the nod leaves no room for a response.
            if any(0 < q-before[0] <= gap+500 for q in questions):
                continue
            center = end+min(.29, gap*.00046)
            k = int(center*30)
            if cues[k][8] >= .32:
                continue
            blink = (gap >= 430 and center >= 1.2 and
                     max(c[8] for c in cues[k-1:k+2]) < .15 and
                     all(abs(center-b) >= 1.8 for b in blinks))
            first = min(len(cues)-1, int(reply*30))
            # Stress uses a centered 13-frame Hann window. Discard the last
            # six frames so even a following take with no padding stays out.
            stop = (track["start_frame"]*50+track["duration_ms"]*3)//100-6
            if first >= stop:
                continue
            if blink:
                blinks.append(center)
            onset = cues[first:min(first+6, stop)]
            weight = min(1., gap/550)*min(1., max(c[8] for c in onset)/.5)
            result.append((end, reply, center, blink, weight))
    return result


def schedule(tracks, cues):
    rows = cadence.schedule(tracks, cues)
    marks = turns(tracks, cues)
    result = []
    for i, row in enumerate(rows):
        t = (i+.5)/30
        focus = answer = close = 0.
        for end, reply, center, blink, weight in marks:
            focus = max(focus, weight*cadence._pulse(t, end-.05, .19, .16))
            answer = max(answer, weight*cadence._pulse(t, reply+.09, .13, .24))
            if blink:
                close = max(close, cadence._pulse(t, center, .037, .065))
        # Match cadence's boundary easing even if the final word ends abruptly.
        edge = min(1., (i+1)/6, (len(rows)-i)/6)
        fade = edge**2*(3-2*edge)
        focus *= fade
        answer *= fade
        close *= fade
        # Two extra controls precede the last three consumed by upper_body.volume.
        base = list(row[:-3])
        base[4] = max(base[4], close)
        base[11] *= 1-max(close, answer)
        left, right, breath = row[-3:]
        left *= 1-.32*answer
        right = max(right*(1-.48*focus), .68*answer)
        result.append((*base, focus, answer, left, right, breath))
    return result


def express(t, cue, delta):
    focus, answer = cue[13:15]
    pitch, yaw, roll = cadence.express(t, (*cue[:13], *cue[-3:]), delta)
    # Keep lip landmarks intact. The brow leads the change in head inclination.
    delta[0, 3, 1] -= .0038*focus
    delta[0, 7, 1] += .0018*focus
    delta[0, (13, 16), 1] -= .0016*answer*(1-cue[4])
    return pitch+1.45*answer-.42*focus, yaw+.9*(answer-focus), roll+.8*focus
