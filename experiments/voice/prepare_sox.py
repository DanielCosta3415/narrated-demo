"""Stage the optional Python wrapper without searching PATH for SoX."""
import hashlib
from pathlib import Path
import tarfile

ARCHIVE = Path("sox.tar.gz")
EXPECTED = "12c7be5bb1f548d891fe11e82c08cf5f1a1d74e225298f60082e5aeb2469ada0"
MODULES = ["__init__", "combine", "core", "file_info", "log", "transform", "version"]


def main():
    with ARCHIVE.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Unexpected sox distribution")
        source.seek(0)
        folder = Path("vendor/sox")
        folder.mkdir(parents=True, exist_ok=False)
        with tarfile.open(fileobj=source, mode="r:gz") as archive:
            for member in ["LICENSE", *[f"sox/{name}.py" for name in MODULES]]:
                data = archive.extractfile("sox-1.5.0/" + member).read()
                if member == "sox/__init__.py":
                    start = data.index(b"# Check that SoX")
                    end = data.index(b"from . import file_info")
                    data = (data[:start] + b"# Local 12 Hz lab. No SoX executable or shell discovery.\n"
                            b"NO_SOX = True\n" + data[end:])
                (folder/Path(member).name).write_bytes(data)


if __name__ == "__main__":
    main()
