"""Behavioral packaging, path and recoverable-uninstall tests without downloads."""
import json
import importlib.util
from pathlib import Path
import subprocess
import shutil
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/narrated-demo"
BUSY = "Narrated Demo maintenance is already in progress for this destination."

def quote(path):
    return "'" + str(path).replace("'", "''") + "'"

class Distribution(unittest.TestCase):
    def test_narrator_closing_agreement(self):
        spec = importlib.util.spec_from_file_location("demo_self_test", PLUGIN / "app/self_test.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.closing_for("Dora"), "O pedido foi salvo. Obrigada por acompanhar.")
        self.assertEqual(module.closing_for("Alex"), "O pedido foi salvo. Obrigado por acompanhar.")
        with self.assertRaises(KeyError):
            module.closing_for("Unknown")
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="narrated-owned-ação ")
        self.root = Path(self.temp.name)
    def tearDown(self):
        # Test-only deletion of the exact owned temporary directory. The
        # extended path is needed on hosts with long-path policy disabled.
        self.assertEqual(self.root.parent.resolve(), Path(tempfile.gettempdir()).resolve())
        self.assertTrue(self.root.name.startswith("narrated-owned-"))
        shutil.rmtree("\\\\?\\" + str(self.root))
        self.temp.cleanup()
    def shell(self, command, expected_error=None):
        wrapped = (
            "$ErrorActionPreference = 'Stop'; try { " + command +
            " } catch { [Console]::Error.WriteLine($_.Exception.Message); exit 19 }"
        )
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
             "-Command", wrapped],
            capture_output=True, text=True, errors="replace", timeout=45,
        )
        if expected_error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertEqual(result.returncode, 19, result.stderr)
            self.assertTrue(result.stderr.strip().startswith(expected_error), result.stderr)
        return result
    def common(self, body):
        return f". {quote(PLUGIN / 'installer/Common.ps1')}; {body}"
    def test_positive_and_failed_import_controls(self):
        self.shell(self.common(f"Get-SafeRoot {quote(self.root)}"))
        with self.assertRaises(AssertionError):
            self.shell(f". {quote(self.root / 'missing.ps1')}; Get-SafeRoot $env:USERPROFILE",
                       "Broad installation path rejected.")
    def test_broad_roots_rejected(self):
        self.shell(self.common("Get-SafeRoot $env:USERPROFILE"), "Broad installation path rejected.")
        self.shell(self.common("Get-SafeRoot 'C:\\'"), "Drive root rejected.")
    def test_unowned_directory_preserved(self):
        (self.root / "important.txt").write_text("keep")
        self.shell(self.common(f"Assert-Owned {quote(self.root)}"), "No ownership marker.")
        self.assertEqual((self.root / "important.txt").read_text(), "keep")
    def test_unsafe_zip_rejected(self):
        archive = self.root / "bad.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("../escaped.txt", "bad")
        self.shell(self.common(f"Expand-SafeArchive {quote(archive)} {quote(self.root / 'inside')}"), "Unsafe ZIP entry.")
        self.assertFalse((self.root / "escaped.txt").exists())
    def test_safe_zip_spaces(self):
        archive = self.root / "good.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("folder/file.txt", "good")
        destination = self.root / "safe space"
        self.shell(self.common(f"Expand-SafeArchive {quote(archive)} {quote(destination)}"))
        self.assertEqual((destination / "folder/file.txt").read_text(), "good")
    def test_zip_extended_paths(self):
        archive = self.root / "long.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("folder/file.txt", "long path")
        destination = self.root / ("a" * 90) / ("b" * 90)
        self.shell(self.common(f"Expand-SafeArchive {quote(archive)} {quote(destination)}"))
        self.assertEqual(Path("\\\\?\\" + str(destination / "folder/file.txt")).read_text(), "long path")
    def test_wrong_marker_rejected(self):
        (self.root / ".narrated-demo-owner.json").write_text(json.dumps({"app": "other", "root": str(self.root)}))
        self.shell(self.common(f"Assert-Owned {quote(self.root)}"), "Invalid ownership marker.")
    def test_contention_rejects_all_operations_before_mutation(self):
        # The unowned nonempty destination also rules out downloads if locking regresses.
        root = self.root / "runtime"
        root.mkdir()
        (root / "keep.txt").write_text("keep")
        install = f"& {quote(PLUGIN / 'installer/Install.ps1')} -Destination {quote(root)} -AcceptDownloads"
        maintain = f"& {quote(PLUGIN / 'installer/Maintain.ps1')} -Destination {quote(root)} -ConfirmAction"
        with (self.root / "runtime.narrated-demo.lock").open("wb"):
            for command in (install, maintain + " -Action Rollback", maintain + " -Action Uninstall"):
                self.shell(command, BUSY)
        self.shell(install, "No ownership marker.")
        self.assertEqual(list(root.iterdir()), [root / "keep.txt"])
        self.assertEqual((root / "keep.txt").read_text(), "keep")
        self.shell(self.common(f"(Enter-InstallationLock {quote(root)}).Dispose()"))
    def test_recoverable_uninstall(self):
        owned = self.root / "runtime"
        owned.mkdir()
        (owned / ".narrated-demo-owner.json").write_text(json.dumps({"app": "narrated-demo", "root": str(owned)}))
        (owned / "video.mp4").write_bytes(b"preserved fixture")
        script = PLUGIN / "installer/Maintain.ps1"
        # Check at the exact boundary, without a timing-dependent race.
        probe = """
        function Move-Item($LiteralPath, $Destination) {
            try {
                (Enter-InstallationLock $LiteralPath).Dispose()
                throw 'Lock was released before the archive move.'
            } catch {
                if ($_.Exception.Message -ne '""" + BUSY + """') { throw }
            }
            Microsoft.PowerShell.Management\\Move-Item -LiteralPath $LiteralPath -Destination $Destination
            Write-Output 'archive-probe-ok'
        }
        """
        result = self.shell(probe + f"& {quote(script)} -Action Uninstall -Destination {quote(owned)} -ConfirmAction")
        self.assertIn("archive-probe-ok", result.stdout)
        self.shell(self.common(f"(Enter-InstallationLock {quote(owned)}).Dispose()"))
        archived = list(self.root.glob("runtime.archived-*"))
        self.assertEqual(len(archived), 1)
        self.assertFalse(owned.exists())
        self.assertEqual((archived[0] / "video.mp4").read_bytes(), b"preserved fixture")
    def test_plugin_self_contained(self):
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertTrue((PLUGIN / manifest["extensions"]["com.openai"]["onboardingSkill"]).is_file())
        for path in ("app/runtime.py", "app/configure.py", "installer/Install.ps1", "dependencies/requirements.lock", "dependencies/package-lock.json"):
            self.assertTrue((PLUGIN / path).is_file(), path)
        self.assertEqual((ROOT / "installer/Install.ps1").read_bytes(), (PLUGIN / "installer/Install.ps1").read_bytes())

if __name__ == "__main__":
    unittest.main()
