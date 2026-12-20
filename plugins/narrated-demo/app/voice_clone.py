"""Experimental offline Qwen3-TTS adapter. Only two exact synthetic fixtures are eligible."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import wave

from studio import digest, load, local, require, save, tools, run

PROFILES = {
    "Dora": "2e7576f0d3d2ce7a549b3dac5f73aa2df9a7b87ab5236e5e385d6cde9f6c1195",
    "Alex": "6bc46794f45cc28ac167fe480cf5f2864997cc6dc37864588d46c7d5916cc790"
}
MODEL = Path(__file__).with_name("voice_model.json")
DEADLINE = 480


def reference(path, profile):
    source = local(path)
    require(profile in PROFILES and source.is_file() and source.stat().st_size <= 1_500_000,
            "Unsupported reference")
    data = source.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PROFILES[profile], "Only synthetic fixtures")
    with wave.open(io.BytesIO(data), "rb") as wav:
        require(wav.getparams()[:3] == (1, 2, 48000), "PCM required")
        return wav.readframes(48000*48//10)


def verify_model(root):
    lock = load(MODEL)
    require(root.is_dir() and all(not p.is_symlink() and not p.is_junction()
                                 for p in root.iterdir()), "Invalid directory")
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    require(files == set(lock["sha256"]), "Incomplete or extra model files")
    for name, checksum in lock["sha256"].items():
        require(digest(local(root/name)) == checksum, "Unexpected model")
    return lock


def script(text):
    require(type(text) is str and text.isprintable() and 1 <= len(text) <= 160
            and text.strip() and not any(c in text for c in "<>{}"), "Short plain text required")
    return text


def infer(profile, source, directory):
    # No file names, URLs or user-defined model loaders are passed as audio.
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    from importlib.metadata import version
    text = script(sys.stdin.read(1024))
    pcm = reference(source, profile)
    model_dir = local(directory)
    lock = verify_model(model_dir)
    torch.set_num_threads(4)
    torch.manual_seed(42)
    model = Qwen3TTSModel.from_pretrained(str(model_dir), device_map="cpu", dtype=torch.float32,
                                         local_files_only=True, attn_implementation="eager")
    wavs, rate = model.generate_voice_clone(
        text=text, language="Portuguese",
        ref_audio=(np.frombuffer(pcm, dtype="<i2").astype(np.float32)/32768, 48000),
        ref_text=f"Olá, o meu nome é {profile} e neste vídeo irei demonstrar um pedido fictício.",
        x_vector_only_mode=False, max_new_tokens=300, non_streaming_mode=True)
    audio, = wavs
    require(rate == 24000 and audio.ndim == 1 and rate//4 < len(audio) <= 24*rate
            and np.isfinite(audio).all() and np.max(np.abs(audio)) > .005, "Bad synthesis")
    sf.write("native.wav", audio, rate, subtype="FLOAT")
    save(Path("provider.json"), {"schema_version": 1, "model": lock["model"],
        "revision": lock["revision"], "model_lock": digest(MODEL),
        "versions": {p: version(p) for p in ("qwen-tts", "torch", "transformers", "soundfile")},
        "profile": profile, "synthetic_only": True, "language": "Portuguese",
        "device": "cpu", "seed": 42, "native_rate": rate, "native_samples": len(audio),
        "script_sha256": hashlib.sha256(text.encode()).hexdigest(), "native_sha256": digest("native.wav")})


def build(args):
    target = local(args.output)
    require(target.parent.is_dir() and not target.exists(), "Choose a new output")
    require(not any((p/".git").exists() for p in target.parents), "Choose a private folder outside Git")
    reference(args.reference, args.profile)
    text = script(sys.stdin.read(1024).removesuffix("\n"))
    ffmpeg = tools(args.runtime)["ffmpeg"]
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=".tts-", dir=target.parent) as work:
        root = Path(work)
        env = dict(os.environ, HF_HOME=str(root/"hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   HF_HUB_DISABLE_TELEMETRY="1", PYTHONUTF8="1", OMP_NUM_THREADS="4", MKL_NUM_THREADS="4",
                   NUMBA_CACHE_DIR=str(root/"jit"), TOKENIZERS_PARALLELISM="false")
        # Run inference in a bounded child. Only the parent's reviewed, local arguments are forwarded.
        launcher = ("import sys;sys.path.insert(0,sys.argv[1]);"
                    "from voice_clone import infer;infer(*sys.argv[2:])")
        subprocess.run([sys.executable, "-B", "-P", "-c", launcher, str(Path(__file__).resolve().parent),
                        args.profile, str(local(args.reference)), str(local(args.model))], cwd=root, env=env,
                       input=text.encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       check=True, timeout=DEADLINE)
        info = load(root/"provider.json")
        frames = (info["native_samples"]+399)//400
        ready = root/"ready"
        ready.mkdir()
        audio = ready/"narration.wav"
        run(ffmpeg, "-nostdin", "-n", "-i", root/"native.wav", "-af",
            f"loudnorm=I=-16:TP=-1.7:LRA=11,aresample=48000,apad=whole_len={frames*800}",
            "-ac", "1", "-c:a", "pcm_s16le", audio)
        with wave.open(str(audio), "rb") as wav:
            require(wav.getparams()[:4] == (1, 2, 48000, frames*800), "Unexpected audio duration")
        info.update(frames=frames, sample_rate=48000, padding_samples=frames*800-info["native_samples"]*2,
                    elapsed_s=round(time.monotonic()-start, 2), audio_sha256=digest(audio),
                    adapter_sha256=digest(__file__), identity_quality="not_verified")
        save(ready/"voice.json", info)
        require(not target.exists(), "Destination exists")
        ready.rename(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    for key in ("reference", "model", "output"):
        parser.add_argument(key)
    parser.add_argument("--runtime", required=True)
    options = parser.parse_args()
    try:
        build(options)
    except (OSError, ValueError, TypeError, KeyError, wave.Error, subprocess.SubprocessError) as exc:
        print(f"Voice unavailable ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
