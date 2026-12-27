"""Local Qwen3 Base worker. Call only after the operator's authorization gate.

The trusted installation is separate from the project. No generated speaker
embedding is persisted. Python audit hooks are not OS-level network isolation.
"""
import ctypes
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import wave

ROOT = Path(__file__).resolve().parents[1]
MODEL = "5d83992436eae1d760afd27aff78a71d676296fc"
RATE = 24000
LIMIT = 600
MAX_BYTES = 3_000_000


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _text(value, limit):
    return (type(value) is str and 1 <= len(value) <= limit and value.isprintable()
            and value.strip() and "<" not in value and ">" not in value)


def _pcm(data, output=False):
    _require(type(data) is bytes and 44 < len(data) <= MAX_BYTES, "Invalid WAV size")
    _require(int.from_bytes(data[4:8], "little") + 8 == len(data), "Invalid WAV container")
    try:
        with wave.open(io.BytesIO(data)) as src:
            n, rate = src.getnframes(), src.getframerate()
            _require(src.getnchannels() == 1 and src.getsampwidth() == 2 and
                     (rate == RATE if output else 16000 <= rate <= 48000) and
                     rate * (0.2 if output else 3) <= n <= rate * (30 if output else 15), "Invalid PCM format")
            samples = src.readframes(n+1)
            _require(len(samples) == 2*n and any(samples), "Truncated or silent audio")
    except (wave.Error, EOFError) as exc:
        raise ValueError("Invalid WAV") from exc


def _inputs(data, transcript, texts):
    _require(_text(transcript, 500) and type(texts) is list and 1 <= len(texts) <= 8
             and all(_text(text, 160) for text in texts), "Invalid Qwen text or scene count")
    _pcm(data)


def _offline(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto",
                 "subprocess.Popen", "os.system", "os.startfile", "os.exec", "os.spawn"}:
        raise PermissionError("Offline speech worker")


def _verify_install(lab):
    base = lab / "weights"
    expected = json.loads((ROOT/"experiments/voice/weights.json").read_text(encoding="utf-8"))
    for path in (base, base/"speech_tokenizer", lab/"vendor", lab/"vendor/sox"):
        _require(path.is_dir() and not path.is_symlink() and not path.is_junction(),
                 "Missing or redirected voice assets")
    _require({f.relative_to(base).as_posix() for f in base.rglob("*")}
             == set(expected) | {"speech_tokenizer"}, "Unexpected model inventory")
    expected["../vendor/sox/__init__.py"] = "4e42ffe109e5a5e8c9fd4269a67789abb31ba8a5554909f89a9f0f7bcff4ce9e"
    for name, digest in expected.items():
        path = base/name
        _require(path.is_file() and not path.is_symlink(), "Missing or redirected voice asset")
        with path.open("rb") as stream:
            _require(hashlib.file_digest(stream, "sha256").hexdigest() == digest,
                     "Voice asset hash mismatch")


def _timepoint(torch):
    torch.cuda.synchronize()
    return time.monotonic()


