"""Kokoro token durations and coarticulated mouth targets on a 48 kHz clock."""
from importlib.metadata import version

KINDS = {"closed": 0., "teeth": .11, "open": .86, "mid": .56, "wide": .33,
         "round": .43, "narrow": .25, "other": .24, "pause": 0.}


def shape(symbol):
    # A nasal vowel may arrive as one IPA token or as vowel + combining mark.
    symbol = symbol.strip("ˈˌː̃")
    if len(symbol) != 1:
        return "other"
    for group, chars in (("closed","pbm"), ("teeth","fv"), ("open","aɑɐæ"),
                         ("mid","ɛəɜ"), ("wide","eiɪj"), ("round","oɔ"),
                         ("narrow","uʊw"), ("pause"," .,!?;:…—")):
        if symbol in chars:
            return group
    return "other"


def timings(tokens, samples):
    rows = []
    for token in tokens:
        symbol = token.phoneme
        start, end = round(token.start*48000), round(token.end*48000)
        if symbol in ("ˈ","ˌ","ː","̃"):
            continue
        if not isinstance(symbol,str) or not symbol or not 0 <= start < end <= samples:
            raise ValueError("Invalid Kokoro timing")
        rows.append([start,end,shape(symbol)])
    validate(rows,samples)
    return rows


def validate(rows, samples):
    if type(rows) is not list or not rows or len(rows)>2048:
        raise ValueError("Missing or excessive Kokoro timings")
    last = 0
    for start,end,kind in rows:
        if (type(start) is not int or type(end) is not int or
                not last <= start < end <= samples or kind not in KINDS):
            raise ValueError("Invalid viseme sequence")
        last = end


def synthesize(p,c,profile):
    import native_runtime
    native_runtime.prepare()
    import soundfile as sf
    from kokoro_onnx import Kokoro
    if version("kokoro-onnx") != profile["engine_version"] or c["lexicon"]:
        raise ValueError("Unsupported timed synthesis configuration")
    engine = Kokoro(c["model"],c["voices"])
    model, voices = p.digest(c["model"]), p.digest(c["voices"])
    cache = {}

    def speak(text, work):
        if text not in cache:
            audio, rate, tokens = engine.create_timed(
                text,profile["speaker"],speed=profile["speed"],lang=profile["lang"],
                trim=profile["trim"],sentence_pause=profile["sentence_pause"],
                clause_pause=profile["clause_pause"])
            if rate != 24000:
                raise ValueError("Unexpected Kokoro sample rate")
            rows = timings(tokens,len(audio)*2)
            sig = p.signature(dict(profile=profile,model=model,voices=voices,text=text))
            target = work/"audio"/(sig+".wav")
            target.parent.mkdir(exist_ok=True)
            sf.write(target,audio,rate,subtype="FLOAT")
            p.mark(target,sig)
            cache[text] = dict(audio=target,sha256=p.digest(target),visemes=rows)
        return cache[text]
    return speak


def articulate(poses, rows, lead, *, limits=None):
    """Evaluate at pose centre + 20 ms. Keep post-LAM limits on a separate track."""
    first = 0
    for i, pose in enumerate(poses):
        t = i*1600 + 800 + 960 - lead
        jaw = rounded = weight = seal = 0.
        jaw_limit = round_limit = 1.
        while first < len(rows) and rows[first][1] <= t-2000:
            first += 1
        for j in range(first,len(rows)):
            start,end,kind = rows[j]
            if start >= t+2000:
                break
            # Prepare /o ɔ u/ up to 75 ms ahead, through a neutral consonant
            # only. Do not spread a rounded target across pauses or contacts.
            if (kind == "other" and start <= t < end and j+1 < len(rows)
                    and rows[j+1][0] == end and rows[j+1][2] in ("round","narrow")):
                rounded += .23 * max(0.,1-(end-t)/3600)**2
            distance = max(start-t,t-end,0)
            if distance >= 2000:
                continue
            w = (1-distance/2000)**2
            if kind == "closed":
                seal = max(seal,min(1.,max(0.,(1800-distance)/1000)))
            elif kind == "teeth" and distance <= 800:
                # /f v/ need a small aperture even beside an open vowel.
                jaw_limit,round_limit = min(jaw_limit,.16),min(round_limit,.10)
            elif kind == "pause" and start+1600 <= t <= end-1600:
                jaw_limit = round_limit = 0.
            jaw += w*KINDS[kind]
            rounded += w*(kind in ("round","narrow"))
            weight += w
        if weight:
            blend = min(1.,weight*2)
            pose[1] = min(jaw_limit,(1-seal)*((1-.72*blend)*pose[1]+.72*blend*jaw/weight))
            pose[2] = min(round_limit,(1-seal)*blend*rounded/weight)
        if limits is not None:
            limits.append((jaw_limit,round_limit))
    return poses
