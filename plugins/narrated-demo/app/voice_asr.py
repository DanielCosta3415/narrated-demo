"""Private local Whisper draft, short mono Studio masters only. Never replaces captions."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

from studio import digest, local, load, require, save

LOCK = Path(__file__).with_name("voice_asr_model.json")


def check_wav(path):
    require(path.is_file() and path.stat().st_size < 3_000_000, "Expected short private WAV")
    with wave.open(str(path), "rb") as f:
        require(f.getparams()[:3] == (1, 2, 48000) and 0 < f.getnframes() <= 48000*29,
                "Expected PCM16 mono 48kHz up to 29 seconds")
        data = f.readframes(f.getnframes())
        require(len(data) == f.getnframes()*2, "Truncated WAV")
        return data


def segments(offsets, duration_ms):
    result = []
    for item in offsets:
        start, end = item["timestamp"]
        first, last = round(start*1000), round(end*1000)
        require(first >= (result[-1]["end_ms"] if result else 0)
                and first < last and first < duration_ms and last <= duration_ms+500,
                "Unusable timestamp")
        text = item["text"].strip()
        require(text.isprintable() and text, "Unusable segment")
        result.append({"start_ms": first, "end_ms": min(last, duration_ms), "text": text})
    require(result, "No transcript")
    return result


def worker(source, model):
    import numpy as np
    import torch
    from scipy.signal import resample_poly
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    torch.set_num_threads(4)
    audio = check_wav(local(source))
    signal = resample_poly(np.frombuffer(audio, dtype="<i2").astype("float32")/32768, 1, 3)
    root = local(model)
    lock = load(LOCK)
    require({p.name for p in root.iterdir()} == set(lock["sha256"]), "Unexpected model files")
    for name, value in lock["sha256"].items():
        require(digest(local(root/name)) == value, "Model integrity")
    processor = WhisperProcessor.from_pretrained(str(root), local_files_only=True)
    engine = WhisperForConditionalGeneration.from_pretrained(str(root), local_files_only=True,
                                                              use_safetensors=True).eval()
    batch = processor(signal, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
    with torch.inference_mode():
        tokens = engine.generate(**batch, language="pt", task="transcribe",
                                 return_timestamps=True, max_new_tokens=240)
    decoded = processor.tokenizer.decode(tokens[0].tolist(), skip_special_tokens=True, output_offsets=True)
    duration = round(len(audio)/96)
    save(Path("draft.json"), {"schema_version": 1, "status": "review_required",
         "model": lock["model"], "revision": lock["revision"], "duration_ms": duration,
         "language": "pt", "segments": segments(decoded["offsets"], duration)})


def transcribe(source, model, output):
    source, model, output = map(local, (source, model, output))
    require(not output.exists() and output.parent.is_dir()
            and not any((p/".git").exists() for p in output.parents), "New private output required")
    check_wav(source)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".asr-") as temp:
        folder = Path(temp)
        checksum = digest(source)
        shutil.copyfile(source, folder/"input.wav")
        require(digest(folder/"input.wav") == checksum, "Input changed")
        env = dict(os.environ, HF_HOME=str(folder/"hf"), HF_HUB_OFFLINE="1",
                   HF_HUB_DISABLE_TELEMETRY="1", TRANSFORMERS_OFFLINE="1",
                   OMP_NUM_THREADS="4", NUMBA_CACHE_DIR=str(folder/"jit"))
        code = ("import sys;sys.path.insert(0,sys.argv[1]);"
                "from voice_asr import worker;worker('input.wav',sys.argv[2])")
        subprocess.run([sys.executable, "-B", "-P", "-c", code, Path(__file__).resolve().parent, model],
                       cwd=folder, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       stdin=subprocess.DEVNULL, timeout=180, check=True)
        require(checksum == digest(source) and not output.exists(), "Changed input or output")
        report = load(folder/"draft.json")
        save(folder/"ready.json", dict(report, audio_sha256=checksum, adapter_sha256=digest(__file__)))
        (folder/"ready.json").rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "model", "output"):
        parser.add_argument(key)
    try:
        transcribe(**vars(parser.parse_args()))
    except (ValueError, OSError, TypeError, EOFError, wave.Error, subprocess.SubprocessError) as error:
        print(f"Transcription unavailable ({type(error).__name__})", file=sys.stderr)
        sys.exit(1)
