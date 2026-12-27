"""Kokoro token durations and coarticulated mouth targets on a 48 kHz clock."""
from importlib.metadata import version

KINDS = {"closed": 0., "teeth": .11, "open": .86, "mid": .56, "wide": .33,
         "round": .43, "narrow": .25, "other": .24, "pause": 0.}


def shape(symbol):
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


def articulate(poses, rows, lead):
    """Evaluate near the pose centre with 20 ms anticipation. Preserve short seals."""
    for i, pose in enumerate(poses):
        t = i*1600 + 800 + 960 - lead
        jaw = rounded = weight = seal = 0.
        for start,end,kind in rows:
            if start > t+2000:
                break
            distance = max(start-t,t-end,0)
            if distance >= 2000:
                continue
            w = (1-distance/2000)**2
            if kind == "closed":
                seal = max(seal,min(1.,max(0.,(1800-distance)/1000)))
            jaw += w*KINDS[kind]
            rounded += w*(kind in ("round","narrow"))
            weight += w
        if weight:
            blend = min(1.,weight*2)
            pose[1] = (1-seal)*((1-.72*blend)*pose[1]+.72*blend*jaw/weight)
            pose[2] = (1-seal)*blend*rounded/weight
    return poses