def _infer(lab, reference, transcript, texts):
    from importlib.metadata import version
    _require(version("qwen-tts") == "0.1.1", "Qwen package changed")
    import torch
    import numpy as np
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel

    if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0] < 3900 * 2**20:
        raise MemoryError("CUDA not ready")
    torch.cuda.reset_peak_memory_stats()
    torch.manual_seed(3)
    start = _timepoint(torch)
    model = Qwen3TTSModel.from_pretrained(
        str(lab/"weights"), device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa",
        local_files_only=True, trust_remote_code=False)
    _require(next(model.model.parameters()).device.type == "cuda", "Expected CUDA model")
    loaded = _timepoint(torch)
    timings = []
    with torch.inference_mode():
        prompt = model.create_voice_clone_prompt(
            ref_audio=sf.read(io.BytesIO(reference), dtype="float32"),
            ref_text=transcript, x_vector_only_mode=False)
        ready = _timepoint(torch)
        for i, text in enumerate(texts):
            before = _timepoint(torch)
            wavs, rate = model.generate_voice_clone(
                text=text, language="Portuguese", voice_clone_prompt=prompt, max_new_tokens=384)
            timings.append(_timepoint(torch) - before)
            _require(rate == RATE and len(wavs) == 1, "Unexpected speech response")
            a = np.asarray(wavs[0])
            _require(a.ndim == 1 and RATE//5 <= len(a) <= RATE*30 and np.isfinite(a).all()
                     and np.abs(a).max() > .01, "Invalid speech")
            sf.write(f"out/scene-{i}.wav", a, RATE, subtype="PCM_16")
    return dict(model=MODEL, rate=RATE, load_seconds=loaded-start, prompt_seconds=ready-loaded,
                inference_seconds=timings, peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
                peak_reserved_mib=torch.cuda.max_memory_reserved()/2**20)


def _worker():
    _require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "Expected isolated worker")
    header = json.loads(sys.stdin.buffer.readline(16384))
    reference = sys.stdin.buffer.read(MAX_BYTES+1)
    _inputs(reference, header["transcript"], header["texts"])
    lab = Path(header["lab"])
    _verify_install(lab)
    sys.addaudithook(_offline)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", DO_NOT_TRACK="1",
                      HF_HUB_DISABLE_TELEMETRY="1", CUDA_CACHE_DISABLE="1",
                      NUMBA_CACHE_DIR=str(Path.cwd()/"numba"), HF_HOME=str(Path.cwd()/"hf"),
                      TORCH_HOME=str(Path.cwd()/"torch"))
    sys.path.extend([str(lab/"vendor"), str(lab/"venv/Lib/site-packages")])
    library = ctypes.WinDLL(header["dll"])
    metrics = _infer(lab, reference, header["transcript"], header["texts"])
    Path("metrics.json").write_text(json.dumps(metrics, allow_nan=False), encoding="utf-8")


