"""Prepare a local QwenClone reference. No inference, grant or biometric matching."""
import argparse
from array import array
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
import wave

from . import clone, consent


MAX_BYTES = 32 * 1024**2
MIN_RMS = 32768 * 10**(-45/20)


class ReferenceError(ValueError):
    """Messages suitable for the CLI, without private file names or text."""


def _pcm(data):
    """Read bounded classic PCM RIFF, discarding all ancillary chunks."""
    if (len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE"
            or int.from_bytes(data[4:8], "little") + 8 != len(data)):
        raise ReferenceError("Expected a complete RIFF WAV file")
    fmt = pcm = None
    pos = 12
    for _ in range(128):
        if pos == len(data):
            break
        if pos + 8 > len(data):
            raise ReferenceError("Truncated WAV header")
        kind, size = struct.unpack_from("<4sI", data, pos)
        pos += 8
        if pos + size > len(data):
            raise ReferenceError("Truncated WAV chunk")
        if kind == b"fmt ":
            if fmt is not None or size < 16:
                raise ReferenceError("Invalid WAV format chunk")
            fmt = struct.unpack_from("<HHIIHH", data, pos)
        if kind == b"data":
            if fmt is None or pcm is not None:
                raise ReferenceError("Invalid WAV data chunk")
            pcm = memoryview(data)[pos:pos+size]
        pos += size + size % 2
    if pos != len(data) or not fmt or not pcm:
        raise ReferenceError("Missing WAV audio or invalid chunk layout")
    codec, channels, rate, speed, stride, bits = fmt
    if (codec != 1 or channels not in (1, 2) or bits != 16 or not 16000 <= rate <= 48000
            or stride != channels*2 or speed != stride*rate or len(pcm) % stride):
        raise ReferenceError("Use mono or stereo PCM16 WAV at 16–48 kHz")
    return channels, rate, pcm


def _rms(samples):
    # Remove the window's DC component so a flat nonzero signal is still silent.
    total = sum(samples)
    n = len(samples)
    return math.sqrt(n * sum(x*x for x in samples) - total*total) / n


def _select(data, start_ms, end_ms):
    channels, rate, pcm = _pcm(data)
    frames = len(pcm) // (2 * channels)
    if (type(start_ms) is not int or start_ms < 0 or start_ms*rate >= frames*1000
            or (end_ms is not None and (type(end_ms) is not int or end_ms <= start_ms
                                        or end_ms*rate > frames*1000))):
        raise ReferenceError("Invalid selection bounds")
    first = start_ms * rate // 1000
    stop = frames if end_ms is None else end_ms * rate // 1000
    if not 3*rate <= stop-first <= 15*rate:
        raise ReferenceError("Select 3 to 15 seconds using --start-ms and --end-ms")
    raw = array("h")
    raw.frombytes(pcm[first*channels*2:stop*channels*2])
    if sys.byteorder != "little":
        raw.byteswap()
    # Check each original channel before downmixing can mask saturation.
    tracks = [raw[i::channels] for i in range(channels)]
    clipped = [ch.count(-32768) + ch.count(32767) for ch in tracks]
    if max(clipped)*1000 >= stop-first:
        raise ReferenceError("Clipping in the reference. Choose a cleaner excerpt")
    mono = raw if channels == 1 else array("h", ((a+b)//2 for a, b in zip(*tracks)))
    rms = _rms(mono)
    if rms < MIN_RMS:
        raise ReferenceError("Silent, weak or phase-cancelled reference")
    windows = len(mono)*50//rate
    active = sum(_rms(mono[i*rate//50:(i+1)*rate//50]) >= MIN_RMS for i in range(windows))
    if active*5 < windows:
        raise ReferenceError("Too little active audio in the selection")
    quality = dict(schema_version=1, rate_hz=rate, source_channels=channels,
                   start_frame=first, end_frame_exclusive=stop, frames=len(mono),
                   rms_ac_dbfs=round(20*math.log10(rms/32768), 3),
                   saturated_samples_per_channel=clipped, active_20ms=active,
                   windows_20ms=windows, peak_pcm=max(abs(x) for x in mono))
    if sys.byteorder != "little":
        mono.byteswap()
    buf = BytesIO()
    with wave.open(buf, "wb") as dst:
        dst.setparams((1, 2, rate, 0, "NONE", "NONE"))
        dst.writeframes(mono.tobytes())
    return buf.getvalue(), quality


def prepare(source, out, transcript, start_ms=0, end_ms=None):
    source, out, transcript = (Path(os.path.abspath(p)) for p in (source, out, transcript))
    consent._local(out)
    consent.plain_local(out.parent, directory=True)
    if os.path.lexists(out):
        raise ReferenceError("Use a new output directory")
    try:
        text = consent._read(transcript, 4096).decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ReferenceError("Use UTF-8 for the transcript") from None
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ").strip()
    if not clone._text(text, 500):
        raise ReferenceError("Supply 1–500 printable transcript characters without angle brackets")
    audio, quality = _select(consent._read(source, MAX_BYTES), start_ms, end_ms)
    clone._pcm(audio)
    profile = dict(file="reference.wav", sha256=hashlib.sha256(audio).hexdigest(), transcript=text)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        stage = Path(folder)/"result"
        stage.mkdir(mode=0o700)
        (stage/profile["file"]).write_bytes(audio)
        for name, payload in (("voice.json", profile), ("quality.json", quality)):
            (stage/name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf8")
        consent._voice(stage, profile)
        if os.path.lexists(out):
            raise ReferenceError("Output appeared during preparation")
        stage.rename(out)
    return quality


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--transcript", type=Path, required=True,
                        help="UTF-8 text of the selected excerpt only")
    parser.add_argument("--start-ms", type=int, default=0)
    parser.add_argument("--end-ms", type=int)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(**vars(args))))
    except ReferenceError as exc:
        parser.exit(1, f"{exc}\n")
    except (ValueError, OSError):
        parser.exit(1, "Check private local paths, links, file limits and output permissions\n")


if __name__ == "__main__":
    main()
