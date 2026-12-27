import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from desktop import install, assets

spec = importlib.util.spec_from_file_location("launcher", install.ROOT/install.SKILL/"run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


class Desktop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()
        self.active = self.dir/"skills/narrated-demo"
        self.active.parent.mkdir()
        self.history = self.dir/"history"
        self.history.mkdir()
        for module, values in [(install, dict(ACTIVE=self.active, HISTORY=self.history, BASE=self.dir)),
                               (run, dict(BASE=self.dir))]:
            mock = patch.multiple(module, **values)
            mock.start()
            self.addCleanup(mock.stop)

    def candidate(self):
        import shutil
        package = install.stage()
        path = self.history/uuid4().hex
        shutil.copytree(package/install.SKILL, path)
        (path/"release.txt").write_text(package.name, encoding="ascii")
        return path

    def test_install_restore_and_tamper(self):
        with patch.object(install.subprocess, "run") as doctor:
            install.activate(self.candidate())
            release = run.verify(self.active)
            from tools import check_docs
            with patch.object(check_docs, "ROOT", release):
                check_docs.check_links()
            previous = install.archive()
            self.assertFalse(self.active.exists())
            install.activate(previous)
            self.assertEqual(run.verify(self.active), release)
            candidate = self.candidate()
            doctor.side_effect = OSError("failed preflight")
            with self.assertRaises(OSError):
                install.activate(candidate)
            self.assertEqual(run.verify(self.active), release)
            (release/"studio/extra.py").touch()
            with self.assertRaises(ValueError):
                run.verify(self.active)
            with self.assertRaises(ValueError):
                install.archive()

    def test_unknown_skill_is_preserved(self):
        self.active.mkdir()
        (self.active/"SKILL.md").write_bytes(b"local")
        with self.assertRaises(OSError):
            install.archive()
        self.assertEqual((self.active/"SKILL.md").read_bytes(), b"local")

    def test_no_partial_assets_published(self):
        with self.assertRaises(OSError):
            assets.prepare(self.dir/"empty", self.dir/"assets")
        self.assertFalse((self.dir/"assets").exists())

    def test_explicit_provider(self):
        for args in (["--clone"], ["--avatar", "liveportrait"], ["--lam"], ["--grant", "fake"]):
            with patch.object(sys, "argv", ["nd", "studio", "x", "--out", "video", *args]):
                with self.assertRaises(ValueError):
                    run.options(run.cli())
        with patch.object(sys, "argv", ["nd", "studio", "x", "--out", "video",
                                       "--avatar", "liveportrait", "--grant", "grant", "--lam"]):
            options = run.options(run.cli())
            self.assertIn("h264_nvenc", options)
            self.assertIn(run.LAM, options)
            self.assertNotIn("--voice-lab", options)

    def test_chapter_cli(self):
        with patch.object(sys, "argv", ["nd", "chapters", "one", "two", "--out", "out"]):
            folders = run.cli().folders
            self.assertEqual(len(folders), 2)
            self.assertTrue(all(f.is_absolute() for f in folders))
        with patch.object(sys, "argv", ["nd", "chapters", str(run.BASE), "two", "--out", "out"]):
            with self.assertRaises(ValueError):
                run.cli()

    def test_estimated_cli(self):
        base = ["nd", "studio", "file", "--out", "output", "--grant", "allow",
                "--avatar", "liveportrait", "--estimate-visemes"]
        for flags in ([], ["--clone"], ["--lam"]):
            with patch.object(sys, "argv", base + flags), self.assertRaises(ValueError):
                run.options(run.cli())
        with patch.object(sys, "argv", base + ["--lam", "--clone"]):
            self.assertIn("--estimate-visemes", run.options(run.cli()))

    def test_config_protects_installation(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp)/"job.json"
            config.write_text(json.dumps(dict(output_dir=str(self.active))), encoding="utf8")
            with self.assertRaises(ValueError):
                run.check_config(config, {})
            config.write_text(json.dumps(dict(output_dir="video", ffmpeg="other.exe")), encoding="utf8")
            with self.assertRaises(ValueError):
                run.check_config(config, {"ffmpeg": str(self.dir/"ffmpeg.exe")})

    def test_global_reference_tools(self):
        for args in (["prepare-voice", "ref.wav", "--transcript", "speech.txt", "--out", "voice"],
                     ["prepare-photo", "ref.jpg", "--framing", "wide", "--out", "photo"],
                     ["draft", "job.json", "--out", "private", "--photo", "photo.json"],
                     ["preflight", "job.json", "--grant", "grant.json"],
                     ["compare-claire", "previous", "--model", "claire.onnx", "--out", "report.json"]):
            with self.subTest(args=args), patch.object(sys, "argv", ["nd", *args]), \
                    patch.object(run, "verify", return_value=self.dir), \
                    patch.object(run, "RUNTIME", self.dir/"runtime.json"), \
                    patch.object(run.subprocess, "run") as call:
                run.RUNTIME.write_text('{"browsers":"browser","ffmpeg":"ffmpeg.exe"}')
                run.main()
                command = list(map(str, call.call_args.args[0]))
                self.assertEqual(call.call_args.kwargs["cwd"], self.dir)
                self.assertIn(str(Path(args[1]).absolute()), command)
                if args[0] == "prepare-photo":
                    self.assertIn("wide", command)
                    self.assertIn(str(run.MP/"face_landmarker.task"), command)
                self.assertNotIn("--authorize", command)

    def test_core_profile(self):
        import json
        runtime = self.dir/"runtime.json"
        runtime.write_text(json.dumps(dict(python="core-python", browsers="browser")))
        (self.dir/"missing").mkdir()  # Partial imports must not disable core.
        with patch.multiple(run, CORE_RUNTIME=runtime, ASSETS=self.dir/"missing",
                            RUNTIME=self.dir/"missing/runtime.json"), \
                patch.object(run, "verify", return_value=install.ROOT), \
                patch.object(run.subprocess, "run") as call:
            with patch.object(sys, "argv", ["nd", "studio", "job.json", "--out", "result"]):
                run.main()
                command = call.call_args.args[0]
                self.assertEqual(command[0], "core-python")
                self.assertIn(runtime, command)
                self.assertIn("libx264", command)
            with patch.object(sys, "argv", ["nd", "doctor"]):
                run.main()
                self.assertEqual(call.call_count, 2)
            with patch.object(sys, "argv", ["nd", "studio", "job.json", "--out", "result", "--clone"]):
                with self.assertRaisesRegex(ValueError, "Experimental"):
                    run.main()
                self.assertEqual(call.call_count, 2)

    def test_reserved_output(self):
        with patch.object(sys, "argv", ["nd", "self-test", str(self.active)]):
            with self.assertRaises(ValueError):
                run.cli()
