"""Reproduce the checkout inventory without staging files or hashing the CSV itself."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
INDEX = "docs/inventario.csv"


def files(root):
    # Include new non-ignored files so local validation also sees proposed changes.
    if not (root / ".git").exists():
        raise SystemExit("Run the inventory in a Git checkout")
    output = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root)
    for name in sorted(set(output.decode("utf-8").split("\0")) - {""}):
        path = root / name
        if path.resolve() != path or path.is_symlink():
            raise SystemExit(f"Unsupported link: {name}")
        if path.is_file():
            yield name


def build(root, names):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["caminho", "sha256_conteudo_lf", "bytes_lf", "tipo"])
    for name in sorted(set(names) | {INDEX}):
        digest = size = ""
        if name != INDEX:
            data = (root / name).read_bytes()
            if b"\0" not in data[:8000]:
                data = data.replace(b"\r\n", b"\n")
            digest = hashlib.sha256(data).hexdigest()
            size = len(data)
        writer.writerow([name, digest, size, Path(name).suffix or "sem extensão"])
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    names = set(files(ROOT)) | {INDEX}
    expected = build(ROOT, names)
    target = ROOT / INDEX
    if args.write:
        target.write_bytes(expected.encode("utf-8"))
    elif not target.is_file() or target.read_text(encoding="utf-8") != expected:
        raise SystemExit("Inventory differs. Review git status, then run python tools/inventory.py --write")
    print(f"Inventory OK ({len(names)} entries including the CSV)")


if __name__ == "__main__":
    main()
