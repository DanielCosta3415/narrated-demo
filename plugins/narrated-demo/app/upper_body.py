"""Bounded clavicle and chest motion on Dora's neural appearance volume only."""
import math

from studio import require


def volume(features, cue, *, lean=0.):
    """Sample the original 3-D features anew for each frame, before Ditto inference."""
    import numpy as np
    left, right, breath = cue[-3:]
    require(features.shape == (1, 32, 16, 64, 64) and -1 <= lean <= 1 and
            all(0 <= v <= 1 for v in (left, right, breath)), "Invalid shoulder control")
    if max(left, right, breath) == 0 and not lean:
        return features
    z, y, x = np.mgrid[0:16, 40:64, 0:64].astype(np.float32)
    # Coordinates in feature cells. Z is learned depth, not measured anatomy.
    lateral = x-31.5
    radius = np.maximum(abs(lateral)-6, 0)
    weight = np.clip((y-41)/10, 0, 1)
    weight = weight**2*(3-2*weight)
    axis = np.where(lateral < 0, left, right).astype(np.float32)
    angle = weight*(.049*axis+.012*breath)
    # Inverse rotation about the neck base with a small anterior chest expansion.
    bend = .025*breath*weight
    dy = y-52
    forward = (7.5-z)*4
    roll_y = np.sin(angle)*radius+np.cos(angle)*dy
    sy = 52+np.cos(bend)*roll_y+np.sin(bend)*forward+.44*breath*weight
    sz = 7.5-(np.cos(bend)*forward-np.sin(bend)*roll_y)/4
    sx = x+np.sign(lateral)*np.minimum(radius/6, 1)*((np.cos(angle)-1)*radius-np.sin(angle)*dy)
    if lean:
        # Small axial turn and weight transfer, anchored above the collar.
        turn = .032*lean*weight
        horizontal = sx-31.5-.82*lean*weight
        depth = (7.5-sz)*4
        sx = 31.5+np.cos(turn)*horizontal-np.sin(turn)*depth
        sz = 7.5-(np.sin(turn)*horizontal+np.cos(turn)*depth)/4
    # Trilinear interpolation over the lower volume only. No RGB postprocessing.
    grid = np.stack((sz, sy, sx)).clip(0, np.array([15, 63, 63])[:, None, None, None])
    lo = grid.astype(np.int32)
    hi = np.minimum(lo+1, np.array([15, 63, 63])[:, None, None, None])
    frac = (grid-lo).astype(np.float32)
    out = features.copy()
    slab = np.zeros_like(features[0, :, :, 40:, :])
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = ((frac[0] if a else 1-frac[0])*(frac[1] if b else 1-frac[1])*
                     (frac[2] if c else 1-frac[2]))
                slab += features[0][:, (hi if a else lo)[0], (hi if b else lo)[1],
                                    (hi if c else lo)[2]]*w
    out[0, :, :, 40:, :] = slab
    return out


def schedule(tracks, cues):
    """Deterministic shoulder accents and pre-phrase inhalations, in screen space."""
    require(cues and tracks, "Missing performance")
    questions, breaths, accents = [], [], []
    end = 0.
    for track in tracks:
        start = track["start_frame"]/60
        events = track["events"]
        first = start+events[0][0]/1000
        if first-end >= .32:
            breaths.append(first-.12)
        for before, after in zip(events, events[1:]):
            if after[0]-before[0] >= 530:
                breaths.append(start+after[0]/1000-.15)
        end = start+events[-1][0]/1000
        questions.extend(start+ms/1000 for ms in track["questions"])
    # Pick sparse prosodic peaks with a refractory period around questions.
    for i, cue in enumerate(cues):
        t = (i+.5)/30
        if (cue[6] > .99 and cue[8] > .4 and all(abs(t-q) > .95 for q in questions)
                and (not accents or t-accents[-1] > 1.65)):
            accents.append(t)

    def pulse(t, center, attack, decay):
        return math.exp(-.5*((t-center)/(attack if t < center else decay))**2)

    result = []
    for i, cue in enumerate(cues):
        t = (i+.5)/30
        def peak(centers, advance, attack, decay):
            return max((pulse(t, c-advance, attack, decay) for c in centers), default=0.)
        inhale = peak(breaths, 0, .22, .50)
        left = .84*peak(questions, .115, .22, .34)+.54*peak(accents[::2], .07, .21, .31)
        right = .69*peak(questions, .055, .21, .39)+.52*peak(accents[1::2], .05, .20, .32)
        brow = peak(questions, .17, .085, .17)+.46*peak(accents, .12, .07, .14)
        glance = peak(breaths, .12, .06, .11)
        result.append((*cue, min(1., brow), glance, min(1., left), min(1., right), inhale))
    return result


def express(t, cue, delta):
    from ptbr_motion import express as face
    pitch, yaw, roll = face(t, cue[:10], delta)
    brow, glance, left, right, inhale = cue[10:]
    blink = cue[4]
    # Short brow lift and gaze shifts lead the slower body. Keep lip targets intact.
    delta[0, 2, 1] -= .007*brow
    delta[0, 1, 1] += .0018*brow
    delta[0, (11, 15), 0] -= .0026*glance*(1-blink)
    delta[0, (11, 15), 1] += (.0018*glance-.0011*brow)*(1-blink)
    delta[0, (13, 16), 1] -= .001*cue[7]*(1-blink)
    return pitch-.62*inhale, yaw+.72*(right-left), roll+.84*(left-right)