def _vclibs():
    _require(sys.platform == "win32" and sys.version_info[:2] == (3, 12),
             "Use the trusted Windows Python 3.12 runtime")
    file = ROOT/"plugins/narrated-demo/skills/narrated-demo/scripts/native_runtime.py"
    spec = importlib.util.spec_from_file_location("native_runtime", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    library = module.prepare()
    if not library:
        raise RuntimeError("Verified VCLibs Desktop required")
    return str(library._name)


def _execute(payload, temp, timeout):
    # Direct CPython, not the Windows venv redirector which starts a grandchild.
    args = [sys._base_executable, "-I", "-B", "-S", str(Path(__file__).resolve())]
    with subprocess.Popen(args, cwd=temp, stdin=subprocess.PIPE, shell=False,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as worker:
        try:
            worker.communicate(payload, timeout=timeout)
        except BaseException:
            worker.kill()
            worker.wait()
            raise
        if worker.returncode:
            reasons = {
                10: "CUDA unavailable or insufficient free VRAM",
                11: "Unexpected inference error",
                12: "Invalid installation, model or speech",
                13: "Missing dependency",
                14: "Offline worker or filesystem permission denied",
                15: "Native library or media I/O failed",
                16: "Model execution failed",
            }
            reason = reasons.get(worker.returncode, "Native worker failed")
            raise RuntimeError(f"{reason} (code {worker.returncode})")


def _report(temp, count):
    metrics = json.loads((temp/"metrics.json").read_text(encoding="utf-8"))
    return validate_metrics(metrics, count)


def validate_metrics(metrics, count):
    values = {"load_seconds", "prompt_seconds", "peak_allocated_mib", "peak_reserved_mib"}
    _require(type(metrics) is dict and set(metrics) == values | {"model", "rate", "inference_seconds"}
             and metrics["model"] == MODEL and metrics["rate"] == RATE
             and type(metrics["inference_seconds"]) is list and len(metrics["inference_seconds"]) == count,
             "Unexpected speech report")
    for x in [metrics[k] for k in values] + metrics["inference_seconds"]:
        _require(type(x) in (float, int) and math.isfinite(x) and x >= 0, "Invalid speech metric")
    return metrics


def generate(lab: Path, reference: bytes, transcript: str, texts: list[str], work: Path):
    """Generate the entire batch in private staging and expose only validated WAVs."""
    deadline = time.monotonic() + LIMIT
    _inputs(reference, transcript, texts)
    dest = work/"clone-output"
    if dest.exists() or dest.is_symlink():
        raise FileExistsError("Speech destination exists")
    _require(not str(lab).startswith(("//", "\\\\")), "Use a local laboratory")
    _require((lab/"venv/Lib/site-packages/qwen_tts").is_dir(), "Missing Qwen installation")
    header = dict(lab=str(lab.resolve()), dll=_vclibs(), transcript=transcript, texts=texts)
    request = json.dumps(header, ensure_ascii=False).encode("utf-8") + b"\n" + reference
    names = [f"scene-{i}.wav" for i in range(len(texts))]
    with tempfile.TemporaryDirectory(dir=work) as folder:
        temp = Path(folder)
        out = temp/"out"
        out.mkdir()
        _execute(request, temp, max(0, deadline-time.monotonic()))
        metrics = _report(temp, len(texts))
        _require(not out.is_symlink() and not out.is_junction() and
                 {p.name for p in out.iterdir()} == set(names), "Unexpected speech files")
        for name in names:
            path = out/name
            _require(path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_BYTES,
                     "Invalid speech file")
            _pcm(path.read_bytes(), output=True)
        out.rename(dest)
    return [dest/name for name in names], metrics


def batches(lab, reference, transcript, texts, work, authorized):
    """Keep the worker protocol bounded. Recheck the external grant for each batch."""
    _require(type(texts) is list and 1 <= len(texts) <= 24, "Invalid number of clone scenes")
    groups = [texts[i:i+8] for i in range(0, len(texts), 8)]
    for group in groups:
        _inputs(reference, transcript, group)
    paths, reports = [], []
    for index, group in enumerate(groups):
        _require(authorized(), "Permission changed")
        folder = work/f"batch-{index}"
        folder.mkdir()
        files, report = generate(lab, reference, transcript, group, folder)
        _require(authorized(), "Permission changed")
        _require(len(files) == len(group), "Incomplete speech batch")
        paths.extend(files)
        reports.append(validate_metrics(report, len(group)))
    aggregate = dict(model=MODEL, rate=RATE,
                     inference_seconds=[t for r in reports for t in r["inference_seconds"]])
    for key in ("load_seconds", "prompt_seconds", "peak_allocated_mib", "peak_reserved_mib"):
        aggregate[key] = (max if key.startswith("peak") else sum)(r[key] for r in reports)
    return paths, validate_metrics(aggregate, len(texts))


def verify_profile(receipt, count):
    from .synthetic import COMPRESSION
    profile = receipt.get("profile")
    _require(type(profile) is dict and set(profile) == {"engine", "metrics"}
             and profile["engine"] == "QwenClone" and receipt.get("compression") == COMPRESSION
             and not {"speech", "model", "voices", "synthetic_only", "probe_sha256"}.intersection(receipt)
             and 1 <= count <= 24, "Invalid clone receipt")
    validate_metrics(profile["metrics"], count)


if __name__ == "__main__":
    try:
        _worker()
    except MemoryError:
        sys.exit(10)
    except ValueError:
        sys.exit(12)
    except ImportError:
        sys.exit(13)
    except PermissionError:
        sys.exit(14)
    except OSError:
        sys.exit(15)
    except RuntimeError as exc:
        sys.exit(10 if type(exc).__name__ == "OutOfMemoryError" else 16)
    except Exception:
        sys.exit(11)
