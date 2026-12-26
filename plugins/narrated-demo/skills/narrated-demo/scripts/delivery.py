"""Versioned deliveries. Only the atomic active.json switch makes a build visible."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import uuid

ARTIFACTS = ("final.mp4", "qa.json", "timeline.json", "resolved-config.json",
             "captions.srt", "captions.vtt", "captions.ass")


@contextmanager
def build_lock(root):
    """An OS lock is released even when the worker is terminated."""
    root.mkdir(parents=True, exist_ok=True)
    with (root / "build.lock").open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise RuntimeError("Output is busy or cannot be locked") from error
        yield


def verify(folder, config, manifest_hash):
    from pipeline import digest, read, signature
    if digest(folder / "manifest.json") != manifest_hash:
        raise ValueError("Manifest mismatch")
    manifest = read(folder / "manifest.json")
    if (manifest.get("schema_version") != 2 or manifest.get("status") != "pass"
            or manifest.get("config") != config):
        raise ValueError("Delivery configuration mismatch")
    for name in ARTIFACTS:
        if digest(folder / name) != manifest["artifacts"].get(name):
            raise ValueError(f"Delivery mismatch: {name}")
    qa = read(folder / "qa.json")
    timeline = read(folder / "timeline.json")
    if (qa["technical"]["status"] != "pass"
            or qa["timeline_sha256"] != signature(timeline)
            or qa["config_sha256"] != signature(config)
            or qa["sha256"] != manifest["artifacts"]["final.mp4"]
            or qa["sha256"] != manifest["output_sha256"]
            or qa["output"] != manifest["output"]
            or Path(qa["output"]) != folder / "final.mp4"):
        raise ValueError("QA does not match this delivery")
    return folder


def active(config):
    from pipeline import read
    root = Path(config["output_dir"])
    if not (root / "active.json").is_file():
        raise ValueError("No verified generation. Preserve legacy outputs and run build first.")
    pointer = read(root / "active.json")
    if pointer.get("schema_version") != 1 or not re.fullmatch("[a-f0-9]{32}", pointer["generation"]):
        raise ValueError("Invalid generation")
    return verify(root / "generations" / pointer["generation"], config, pointer["manifest_sha256"])


def publish(work, config, manifest):
    """Called under build_lock. An interrupted copy cannot affect a previous generation."""
    from pipeline import digest, read, write
    root = Path(config["output_dir"])
    generation = uuid.uuid4().hex
    folder = root / "generations" / generation
    folder.mkdir(parents=True)
    for name in ARTIFACTS:
        if name != "qa.json":
            shutil.copyfile(work / name, folder / name)
    qa = read(work / "qa.json")
    qa["output"] = str(folder / "final.mp4")
    write(folder / "qa.json", qa)
    artifacts = {name: digest(folder / name) for name in ARTIFACTS}
    manifest.update(schema_version=2, output=qa["output"], output_sha256=qa["sha256"],
                    artifacts=artifacts, generation=generation)
    write(folder / "manifest.json", manifest)
    checksum = digest(folder / "manifest.json")
    verify(folder, config, checksum)
    write(root / "active.json", {"schema_version": 1, "generation": generation,
                                  "manifest_sha256": checksum})
    return folder / "final.mp4"
