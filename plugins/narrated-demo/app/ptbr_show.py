"""Build a private PT-BR show from approved synthetic Dora or Alex takes."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import time
import wave

import hybrid
import host_profiles
import neural_face as face
import ptbr_motion as motion
import studio
import visemes
import voice_show
from studio import digest, load, local, require, save


def analyze(project, phones):
    import numpy as np
    doc = load(project)
    audio = local(project.parent/"speech.wav")
    with wave.open(str(audio)) as f:
        samples = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")
    tracks = []
    offset = 0
    for scene in doc["scenes"]:
        size = scene["caption_frames"][1]*800
        start = offset*800
        take = samples[start:start+size]
        require(len(take) == size and size >= 12000, "Invalid take length")
        duration = round(size/48)
        peaks = visemes.recognize(phones, take)
        events, questions = motion.align(scene["caption"], peaks, duration)
        tracks.append(dict(start_frame=offset, duration_ms=duration, events=events,
                           questions=questions, peaks=peaks))
        offset += scene["frames"]
    require(len(samples) == offset*800, "Audio length mismatch")
    # Studio is 60 Hz. Pad only the final analysis window for an odd master.
    padded = np.pad(samples, (0, len(samples) % 1600))
    return tracks, motion.choreography(tracks, face.controls(padded), motion.intonation(padded)), offset


def read_track(path):
    require(path.is_file() and path.stat().st_size <= 512*1024, "Oversized phonetic track")
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=studio.unique)


def verify_visuals(root, scenes, visuals):
    require(visuals and len(visuals) == len(scenes), "Pin each visual in scene order")
    for scene, checksum in zip(scenes, visuals, strict=True):
        require(digest(studio.asset(root, scene["source"], (".mp4", ".png"))) == checksum,
                "Unapproved visual")


def build(plan, expected, models, phones, portrait, output, runtime, device, visuals=None,
          gestures=False, cadence=False, dialogue=False, replies=False, posture=False, smooth=False,
          recovery=False, emphasis=False, phrasing=False, pace=100, narrative=False):
    require(type(pace) is int and 90 <= pace <= 100, "Expected speech pace from 90 to 100")
    modes = gestures, cadence, dialogue, replies
    require(all(type(x) is bool for x in (*modes, posture, smooth, recovery, emphasis, phrasing, narrative))
            and sum(modes) <= 1,
            "Choose only one direction mode")
    phrasing = phrasing or narrative
    emphasis = emphasis or phrasing
    recovery = recovery or emphasis
    require(not recovery or not (gestures or dialogue or replies), "Recovery requires cadence")
    smooth = smooth or recovery
    posture = posture or smooth
    if posture and not any(modes):
        cadence = True
        modes = gestures, cadence, dialogue, replies
    started = time.monotonic()
    plan, models, phones, output = map(local, (plan, models, phones, output))
    require(not output.exists() and output.parent.is_dir() and
            not any((p/".git").exists() for p in output.parents), "New private destination required")
    require(type(device) is int and 0 <= device <= 15, "Invalid adapter")
    require(plan.is_file() and plan.stat().st_size <= 65536, "Invalid plan")
    raw = plan.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, "Unapproved plan")
    doc = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=studio.unique)
    studio.fields(doc, ("schema_version", "profile", "scenes"))
    profile = host_profiles.select(doc["profile"])
    verify_visuals(plan.parent, doc["scenes"], visuals)
    for scene in doc["scenes"]:
        motion.lexicon(scene["caption"])
    photo = face.checked(portrait, profile.portrait, 3_000_000)
    tools = studio.tools(runtime)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".ptbr-") as temp:
        stage = Path(temp)/"show"
        stage.mkdir()
        tempo = dict(pace=pace, ffmpeg=tools["ffmpeg"]) if pace != 100 else {}
        takes = voice_show.assemble(plan, stage, document=doc, **tempo)
        require(digest(plan) == expected and takes == [s["take_sha256"] for s in doc["scenes"]],
                "Changed voice plan")
        project, source, host = stage/"project.json", stage/"studio", stage/"host"
        verify_visuals(stage, load(project)["scenes"], visuals)
        host.mkdir()
        audio = digest(stage/"speech.wav")
        require(shutil.disk_usage(stage).free > (stage/"speech.wav").stat().st_size*246
                + 300*1024**2, "Insufficient disk space")
        tracks, cues, frames = analyze(project, phones)
        record = dict(schema_version=1, audio_sha256=audio, plan_sha256=expected,
                      timebase=60, tracks=tracks)
        (host/"phones.json").write_text(json.dumps(record, ensure_ascii=False, separators=(",", ":")),
                                        encoding="utf8")
        require(read_track(host/"phones.json") == record, "Invalid track")
        studio.build(project, source, runtime)
        signature = digest(source/"manifest.json")
        manifest = load(source/"manifest.json")
        require(manifest["assets"][manifest["audio_asset"]]["sha256"] == audio, "Wrong master")
        driver, volume = motion.express, None
        if any(modes):
            import upper_body
            direction = upper_body
            if cadence or dialogue or replies:
                import cadence as rhythm
                direction = rhythm
            if dialogue or replies:
                import dialogue as conversation
                direction = conversation
            if replies:
                import replies as direction
                cues = direction.schedule(tracks, cues, [s["caption"] for s in doc["scenes"]])
            else:
                cues = direction.schedule(tracks, cues)
            driver, volume = direction.express, upper_body.volume
        if posture:
            import posture as stance
            cues = stance.schedule(tracks, cues)
            driver, volume = stance.wrap(driver), stance.volume
        if recovery:
            import pause_motion
            cues, driver = pause_motion.prepare(tracks, cues, driver)
        if emphasis:
            import speech_focus
            cues, driver = speech_focus.prepare(tracks, cues, driver)
        if phrasing:
            import phrasing as phrases
            cues, driver = phrases.prepare(tracks, [s["caption"] for s in doc["scenes"]], cues, driver)
        if narrative:
            import narrative as story
            cues, driver = story.prepare(tracks, cues, driver)
        if smooth:
            import continuity
            cues, driver = continuity.prepare(cues, driver)
        video = face.encode(host, tools, models, photo, cues, device, driver, volume)
        info = dict(schema_version=1, kind=profile.kind, motion="script_ctc_ptbr_v2",
                    audio_sha256=audio, portrait_sha256=profile.portrait, video_sha256=digest(video),
                    phone_model=visemes.GRAPH, vocabulary=visemes.VOCAB, models=face.MODELS,
                    renderer_sha256=digest(face.__file__), driver_sha256=digest(motion.__file__),
                    recognizer_sha256=digest(visemes.__file__), phones_sha256=digest(host/"phones.json"),
                    plan_sha256=expected, takes=takes, visuals=visuals, adapter_sha256=digest(__file__),
                    width=512, height=512, fps=30, frames=len(cues), sample_rate=48000,
                    audio_samples=frames*800, phonetic_lipsync=True, device=device,
                    elapsed_seconds=round(time.monotonic()-started, 2))
        if any(modes):
            info.update(motion="ptbr_cadence_v1" if cadence else "ptbr_shoulders_v1",
                        body_sha256=digest(upper_body.__file__))
            if cadence or dialogue or replies:
                info.update(cadence_sha256=digest(rhythm.__file__))
            if dialogue or replies:
                info.update(motion="ptbr_dialogue_v1", dialogue_sha256=digest(conversation.__file__))
            if replies:
                info.update(motion="ptbr_replies_v1", replies_sha256=digest(direction.__file__))
        if posture:
            info.update(posture="phrase_lean_v1", posture_sha256=digest(stance.__file__))
        if smooth:
            info.update(continuity="centered_v1", continuity_sha256=digest(continuity.__file__))
        if recovery:
            info.update(recovery="quiet_return_v1", recovery_sha256=digest(pause_motion.__file__))
        if emphasis:
            info.update(emphasis="speech_focus_v1", emphasis_sha256=digest(speech_focus.__file__))
        if phrasing:
            info.update(phrasing="sentence_release_v1", phrasing_sha256=digest(phrases.__file__))
        if narrative:
            info.update(narrative="scene_lead_v1", narrative_sha256=digest(story.__file__))
        if pace != 100:
            info.update(pace_percent=pace, tempo_sha256=digest(voice_show.__file__),
                        ffmpeg_sha256=digest(tools["ffmpeg"]))
        save(host/"presenter.json", info)
        studio.verify(project, source, runtime, signature)
        require(read_track(host/"phones.json") == record and digest(stage/"speech.wav") == audio
                and len(cues) == (frames+1)//2, "Stale alignment")
        hybrid._compose(source, manifest, signature, host, stage/"delivery", runtime, frames,
                        digest(host/"presenter.json"), info, True)
        require(digest(plan) == expected and not output.exists(), "Changed plan or destination")
        save(stage/"show.json", dict(schema_version=1, plan_sha256=expected,
             delivery=digest(stage/"delivery/manifest.json"), elapsed_s=round(time.monotonic()-started, 2)))
        stage.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "expected", "models", "phones", "portrait", "output"):
        parser.add_argument(name)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--device", required=True, type=int)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--gestures", action="store_true", help="Shoulder and brow accents")
    modes.add_argument("--cadence", action="store_true", help="Phrase and pitch driven accents")
    modes.add_argument("--dialogue", action="store_true", help="Question and response accents")
    modes.add_argument("--replies", action="store_true", help="Isolated sim and não responses")
    parser.add_argument("--posture", action="store_true", help="Add phrase shifts (defaults to cadence)")
    parser.add_argument("--smooth", action="store_true", help="Smooth pose and brows (includes posture)")
    parser.add_argument("--recovery", action="store_true", help="Coordinate quiet pauses (smooth cadence)")
    parser.add_argument("--emphasis", action="store_true", help="Follow voiced accents (includes recovery)")
    parser.add_argument("--phrasing", action="store_true", help="Round releases and settle sentences (includes emphasis)")
    parser.add_argument("--narrative", action="store_true", help="Lead scene changes and ease lip peaks (includes phrasing)")
    parser.add_argument("--pace", type=int, default=100, help="Speech tempo in percent (90–100)")
    parser.add_argument("--visuals", nargs="+", required=True, help="One trusted SHA-256 per scene")
    build(**vars(parser.parse_args()))
