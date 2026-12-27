"""One approved synthetic test vector, separate from the production voice profiles."""
from pathlib import Path
from io import BytesIO
import hashlib
import wave

COMPRESSION = "acompressor=threshold=0.08:ratio=3:attack=2:release=100"
TEXT = "O pedido foi salvo. Confira a mensagem na tela."
DIGEST = "5ccf05f6c3daa186fe79e0f14f887d351d6edd6d5ab0992f62830767604df9b1"
PROFILE = dict(engine="qwen-tts", engine_version="0.1.1", speaker="synthetic-espeak-pt-br",
               model="Qwen3-TTS-12Hz-0.6B-Base", revision="5d83992436eae1d760afd27aff78a71d676296fc",
               reference_sha256="b1951741a8222b7acb5026f3f3c0abc7c3e2c854fa4a09adfcd2920c11837f81")


def approved_audio(doc, path, reuse, keep):
    synthetic = doc["voice"] == "QwenLab"
    if not synthetic:
        if path is not None:
            raise ValueError("Unexpected synthetic input")
        return None
    if (not path or reuse or keep or len(doc["scenes"]) != 1
            or doc["scenes"][0]["text"] != TEXT):
        raise ValueError("Only the approved synthetic vector is allowed")
    from .consent import _read
    import os
    try:
        data = _read(Path(os.path.abspath(path)), 138284)
    except (OSError, ValueError) as exc:
        raise ValueError("Invalid synthetic file") from exc
    if len(data) != 138284:
        raise ValueError("Invalid synthetic file")
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unknown synthetic file")
    with wave.open(BytesIO(data)) as src:
        if (src.getnchannels(), src.getsampwidth(), src.getframerate(), src.getnframes()) != (1,2,24000,69120):
            raise ValueError("Invalid synthetic PCM")
    return data
