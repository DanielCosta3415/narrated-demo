"""The device test is run separately. No network, weights or actual speaker here."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import wave

from studio import clone


def wav(rate=24000, seconds=1, channels=1, value=3):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as audio:
        audio.setparams((channels, 2, rate, 0, "NONE", "NONE"))
        audio.writeframes(bytes((value, 0))*int(rate*seconds*channels))
    return buf.getvalue()


class Clone(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.lab = self.work/"lab"
        (self.lab/"venv/Lib/site-packages/qwen_tts").mkdir(parents=True)
        self.reference = wav(22050, 3)
        self.texts = ["Primeira fala.", "Segunda fala."]
        self.transcript = "Referência sintética."
        dll = patch.object(clone, "_vclibs", return_value="verified")
        self.vclibs = dll.start()
        self.addCleanup(dll.stop)

    def call(self):
        return clone.generate(self.lab, self.reference, self.transcript, self.texts, self.work)

    def fake_worker(self, data, temp, timeout):
        self.assertGreater(timeout, 0)
        self.assertLessEqual(timeout, 600)
        header, raw = data.split(b"\n", 1)
        self.assertEqual(self.reference, raw)
        self.assertEqual(json.loads(header)["texts"], self.texts)
        report = dict(model=clone.MODEL, rate=24000, load_seconds=1,
                      prompt_seconds=2, inference_seconds=[1, 2], peak_allocated_mib=2,
                      peak_reserved_mib=3)
        (temp/"metrics.json").write_text(json.dumps(report))
        for i in range(len(self.texts)):
            (temp/f"out/scene-{i}.wav").write_bytes(wav())

    def test_batch_and_repeat(self):
        with patch.object(clone, "_execute", side_effect=self.fake_worker) as execute:
            outputs, report = self.call()
            self.assertEqual([p.name for p in outputs], ["scene-0.wav", "scene-1.wav"])
            self.assertEqual({p.parent for p in outputs}, {self.work/"clone-output"})
            self.assertNotIn(self.texts[0], str(report))
            self.assertNotIn(str(self.lab), str(report))
            with self.assertRaises(FileExistsError):
                self.call()
            execute.assert_called_once()
            self.assertTrue(all(p.read_bytes() == wav() for p in outputs))

    def test_text_count_and_boundary(self):
        clone._inputs(self.reference, "a"*500, ["e"*160]*8)
        for texts in ([], ["x"]*9, [""], ["\t"], [None], ["<tag>"], ["e"*161]):
            with self.subTest(texts=texts), self.assertRaises(ValueError):
                self.texts = texts
                self.call()
        self.vclibs.assert_not_called()

    def test_pcm(self):
        clone._pcm(wav(16000, 3))
        clone._pcm(wav(48000, 15))
        for payload in (wav(seconds=3,value=0), self.reference[:-1], wav(16000, 2.99),
                        wav(16000, 15.01), wav(seconds=3,channels=2), bytes(500), wav(8000, 3)):
            with self.subTest(length=len(payload)), self.assertRaises(ValueError):
                clone._pcm(payload)
        with self.assertRaises(ValueError):
            clone._pcm(self.reference, output=True)

    def test_failure_before_publication(self):
        for defect in ("partial", "wrong rate", "unexpected metric", "nan", "unexpected file"):
            def faulty(data, temp, timeout):
                self.fake_worker(data, temp, timeout)
                if defect == "partial":
                    (temp/"out/scene-1.wav").write_bytes(wav()[:-2])
                elif defect == "wrong rate":
                    (temp/"out/scene-0.wav").write_bytes(self.reference)
                elif defect == "unexpected file":
                    (temp/"out/private.wav").write_bytes(self.reference)
                else:
                    path = temp/"metrics.json"
                    report = json.loads(path.read_text())
                    if defect == "nan":
                        report["load_seconds"] = float("nan")
                    else:
                        report["text"] = self.texts[0]
                    path.write_text(json.dumps(report))
            with self.subTest(defect=defect), patch.object(clone, "_execute", side_effect=faulty):
                with self.assertRaises(ValueError):
                    self.call()
                self.assertEqual(list(self.work.iterdir()), [self.lab])

    def test_interruption_reaps_worker(self):
        for error in [KeyboardInterrupt(), subprocess.TimeoutExpired("worker", 600)]:
            with self.subTest(error=type(error)), patch.object(subprocess, "Popen") as popen:
                worker = popen.return_value.__enter__.return_value
                worker.communicate.side_effect = error
                with self.assertRaises(type(error)):
                    self.call()
                worker.kill.assert_called_once()
                worker.wait.assert_called_once()
                argv = popen.call_args.args[0]
                self.assertEqual(argv[1:4], ["-I", "-B", "-S"])
                self.assertNotIn(self.transcript, str(argv))
                self.assertFalse(popen.call_args.kwargs["shell"])
                self.assertEqual(list(self.work.iterdir()), [self.lab])

    def test_nonzero_exit_rejects_generation(self):
        with patch.object(subprocess, "Popen") as popen:
            worker = popen.return_value.__enter__.return_value
            worker.returncode = 10
            with self.assertRaisesRegex(RuntimeError, "VRAM"):
                self.call()
            self.assertFalse((self.work/"clone-output").exists())

    def test_missing_lab(self):
        with self.assertRaisesRegex(ValueError, "Missing Qwen installation"):
            clone.generate(self.work, self.reference, self.transcript, self.texts, self.work)
        self.vclibs.assert_not_called()

    def test_extra_weights_are_rejected(self):
        (self.lab/"weights/speech_tokenizer").mkdir(parents=True)
        (self.lab/"vendor/sox").mkdir(parents=True)
        (self.lab/"weights/unexpected.py").write_text("unused")
        with self.assertRaisesRegex(ValueError, "inventory"):
            clone._verify_install(self.lab)

    def test_offline_controls(self):
        for event in ("socket.connect", "socket.bind", "socket.sendto", "subprocess.Popen",
                      "os.system", "os.startfile"):
            with self.assertRaises(PermissionError):
                clone._offline(event, ())

    def test_one_prompt_for_multiple_scenes(self):
        import numpy as np
        torch, sf, qwen = Mock(), Mock(), Mock()
        torch.cuda.mem_get_info.return_value = (5*2**30, 6*2**30)
        torch.cuda.max_memory_allocated.return_value = 100
        torch.cuda.max_memory_reserved.return_value = 120
        from contextlib import nullcontext
        torch.inference_mode.return_value = nullcontext()
        model = qwen.Qwen3TTSModel.from_pretrained.return_value
        model.model.parameters.return_value = iter([SimpleNamespace(device=SimpleNamespace(type="cuda"))])
        model.generate_voice_clone.return_value = ([np.ones(12000)], 24000)
        with patch("importlib.metadata.version", return_value="0.1.1"), patch.dict(sys.modules, {"torch":torch, "soundfile":sf, "qwen_tts":qwen}):
            metrics = clone._infer(self.lab, self.reference, self.transcript, self.texts)
        qwen.Qwen3TTSModel.from_pretrained.assert_called_once()
        model.create_voice_clone_prompt.assert_called_once()
        self.assertEqual(len(metrics["inference_seconds"]), 2)
        self.assertEqual(model.generate_voice_clone.call_count, 2)
        for call in model.generate_voice_clone.call_args_list:
            self.assertIs(call.kwargs["voice_clone_prompt"], model.create_voice_clone_prompt.return_value)
        self.assertEqual(sf.write.call_count, 2)


if __name__ == "__main__":
    unittest.main()
