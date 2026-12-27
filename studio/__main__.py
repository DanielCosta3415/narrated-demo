"""Local experimental Studio. Run from checkout using python -m studio."""
import argparse
import importlib.util
import json
import math
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import sys
import tempfile
import time
import wave

from .runner import run
from . import synthetic, original

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/narrated-demo/skills/narrated-demo/scripts"
sys.path.insert(0, str(SCRIPTS))
# Load a private instance so the bounded runner never changes the original CLI.
spec = importlib.util.spec_from_file_location("studio_pipeline", SCRIPTS / "pipeline.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
p.execute = lambda args, cwd=None: run(args, cwd=cwd)
FPS = 60
SAMPLES = 800


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "Duplicate field")
    return dict(pairs)


def label(value, limit):
    return (type(value) is str and value.strip() and value.isprintable()
            and len(value) <= limit and not set(value) & set("<>"))


def asset(root, name, extension):
    require(type(name) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,72}\." + extension, name)
            and not PureWindowsPath(name).is_reserved(), "Unsafe source name")
    path = root / name
    require(not path.is_symlink() and not path.is_junction() and path.resolve().parent == root
            and path.is_file() and 0 < path.stat().st_size <= 256 * 1024**2, "Unsafe source")
    return path


def project(file):
    require(file.stat().st_size <= 65536, "Project too large")
    doc = json.loads(file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(type(doc) is dict and set(doc) - {"presenter_engine"} == {"schema_version", "voice", "scenes"}
            and doc.get("presenter_engine", "relief") in ("relief", "liveportrait")
            and type(doc["schema_version"]) is int and doc["schema_version"] == 3
            and doc["voice"] in ("Dora", "Alex", "QwenLab", "QwenClone"), "Unsupported project or voice")
    scenes = doc["scenes"]
    require(type(scenes) is list and 1 <= len(scenes) <= 24, "Invalid scene count")
    ids = set()
    for s in scenes:
        require(type(s) is dict and s.get("kind") in ("slide", "video", "image"), "Unsupported kind")
        kind = s["kind"]
        extra = {"slide": {"title", "body"}, "image": {"source"}, "video": {"source", "in_frame"}}[kind]
        require(set(s) - {"fade", "overlay", "presenter"} == {"id", "kind", "text", "frames"} | extra, "Invalid fields")
        key = s["id"]
        require(type(key) is str and re.fullmatch("[a-z][a-z0-9_-]{0,39}", key)
                and key not in ids, "Invalid or duplicate scene id")
        ids.add(key)
        require(label(s["text"], 240), "Invalid narration")
        require(type(s["frames"]) is int and 30 <= s["frames"] <= 3600
                and type(s.get("fade", 0)) is int and 0 <= s.get("fade", 0) <= min(30, s["frames"]//2),
                "Invalid duration or fade")
        if "presenter" in s:
            require("overlay" not in s and s["presenter"] in
                    ("top-left", "top-right", "bottom-left", "bottom-right", "panel"), "Invalid presenter")
            require(s["presenter"] != "panel" or kind == "slide", "Panel requires slide")
        if "overlay" in s:
            layer = s["overlay"]
            require(type(layer) is dict and set(layer) == {"source", "corner", "in_frame"}
                    and layer["corner"] in ("top-left", "top-right", "bottom-left", "bottom-right")
                    and type(layer["in_frame"]) is int and 0 <= layer["in_frame"] <= 36000,
                    "Invalid overlay")
            asset(file.parent, layer["source"], "mp4")
        if kind == "slide":
            require(label(s["title"], 64) and label(s["body"], 160), "Invalid slide")
        else:
            asset(file.parent, s["source"], "png" if kind == "image" else "mp4")
            if kind == "video":
                require(type(s["in_frame"]) is int and 0 <= s["in_frame"] <= 36000, "Invalid cut")
    require(sum(s["frames"] for s in scenes) <= 18000, "Project over five minutes")
    return doc


def prepare(scenes, root, work):
    from .slides import draw_slide
    prepared = []
    for i, s in enumerate(scenes, 1):
        kind = s["kind"]
        ext = "mp4" if kind == "video" else "png"
        path = work / f"source{i}.{ext}"
        if kind == "slide":
            draw_slide(s["title"], s["body"], i, len(scenes), path, s.get("presenter") == "panel")
        else:
            original = asset(root, s["source"], ext)
            shutil.copyfile(original, path)
            require(p.digest(original) == p.digest(path), "Source changed")
        entry = dict(s, path=path, sha256=p.digest(path))
        if "overlay" in s:
            layer = s["overlay"]
            original = asset(root, layer["source"], "mp4")
            clip = work / f"overlay{i}.mp4"
            shutil.copyfile(original, clip)
            require(p.digest(original) == p.digest(clip), "Overlay changed")
            entry["overlay"] = dict(path=clip, in_frame=layer["in_frame"], corner=layer["corner"])
        prepared.append(entry)
    return prepared


def length(scene, samples):
    minimum = math.ceil(samples / SAMPLES) + 12
    require(scene["kind"] != "video" or minimum <= scene["frames"],
            "Narration too long for cut " + scene["id"])
    return max(scene["frames"], minimum)


def narrate(c, scenes, work, vector=None, cloned=None, *, timed=False):
    speak = None
    profile = p.profile(c) if vector is None and cloned is None else None
    if profile is not None:
        original.validate_profile(c["voice"], profile)
        if timed:
            from .visemes import synthesize
            speak = synthesize(p,c,profile)
    cursor, speech, cuts = 0, [], []
    with wave.open(str(work / "master.wav"), "wb") as track:
        track.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        for i, scene in enumerate(scenes):
            if cloned is not None:
                audio = dict(audio=cloned[i], sha256=p.digest(cloned[i]))
            elif vector is None:
                audio = speak(scene["text"],work) if speak else p.synthesize(c, profile, scene["text"], work)
            else:
                clip = work/"approved.wav"
                clip.write_bytes(vector)
                audio = dict(audio=clip, sha256=synthetic.DIGEST)
            wav = work / f"voice{i}.wav"
            run([c["ffmpeg"], "-v", "error", "-i", audio["audio"], "-ac", "1",
                 "-ar", "48000", "-c:a", "pcm_s16le", wav])
            with wave.open(str(wav)) as src:
                n = src.getnframes()
                pcm = src.readframes(n)
            require(n > 0 and len(pcm) == 2*n, "Invalid speech")
            frames = scene["frames"] = length(scene, n)
            require(cursor + frames <= 18000, "Resolved duration over five minutes")
            track.writeframes(bytes(2*6*SAMPLES) + pcm + bytes(2*((frames-6)*SAMPLES-n)))
            start = (cursor+6)*SAMPLES
            speech.append(dict(id=scene["id"], text=scene["text"], start=start/48000,
                               end=(start+n)/48000, start_sample=start, samples=n,
                               sha256=audio["sha256"]))
            cuts.append(dict(id=scene["id"], start_frame=cursor, end_frame=cursor+frames,
                             source_sha256=scene["sha256"], in_frame=scene.get("in_frame", 0)))
            if speak and "presenter" in scene:
                cuts[-1]["visemes"] = audio["visemes"]
            if "overlay" in scene:
                layer = scene["overlay"]
                cuts[-1]["overlay"] = dict(source_sha256=p.digest(layer["path"]),
                                           in_frame=layer["in_frame"], corner=layer["corner"])
            cursor += frames
    for vtt in (True, False):
        buf = ["WEBVTT\n\n"] if vtt else []
        for i, u in enumerate(speech, 1):
            buf.append(f"{i}\n{p.stamp(u['start'],vtt)} --> {p.stamp(u['end'],vtt)}\n{u['text']}\n\n")
        (work / ("captions.vtt" if vtt else "captions.srt")).write_text("".join(buf), encoding="utf8")
    return dict(schema_version=3, fps=60, sample_rate=48000, channels=1, parts=[],
                duration=cursor/FPS, frames=cursor, cuts=cuts, speech=speech, captions=speech)


def mux(c, work, target):
    track = work/"master.wav"
    if c["voice"] in ("QwenLab", "QwenClone"):
        # The approved fixture has transients that drive the limiter before reaching -16 LUFS.
        track = work/"compressed.wav"
        run([c["ffmpeg"], "-v", "error", "-i", work/"master.wav", "-af",
             synthetic.COMPRESSION, track])
    m = p.measure(c, track)
    filt = ("loudnorm=I=-16:TP=-1.5:LRA=11:linear=false"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    # Rebuild continuous timestamps from PCM counts after loudnorm resampling.
    filt += ",aresample=48000,asetpts=N/SR/TB"
    run([c["ffmpeg"], "-v", "error", "-i", work/"visual.mp4", "-i", track,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", filt, "-ar", "48000",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", target])


def speech_cache(folder, work=None):
    """Only ingest verified local Kokoro WAVs, never project-supplied cache paths."""
    folder = folder / "speech"
    require(folder.is_dir() and not folder.is_symlink() and not folder.is_junction(), "Unsafe cache")
    entries = list(folder.iterdir())
    require(0 < len(entries) <= 48, "Invalid cache size")
    files = {}
    for path in entries:
        require(re.fullmatch(r"[0-9a-f]{64}\.wav(?:\.cache\.json)?", path.name)
                and not path.is_symlink() and path.is_file()
                and path.stat().st_size <= (16777216 if path.suffix == ".wav" else 1024),
                "Unsafe cache file")
        files[path.name] = p.digest(path)
    for name in files:
        key = name[:64]
        require(key+".wav" in files and key+".wav.cache.json" in files
                and p.cached(folder/(key+".wav"), key), "Invalid speech cache")
    if work:
        audio = work/"audio"
        audio.mkdir()
        for name, digest in files.items():
            shutil.copyfile(folder/name, audio/name)
            require(p.digest(audio/name) == digest, "Cache changed")
    return files


def verify(folder):
    expected = {"project.json", "timeline.json", "qa.json", "captions.srt", "captions.vtt", "final.mp4"}
    receipt = p.read(folder / "receipt.json")
    if "speech" in receipt:
        require(receipt["speech"] == speech_cache(folder), "Changed speech cache")
    files = receipt["files"]
    require(type(files) is dict and set(files) == expected, "Incomplete receipt")
    for name in expected:
        path = folder / name
        require(not path.is_symlink() and path.is_file() and files[name] == p.digest(path),
                "Changed artifact " + name)
    doc = p.read(folder/"project.json")
    original.validate_receipt(receipt, doc)
    if doc["voice"] == "QwenClone":
        from .clone import verify_profile
        verify_profile(receipt, len(doc["scenes"]))
    elif doc["voice"] == "QwenLab":
        require(receipt.get("synthetic_only") is True and receipt.get("profile") == synthetic.PROFILE
                and receipt.get("probe_sha256") == synthetic.DIGEST
                and receipt.get("compression") == synthetic.COMPRESSION and "speech" not in receipt
                and len(doc["scenes"]) == 1 and doc["scenes"][0]["text"] == synthetic.TEXT,
                "Invalid synthetic receipt")
    qa, tl = p.read(folder/"qa.json"), p.read(folder/"timeline.json")
    if doc.get("presenter_engine") == "liveportrait":
        from .neural import verify_track
        verify_track(doc,tl)
    require(qa["timeline_sha256"] == p.signature(tl) and qa["sha256"] == files["final.mp4"]
            and qa["technical"]["status"] == "pass", "Inconsistent technical report")


def build(file, runtime, output, encoder, preview, reuse=None, keep_speech=False, probe=None,
          grant=None, voice_lab=None, avatar_runtime=None, torch_packages=None,
          lam_runtime=None, portrait_batch=None, estimate_visemes=False):
    start = time.monotonic()
    protected = any(x is not None for x in (grant, voice_lab, avatar_runtime, torch_packages))
    if protected:
        require(not keep_speech, "Protected jobs forbid speech cache")
        from .consent import local_job
        local_job(file, runtime, output, grant, voice_lab, avatar_runtime, reuse, probe)
    require(not output.exists() and output.parent.is_dir(), "Choose a new output directory")
    doc = project(file)
    vector = synthetic.approved_audio(doc, probe, reuse, keep_speech)
    cloning = doc["voice"] == "QwenClone"
    presenting = any("presenter" in s for s in doc["scenes"])
    neural = doc.get("presenter_engine") == "liveportrait"
    require(not estimate_visemes or (cloning and neural and lam_runtime is not None),
            "Estimated visemes require QwenClone, LivePortrait and LAM")
    require(portrait_batch is None or (neural and type(portrait_batch) is int
            and portrait_batch in (1,2,3)), "Invalid portrait batch")
    if lam_runtime is not None:
        from .consent import plain_local
        require(neural and doc["voice"] in ("Dora","Alex","QwenClone"), "LAM requires LivePortrait and Kokoro or QwenClone")
        plain_local(lam_runtime, directory=True)
        require(not lam_runtime.is_relative_to(file.parent) and not file.is_relative_to(lam_runtime),
                "Separate media from the LAM runtime")
    require(neural == bool(torch_packages) and (not neural or presenting), "Check neural provider options")
    if neural:
        from .consent import plain_local
        plain_local(torch_packages, directory=True)
        require(not torch_packages.is_relative_to(file.parent) and not file.is_relative_to(torch_packages),
                "Separate media from the PyTorch environment")
    require(cloning == bool(voice_lab) and presenting == bool(avatar_runtime), "Check provider options")
    require(not cloning or (not keep_speech and not reuse and len(doc["scenes"]) <= 24
                             and all(len(s["text"]) <= 160 for s in doc["scenes"])),
            "Clone requires short narration and no speech cache")

    def permission():
        if cloning or presenting or grant is not None:
            from .consent import authorize
            return authorize(file, grant, doc, cloning, presenting)
        return {}

    rights = permission()
    rt = p.read(runtime)
    c = {key: rt[key] for key in ("ffmpeg", "ffprobe", "model", "voices")}
    c.update(width=960 if preview else 1920, height=540 if preview else 1080, fps=FPS,
             lufs=-16, true_peak=-1, voice=doc["voice"], profile_overrides={}, lexicon={})
    if protected:
        from .consent import plain_local
        for name in ("ffmpeg", "ffprobe") if cloning and not estimate_visemes else ("ffmpeg", "ffprobe", "voices", "model"):
            trusted = Path(c[name])
            plain_local(trusted)
            require(not trusted.is_relative_to(file.parent), "Runtime inside project")
    p.require_tools(c, models=vector is None and (not cloning or estimate_visemes))
    from .visual import render_visual
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        work = Path(folder)
        dest = work/"result"
        dest.mkdir()
        scenes = prepare(doc["scenes"], file.parent, work)
        if "assets" in rights:
            for raw, staged in zip(doc["scenes"], scenes, strict=True):
                if "source" in raw:
                    require(staged["sha256"] == rights["assets"][raw["source"]], "Changed source")
                if "overlay" in raw:
                    require(p.digest(staged["overlay"]["path"]) == rights["assets"][raw["overlay"]["source"]],
                            "Changed overlay")
        if reuse:
            verify(reuse)
            require("speech" in p.read(reuse/"receipt.json"), "Speech not retained")
            speech_cache(reuse, work)
        cloned = None
        if cloning:
            from .clone import batches
            require(permission() == rights, "Permission changed")
            cloned, metrics = batches(voice_lab, rights["voice"], rights["transcript"],
                                       [s["text"] for s in scenes], work, lambda: permission() == rights)
            require(len(cloned) == len(scenes), "Incomplete narration")
        if neural and not cloning and vector is None:
            tl = narrate(c, scenes, work, timed=True)
        else:
            tl = narrate(c, scenes, work, vector, cloned)
        if estimate_visemes:
            from .estimated import apply
            apply(p, c, tl, scenes, work, lambda: permission() == rights)
        voice_done = time.monotonic()
        if presenting:
            require(permission() == rights, "Permission changed")
            if neural:
                from .neural import animate
                animate(c, scenes, tl, rights, avatar_runtime, work, encoder, torch_packages,
                        lam_runtime, portrait_batch, lambda: permission() == rights)
            else:
                from .portrait import animate
                animate(c, scenes, tl, rights, avatar_runtime, work, encoder)
        avatar_done = time.monotonic()
        tl["native"] = render_visual(c, scenes, work, encoder)
        final = dest/"final.mp4"
        mux(c, work, final)
        rendered = time.monotonic()
        qa = p.validate(c, final, tl, dest/"qa.json")
        tech = qa["technical"]
        require(tech["decoded_frames"] == tl["frames"], "Unexpected frame count")
        streams = tech["metadata"]["streams"]
        require([s["codec_name"] for s in streams] == ["h264", "aac"]
                and int(streams[1]["sample_rate"]) == 48000 and streams[1]["channels"] == 1,
                "Unexpected output streams")
        qa["output"] = tech["metadata"]["format"]["filename"] = final.name
        p.write(dest/"qa.json", qa)
        p.write(dest/"timeline.json", tl)
        p.write(dest/"project.json", doc)
        for name in ("captions.srt", "captions.vtt"):
            shutil.copyfile(work/name, dest/name)
        receipt = dict(encoder=encoder, preview=preview,
                       seconds=dict(preparation_voice=voice_done-start, avatar=avatar_done-voice_done, render=rendered-avatar_done,
                                    qa=time.monotonic()-rendered),
                       files={f.name:p.digest(f) for f in dest.iterdir()})
        if cloning:
            receipt.update(profile={"engine":"QwenClone", "metrics":metrics},
                           compression=synthetic.COMPRESSION)
        elif vector is None:
            receipt.update(profile=p.profile(c), model=p.digest(c["model"]), voices=p.digest(c["voices"]))
        else:
            receipt.update(profile=synthetic.PROFILE, synthetic_only=True, probe_sha256=synthetic.DIGEST,
                           compression=synthetic.COMPRESSION)
        if keep_speech:
            retained = dest/"speech"
            retained.mkdir()
            for row in tl["speech"]:
                key = p.signature(dict(profile=receipt["profile"], model=receipt["model"],
                                       voices=receipt["voices"], text=row["text"]))
                for suffix in (".wav", ".wav.cache.json"):
                    name = key + suffix
                    shutil.copyfile(work/"audio"/name, retained/name)
            receipt["speech"] = speech_cache(dest)
        p.write(dest/"receipt.json", receipt)
        require(not output.exists(), "Output already exists")
        verify(dest)
        require(permission() == rights, "Permission changed")
        dest.rename(output)
        return receipt


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--verify":
        verify(Path(sys.argv[2]))
        print("Receipt verified")
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--encoder", choices=["libx264", "h264_nvenc"], required=True)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--reuse", type=Path)
    parser.add_argument("--keep-speech", action="store_true")
    parser.add_argument("--synthetic-probe", type=Path)
    parser.add_argument("--grant", type=Path)
    parser.add_argument("--voice-lab", type=Path)
    parser.add_argument("--avatar-runtime", type=Path)
    parser.add_argument("--torch-packages", type=Path)
    parser.add_argument("--lam-runtime", type=Path)
    parser.add_argument("--estimate-visemes", action="store_true")
    parser.add_argument("--portrait-batch", type=int, choices=(1,2,3))
    args = parser.parse_args()
    for name in ("grant", "voice_lab", "avatar_runtime", "torch_packages", "lam_runtime", "runtime", "out"):
        value = getattr(args, name)
        if value is not None:
            setattr(args, name, Path(os.path.abspath(value)))
    receipt = build(Path(os.path.abspath(args.project)), args.runtime, args.out,
                    args.encoder, args.preview, args.reuse, args.keep_speech, args.synthetic_probe,
                    args.grant, args.voice_lab, args.avatar_runtime, args.torch_packages,
                    args.lam_runtime, args.portrait_batch, args.estimate_visemes)
    print(json.dumps(receipt["seconds"]))


if __name__ == "__main__":
    main()
