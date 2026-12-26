"""Use a newer signed Microsoft desktop runtime, if present, in this process only."""
import ctypes
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import sys
import warnings

_SELECT = r"""
$ErrorActionPreference = 'Stop'
$system = (Get-Item -LiteralPath "$env:SystemRoot\System32\msvcp140.dll").VersionInfo.FileVersionRaw
if ($system -lt [version]'14.40.0.0') {
    $package = Get-AppxPackage -Name Microsoft.VCLibs.140.00.UWPDesktop |
        Where-Object { $_.Architecture -eq 'X64' -and $_.PublisherId -eq '8wekyb3d8bbwe' } |
        Sort-Object Version -Descending | Select-Object -First 1
    if ($package) {
        $file = Get-Item -LiteralPath (Join-Path $package.InstallLocation 'msvcp140.dll')
        Import-Module (Join-Path $PSHOME 'Modules\Microsoft.PowerShell.Security\Microsoft.PowerShell.Security.psd1')
        $sig = Get-AuthenticodeSignature -LiteralPath $file.FullName
        if ($file.VersionInfo.FileVersionRaw -gt $system -and $sig.Status -eq 'Valid' -and
            $sig.SignerCertificate.Subject -match 'O=Microsoft Corporation,') {
            [Console]::OutputEncoding = [Text.Encoding]::UTF8
            [Console]::Write($file.FullName)
        }
    }
}
"""


def selected_path(result):
    if result.returncode:
        warnings.warn("Microsoft VCLibs lookup failed. Using system default.", RuntimeWarning)
        return None
    if result.stdout.strip():
        path = Path(result.stdout.decode("utf-8-sig").strip())
        if path.is_absolute() and path.name.lower() == "msvcp140.dll":
            return path
        raise ValueError("Unexpected Microsoft runtime path")
    return None


@lru_cache(maxsize=1)
def prepare():
    if os.name != "nt":
        return None
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command", _SELECT],
                            capture_output=True, timeout=30)
    path = selected_path(result)
    return ctypes.WinDLL(str(path)) if path else None


if __name__ == "__main__":
    library = prepare()
    import kokoro_onnx, soundfile, numpy, PIL, onnxruntime
    from importlib.metadata import version
    if version("kokoro-onnx") != "0.6.1":
        raise RuntimeError("Unsupported Kokoro version")
    if onnxruntime.__version__ != "1.30.0" or not Path(onnxruntime.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
        raise RuntimeError("ONNX Runtime must come from the managed environment at version 1.30.0")
    print("Microsoft VCLibs Desktop" if library else "system default")
