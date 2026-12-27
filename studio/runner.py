"""Bounded execution of a single trusted media tool without a shell."""
import subprocess
from pathlib import Path


def run(args, timeout=180, cwd=None):
    with subprocess.Popen([str(a) for a in args], cwd=cwd, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, encoding="utf-8", errors="replace") as proc:
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except BaseException:
            proc.kill()
            proc.communicate()
            raise
        if proc.returncode:
            raise RuntimeError(f"{Path(args[0]).name} failed ({proc.returncode})")
        return subprocess.CompletedProcess(args, proc.returncode, stdout, stderr)
