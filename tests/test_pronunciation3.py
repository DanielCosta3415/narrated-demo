"""PT-BR proposal controls. No speech or runtime is required."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from studio import pronunciation as pt


def project(text, voice="Alex"):
    return dict(schema_version=3, voice=voice, scenes=[
        dict(id="abertura", kind="video", source="private.mp4", text=text),
        dict(id="fim", kind="slide", title="private", text="Fim.")])


class Pronunciation(unittest.TestCase):
    def test_pt_br_punctuation_and_nonrecursive_terms(self):
        doc = project("Dr. José, a API aceita 3,14 e 3.000? Sim, Dr.")
        lexicon = {"Dr.": "doutor", "API": "a pê i", "3": "três",
                   "3,14": "três vírgula catorze", "doutor": "Dr."}
        original = json.dumps([doc, lexicon])
        result = pt.preview(doc, lexicon)
        self.assertTrue(result["review_required"])
        self.assertEqual(result["scenes"], [
            dict(id="abertura", replacements=4,
                 suggestion="doutor José, a a pê i aceita três vírgula catorze e 3.000? Sim, doutor."),
            dict(id="fim", replacements=0, suggestion="Fim.")])
        self.assertEqual(json.dumps([doc, lexicon]), original)

    def test_exact_terms(self):
        text = "API, api, ÁPI, API2, API_KEY, PRÉ-API, 10, 1.200, 1,3; 1!"
        report = pt.preview(project(text, "Dora"), {"API": "ápi", "1": "um"})
        self.assertEqual(report["scenes"][0]["suggestion"],
                         "ápi, api, ÁPI, API2, API_KEY, PRÉ-API, 10, 1.200, 1,3; um!")

    def test_input_and_expansion_limits(self):
        for voice, limit in (("QwenClone", 160), ("Dora", 240), ("Alex", 240)):
            doc = project("x"*(limit-4) + " TI", voice)
            result = pt.preview(doc, {"TI": "t i"})
            self.assertEqual(len(result["scenes"][0]["suggestion"]), limit)
            with self.assertRaises(ValueError):
                pt.preview(doc, {"TI": "tê i"})
            with self.assertRaises(ValueError):
                pt.preview(project("x"*(limit+1), voice), {"TI": "tê i"})

    def test_reject_conflicts_and_invalid_terms(self):
        for lexicon in ({}, {"Dr": "um", "Dr.": "dois"}, {"*": "um"},
                        {"7": "<sete>"}, {"7": " "}, {"7": "x"*121}, {"a": True},
                        {"A": "arquivo/privado"}, {str(i): "a" for i in range(129)}):
            with self.assertRaises(ValueError):
                pt.preview(project("Dr. 7"), lexicon)
        for doc in (project("Um", "QwenLab"), project("<exemplo>"),
                    dict(project("Um"), scenes=project("Um")["scenes"]*2)):
            with self.assertRaises(ValueError):
                pt.preview(doc, {"TI": "tê i"})

    def test_cli_read_only_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source, lex = root/"private.json", root/"terms.json"
            source.write_text(json.dumps(project("TI.")), encoding="utf8")
            lex.write_text('{"TI":"tê i", "XYZ":"private"}', encoding="utf8")
            argv = ["pronunciation", str(source), "--lexicon", str(lex)]
            snapshot = {p.name: p.read_bytes() for p in root.iterdir()}
            stdout, stderr = io.StringIO(), io.StringIO()
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(stdout):
                pt.main()
            self.assertEqual(snapshot, {p.name: p.read_bytes() for p in root.iterdir()})
            self.assertNotIn("private", stdout.getvalue())
            self.assertEqual(json.loads(stdout.getvalue())["scenes"][0]["suggestion"], "tê i.")
            for flags in (["--apply"], []):
                if not flags:
                    lex.write_text('{"TI":"private", "TI":"outro"}', encoding="utf8")
                with patch.object(sys, "argv", argv+flags), contextlib.redirect_stderr(stderr), \
                        self.assertRaises(SystemExit) as err:
                    pt.main()
                self.assertNotEqual(err.exception.code, 0)
            self.assertNotIn("private", stderr.getvalue())
            self.assertEqual(source.read_bytes(), snapshot[source.name])
