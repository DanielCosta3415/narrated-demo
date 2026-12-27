import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from studio import __main__ as core
from studio.runner import run
from tools import check_research


class Studio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root / "project.json"
        self.demo = self.root/"demo.mp4"
        self.demo.write_bytes(b"test")
        self.doc = core.p.read(Path(core.__file__).with_name("example.json"))

    def read(self):
        self.file.write_text(json.dumps(self.doc), encoding="utf8")
        return core.project(self.file)

    def test_restricted_sources(self):
        self.assertEqual(self.read(), self.doc)
        for path in ("../file.mp4", "C:/path.mp4", "file.mp4:other", "https://example.org/file.mp4",
                     "NUL.mp4", "//server/path.mp4", "-bad.txt", "missing.mp4"):
            self.doc["scenes"][1]["source"] = path
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.read()

    def test_strict_fields(self):
        s = self.doc["scenes"][1]
        for k, v in (("id","intro"), ("kind","avatar"), ("text","\n"), ("fade",True),
                     ("frames",0), ("frames",1.5), ("in_frame",-1), ("filter","movie=http")):
            old = s.copy()
            s[k] = v
            with self.subTest(field=k), self.assertRaises(ValueError):
                self.read()
            s.clear()
            s.update(old)
        self.doc["voice"] = "unknown"
        with self.assertRaises(ValueError):
            self.read()
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=core.unique)

    def test_cut_boundary(self):
        s = dict(kind="video",frames=120,id="a")
        self.assertEqual(core.length(s,108*800),120)
        with self.assertRaises(ValueError):
            core.length(s,108*800+1)
        s["kind"] = "slide"
        self.assertEqual(core.length(s,108*800+1),121)

    def test_runner_timeout_and_interrupt(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            run([sys.executable, "-c", "import time; time.sleep(5)"], timeout=.1)
        with patch("studio.runner.subprocess.Popen") as popen:
            child = popen.return_value.__enter__.return_value
            child.communicate.side_effect = [KeyboardInterrupt(), ("","")]
            with self.assertRaises(KeyboardInterrupt):
                core.p.execute(["fake"])
            child.kill.assert_called_once()

    def test_preserve_output_and_cancel(self):
        self.read()
        rt = self.root/"runtime.json"
        core.p.write(rt, dict(ffmpeg="",ffprobe="",model="",voices=""))
        old = self.root/"old"
        old.mkdir()
        (old/"receipt.json").write_bytes(b"old")
        with self.assertRaises(ValueError):
            core.build(self.file, rt, old, "libx264", False)
        before = set(self.root.iterdir())
        with patch.object(core.p, "require_tools"), patch.object(core, "prepare", return_value=[]), \
                patch.object(core, "narrate", return_value={}), \
                patch("studio.visual.render_visual", return_value=[]), \
                patch.object(core, "mux", side_effect=KeyboardInterrupt()), self.assertRaises(KeyboardInterrupt):
            core.build(self.file, rt, self.root/"new", "libx264", False)
        self.assertEqual(set(self.root.iterdir()), before)
        self.assertEqual((old/"receipt.json").read_bytes(), b"old")

    def test_inventory(self):
        text = check_research.FILE.read_text(encoding="utf8")
        check_research.check(text)
        for broken in ("R25", "PARTIALLY_VERIFIED", "Dependências principais", "Código ", "Prioridade"):
            with self.assertRaises(ValueError):
                check_research.check(text.replace(broken, "?"))


    def test_cache_corruption(self):
        cache = self.root/"speech"
        cache.mkdir()
        sig = "0"*64
        wav = cache/(sig+".wav")
        wav.write_bytes(b"synthetic")
        core.p.mark(wav, sig)
        self.assertEqual(len(core.speech_cache(self.root)), 2)
        wav.write_bytes(b"modified")
        with self.assertRaises(ValueError):
            core.speech_cache(self.root)

    def test_pixel_budget(self):
        from studio import visual
        result = subprocess.CompletedProcess([], 0, json.dumps({"streams":[
            {"width":4096,"height":2161,"codec_name":"png"}]}), "")
        with patch.object(visual, "run", return_value=result), self.assertRaises(ValueError):
            visual._probe({"ffprobe":"fake"}, self.demo, False)

    def test_modified_artifact(self):
        for name in ["project.json","timeline.json","qa.json","captions.srt","captions.vtt","final.mp4"]:
            (self.root/name).write_bytes(b"original")
        files = {f.name:core.p.digest(f) for f in self.root.iterdir() if f != self.demo}
        core.p.write(self.root/"receipt.json", dict(files=files))
        (self.root/"captions.srt").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "Changed artifact captions.srt"):
            core.verify(self.root)

    def test_overlay_contract(self):
        s = self.doc["scenes"][0]
        layer = dict(source="demo.mp4", in_frame=0, corner="top-right")
        s["overlay"] = layer
        self.assertEqual(self.read(), self.doc)
        for patch_data in ({"corner":"center"}, {"in_frame":True}, {"source":"../outside.mp4"},
                           {"source":"photo.png"}, {"filter":"blur"}):
            s["overlay"] = {**layer, **patch_data}
            with self.assertRaises(ValueError):
                self.read()

    def test_experimental_voice_requires_bound_inputs(self):
        from studio.synthetic import approved_audio, TEXT
        doc = {"voice":"QwenLab","scenes":[{"text":TEXT}]}
        for file, reuse, keep in ((None,None,False), (self.demo,self.root,False),
                                  (self.demo,None,True), (self.demo,None,False)):
            with self.assertRaises(ValueError):
                approved_audio(doc, file, reuse, keep)
        self.demo.write_bytes(bytes(138284))
        with self.assertRaisesRegex(ValueError, "Unknown synthetic"):
            approved_audio(doc, self.demo, None, False)
        doc["scenes"][0]["text"] = "Frase diferente."
        with self.assertRaisesRegex(ValueError, "approved synthetic"):
            approved_audio(doc, self.demo, None, False)
        doc["voice"] = "Dora"
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            approved_audio(doc, self.demo, None, False)
        self.assertIsNone(approved_audio(doc, None, None, False))

    def test_reference_and_weights_mandatory_under_optimization(self):
        probe = Path(core.__file__).resolve().parents[1]/"experiments/voice/probe.py"
        (self.root/"synthetic.wav").write_bytes(b"fake")
        result = subprocess.run([sys.executable, "-I", "-B", "-O", str(probe)],
                                cwd=self.root, capture_output=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"Invalid synthetic laboratory", result.stderr)
