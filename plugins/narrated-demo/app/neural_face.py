"""Optional local Studio experiment. Fixed synthetic inputs, Ditto 3D neural renderer."""
import argparse
import io
import json
import hashlib
import math
from pathlib import Path
import shutil
import tempfile
import time
import wave

import studio
from studio import digest, local, require, save

PORTRAIT = "1f7b285f229debfa626144adf5193564ee66fb2a37a3d2f833a1f59fb5c0dfe1"
MASTER = "2f437eea299b73709c8a6bc2260956802733d26c804f6172b1b90207ead84a34"
MODELS = {
    "appearance_extractor": "9f5823888fc155209d69cf5b3ad69502c553eaa500d28f07fd39a340bc5b7eb6",
    "motion_extractor": "91bd0c05e9fa2cb4918d32cfe547db1d3f3fbbf79713ffbe207670f422e069a1",
    "stitch_network": "d3629a08268f1125d60c194e6dbd495126424e8de1112f2fc368170660dde043",
    "warp_network_opset20": "1d08e0b26c8826953d6fdb6bba4196bf6e514a3173e259a8ac06eae7becff099",
    "decoder_fp16": "a6bbd61ca614966a3cbb46dd6f2b8e81af804e5d2b199e314d37ee3f492c8092",
}


def checked(path, expected, limit):
    path = local(path)
    require(path.is_file() and 0 < path.stat().st_size <= limit, "Missing or oversized input")
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, "Unapproved input")
    return data


def controls(samples):
    import numpy as np
    blocks = samples.astype(np.float32).reshape(-1, 1600)
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    strength = np.clip((rms-100) / max(1, np.percentile(rms, 94)), 0, 1)**.72
    power = abs(np.fft.rfft(blocks * np.hanning(1600)))**2
    bright = power[:, 45:150].sum(axis=1) / (1 + power[:, 4:180].sum(axis=1))
    shape = np.clip(4*bright-.45, -1, 1)
    # Smooth coarticulation over adjacent 33 ms windows.
    def smooth(values):
        return np.convolve(np.pad(values, 1), [.19, .58, .23], mode="valid")
    return list(zip(smooth(strength), smooth(strength*shape)))


def rotation(pitch, yaw, roll):
    import numpy as np
    x, y, z = np.radians([pitch, yaw, roll])
    a, b, c = np.cos([x, y, z])
    u, v, w = np.sin([x, y, z])
    return np.array([[c*b, w*b, -v], [c*v*u-w*a, w*v*u+c*a, b*u],
                     [c*v*a+w*u, w*v*a-c*u, b*a]], dtype=np.float32)


def frames(models, portrait, cues, device, expression_driver=None, volume_driver=None):
    import numpy as np
    import onnxruntime as ort
    from PIL import Image
    require(ort.__version__ == "1.20.1", "Unsupported ONNX Runtime")
    options = ort.SessionOptions()
    options.enable_mem_pattern = False
    require("DmlExecutionProvider" in ort.get_available_providers(), "DirectML required")
    options.intra_op_num_threads = 5
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")

    def graph(key):
        data = checked(models/(key+".onnx"), MODELS[key], 200_000_000)
        session = ort.InferenceSession(data, options, providers=[
            ("DmlExecutionProvider", {"device_id": device}), "CPUExecutionProvider"])
        require(session.get_providers()[0] == "DmlExecutionProvider", "DirectML unavailable")
        session.disable_fallback()
        return session

    with Image.open(io.BytesIO(portrait)) as photo:
        rgb = photo.convert("RGB").resize((256, 256), Image.Resampling.LANCZOS)
        image = np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1)[None]/255
    features, = graph("appearance_extractor").run(None, {"image": image})
    p, y, r, shift, exp, scale, kp = graph("motion_extractor").run(
        ["pitch", "yaw", "roll", "t", "exp", "scale", "kp"], {"image": image})

    def angle(logits):
        weights = np.exp(logits.ravel()-logits.max())
        return np.average(np.arange(66)*3-97.5, weights=weights)

    pitch, yaw, roll = map(angle, (p, y, r))
    shift[:, 2] = 0
    base = kp.reshape(1, 21, 3)
    expression = exp.reshape(1, 21, 3)
    source = scale*(base @ rotation(pitch, yaw, roll)+expression)+shift
    stitch, warp, decode = map(graph, ("stitch_network", "warp_network_opset20", "decoder_fp16"))
    for i, cue in enumerate(cues):
        t = i/30
        delta = expression.copy()
        if expression_driver is not None:
            dp, dy, dr = expression_driver(t, cue, delta)
            pose = rotation(pitch+dp, yaw+dy, roll+dr)
        elif len(cue) == 5:
            import visemes
            dp, dy, dr = visemes.express(t, cue, delta)
            pose = rotation(pitch+dp, yaw+dy, roll+dr)
        else:
            opening, tone = cue
            blink = max(0, 1-abs((t+1.7+.25*math.sin(t)) % 3.8-1.9)/.105)
            delta[0, 19, 1] += .036*opening
            delta[0, 17, 1] -= .003*opening
            delta[0, (14, 20), 1] -= .004*tone
            delta[0, 17, 2] += .005*tone
            delta[0, (11, 15), 1] += .019*blink
            delta[0, (13, 16), 1] -= .006*blink
            pose = rotation(pitch+.85*math.sin(3*t)+.42*opening,
                            yaw+1.55*math.sin(1.7*t), roll+.65*math.sin(2*t))
        target = scale*(base @ pose+delta)+shift
        drive, = stitch.run(None, {"kp_source": source, "kp_driving": target})
        volume = features if volume_driver is None else volume_driver(features, cue)
        latent, = warp.run(None, {"feature_3d": volume, "kp_source": source, "kp_driving": drive})
        out, = decode.run(None, {"feature": latent})
        require(out.shape == (1, 3, 512, 512) and np.isfinite(out).all(), "Invalid frame")
        yield Image.fromarray(np.clip(out[0].transpose(1, 2, 0)*255, 0, 255).astype("uint8"))


