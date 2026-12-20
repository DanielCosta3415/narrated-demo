"""Assemble local synthetic speech, slides and recordings, with an illustrated presenter."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import wave

import hybrid
import presenter
import studio
import voice_clone
from studio import local, load, save, require, digest, fields, count, asset


def take(root, scene, profile):
    name = scene["take"]
    require(type(name) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name), "Bad take")
    path = local(root/name)
    record = local(path/"voice.json")
    receipt = scene["take_sha256"]
    require(digest(record) == receipt, "Unexpected take manifest")
    info = load(record)
    text = voice_clone.script(scene["caption"])
    require(info["schema_version"] == 1 and info["synthetic_only"] is True
            and info["profile"] == profile and info["model_lock"] == digest(voice_clone.MODEL)
            and info["adapter_sha256"] == digest(voice_clone.__file__)
            and info["script_sha256"] == hashlib.sha256(text.encode()).hexdigest(),
            "Stale voice or text")
    file = asset(path, "narration.wav", (".wav",))
    require(digest(file) == info["audio_sha256"], "Audio changed")
    frames = count(info["frames"], 1440)
    with wave.open(str(file), "rb") as stream:
        require(stream.getparams()[:4] == (1, 2, 48000, frames*800), "Audio format")
        data = stream.readframes(frames*800)
    require(len(data) == frames*1600 and digest(file) == info["audio_sha256"], "Truncated take")
    require(digest(record) == receipt, "Receipt changed")
    return data, frames, receipt


def slower(data, percent, ffmpeg):
    """Change tempo on verified PCM only. Pad to the next 60 Hz frame."""
    require(type(percent) is int and 90 <= percent < 100 and ffmpeg is not None
            and 0 < len(data) <= 1440*1600 and len(data) % 1600 == 0, "Bad speech pace")
    result = subprocess.run([ffmpeg, "-v", "error", "-xerror", "-nostdin", "-f", "s16le",
                             "-ar", "48000", "-ac", "1", "-i", "pipe:0",
                             "-af", f"atempo={percent/100:.2f}", "-f", "s16le", "pipe:1"],
                            input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=60, check=True).stdout
    require(len(result) % 2 == 0 and len(result) >= len(data)
            and abs(len(result)-len(data)*100/percent) <= 9600, "Unexpected tempo duration")
    return result+bytes(-len(result) % 1600)


def assemble(plan, folder, *, document=None, pace=100, ffmpeg=None):
    # The PT-BR adapter has already pinned the exact plan bytes. Use the
    # same snapshot for voice selection, captions and portrait binding.
    doc = load(plan) if document is None else document
    fields(doc, ("schema_version", "profile", "scenes"))
    require(type(doc["schema_version"]) is int and doc["schema_version"] == 1
            and doc["profile"] in voice_clone.PROFILES and type(doc["scenes"]) is list
            and 1 <= len(doc["scenes"]) <= 12, "Unsupported show")
    scenes, takes, total = [], [], 0
    with wave.open(str(folder/"speech.wav"), "wb") as wav:
        wav.setparams((1, 2, 48000, 0, "NONE", ""))
        for i, s in enumerate(doc["scenes"]):
            fields(s, ("source", "take", "take_sha256", "caption"), ("start", "pause"))
            data, frames, receipt = take(plan.parent, s, doc["profile"])
            if pace != 100:
                data = slower(data, pace, ffmpeg)
                frames = len(data)//1600
            pause = count(s.get("pause", 15), 120, 0)
            total = count(total+frames+pause)
            path = asset(plan.parent, s["source"], (".mp4", ".png"))
            target = folder/f"visual-{i}{path.suffix}"
            shutil.copyfile(path, target)
            require(digest(target) == digest(path), "Changed visual")
            wav.writeframes(data+bytes(1600*pause))
            scenes.append(dict(source=target.name, frames=frames+pause,
                               start=count(s.get("start", 0), 36000, 0),
                               caption=s["caption"], caption_frames=[0, frames]))
            takes.append(receipt)
    save(folder/"project.json", dict(schema_version=2, audio="speech.wav", scenes=scenes))
    return takes


def build(plan, output, runtime):
    plan, output, runtime = map(local, (plan, output, runtime))
    require(not output.exists() and output.parent.is_dir()
            and not any((p/".git").exists() for p in output.parents), "Choose a new private folder")
    studio.tools(runtime)
    signature = digest(plan)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".show-") as temp:
        stage = Path(temp)/"show"
        stage.mkdir()
        project = stage/"project.json"
        takes = assemble(plan, stage)
        studio.build(project, stage/"studio", runtime)
        presenter.render(stage/"speech.wav", stage/"host", runtime)
        hybrid.build(project, stage/"studio", digest(stage/"studio/manifest.json"),
                     stage/"host", stage/"delivery", runtime)
        require(digest(plan) == signature and not output.exists(), "Changed project or destination")
        save(stage/"show.json", {"schema_version": 1, "plan_sha256": signature,
             "takes": takes, "delivery": digest(stage/"delivery/manifest.json"),
             "adapter": digest(__file__)})
        stage.rename(output)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan")
    ap.add_argument("output")
    ap.add_argument("--runtime", required=True)
    try:
        build(**vars(ap.parse_args()))
    except (ValueError, OSError, TypeError, EOFError, KeyError, wave.Error, subprocess.SubprocessError) as exc:
        print(f"Show failed ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