def encode(stage, tools, models, photo, cues, device, driver=None, volume_driver=None):
    raw = stage/"frames.rgb"
    with raw.open("xb") as file:
        for i, frame in enumerate(frames(models, photo, cues, device, driver, volume_driver)):
            file.write(frame.tobytes())
            if i % 60 == 0:
                print(i, len(cues), flush=True)
    require(raw.stat().st_size == len(cues)*512*512*3, "Incomplete frames")
    video = stage/"presenter.mp4"
    studio.run(tools["ffmpeg"], "-nostdin", "-xerror", "-n", "-f", "rawvideo",
               "-pixel_format", "rgb24", "-video_size", "512x512", "-framerate", "30",
               "-i", raw, "-an", "-c:v", "libx264", "-threads", "4", "-crf", "15",
               "-pix_fmt", "yuv420p", "-metadata", "title=Synthetic AI presenter", video)
    raw.unlink()
    stream, = json.loads(studio.run(tools["ffprobe"], "-count_frames", "-show_streams",
                                    "-of", "json", video))["streams"]
    require(stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "30/1"
            and stream["width"] == stream["height"] == 512
            and int(stream["nb_read_frames"]) == len(cues), "Invalid encoded presenter")
    return video


def build(models, portrait, audio, output, runtime, device, phones=None):
    started = time.monotonic()
    output, models = local(output), local(models)
    require(not output.exists() and output.parent.is_dir(), "New destination required")
    require(type(device) is int and 0 <= device <= 15, "Invalid adapter")
    photo = checked(portrait, PORTRAIT, 3_000_000)
    speech = checked(audio, MASTER, 2_000_000)
    tools = studio.tools(runtime)
    import numpy as np
    with wave.open(io.BytesIO(speech)) as track:
        require(track.getparams()[:4] == (1, 2, 48000, 844800), "Invalid master")
        samples = np.frombuffer(track.readframes(844800), dtype="<i2")
        cues = controls(samples)
    require(shutil.disk_usage(output.parent).free > 640*1024**2, "Insufficient scratch space")
    stage = Path(tempfile.mkdtemp(prefix=".face-", dir=output.parent))
    try:
        motion = dict(motion="energy_spectrum", phonetic_lipsync=False)
        if phones is not None:
            import visemes
            events = visemes.timeline(visemes.recognize(local(phones), samples))
            cues = visemes.drive(events, cues)
            save(stage/"phones.json", dict(audio_sha256=MASTER, events=events))
            motion = dict(motion="ctc_visemes_v1", phonetic_lipsync=True,
                          phone_model=visemes.GRAPH, vocabulary=visemes.VOCAB,
                          driver_sha256=digest(visemes.__file__),
                          phones_sha256=digest(stage/"phones.json"))
        video = encode(stage, tools, models, photo, cues, device)
        save(stage/"presenter.json", {"schema_version": 1, "kind": "synthetic_ditto",
             "audio_sha256": MASTER, "portrait_sha256": PORTRAIT, "video_sha256": digest(video),
             "models": MODELS, "renderer_sha256": digest(__file__), "tools": studio.BINARY_HASHES,
             "width": 512, "height": 512, "fps": 30, "frames": len(cues),
             "sample_rate": 48000, "audio_samples": 844800, **motion,
             "runtime": "ort-directml-1.20.1", "device": device,
             "elapsed_seconds": round(time.monotonic()-started, 2)})
        require(not output.exists(), "Destination exists")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("models", "portrait", "audio", "output"):
        parser.add_argument(name)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--device", required=True, type=int)
    parser.add_argument("--phones", help="Local pinned Wav2Vec2 graph and vocabulary")
    build(**vars(parser.parse_args()))
