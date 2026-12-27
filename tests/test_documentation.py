"""Offline regression checks for documentation maintenance."""
import csv
import json
import re
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import check_docs as docs, inventory


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_experiment_links_and_anchors(self):
        page = self.root / "experiments/voice/README.md"
        page.parent.mkdir(parents=True)
        with patch.object(docs, "ROOT", self.root):
            page.write_text("# Test case\n[ok](#test-case)", encoding="utf8")
            docs.check_links()
            for link in ("#missing", "missing.md", "../../../"):
                page.write_text(f"[bad]({link})", encoding="utf8")
                with self.assertRaises(ValueError):
                    docs.check_links()

    def test_map_drift(self):
        name = "instalacao"
        source = self.root / "instalacao.json"
        data = docs.read(docs.ATLAS / source.name)
        page = source.with_suffix(".html")
        page.write_bytes((docs.ATLAS / page.name).read_bytes())
        for field, value, error in (("label", "changed", "regenerate"),
                                    ("y", 99999, "moving messages"),
                                    ("to", "missing", "unknown participant")):
            source.write_text(json.dumps(dict(data, messages=[
                dict(data["messages"][0], **{field: value}), *data["messages"][1:]
            ])), encoding="utf8")
            with self.assertRaisesRegex(ValueError, error):
                docs.check_map(name, self.root)

    def test_orphan(self):
        with patch.object(docs, "REQUIRED", set()):
            (self.root / "extra.html").touch()
            with self.assertRaisesRegex(ValueError, "orphaned"):
                docs.check_atlas(self.root)

    def test_inventory(self):
        name = "example.md"
        path = self.root / name
        path.write_bytes(b"text\r\n")
        first = inventory.build(self.root, [name])
        path.write_bytes(b"text\n")
        self.assertEqual(first, inventory.build(self.root, [inventory.INDEX, name]))
        rows = list(csv.reader(first.splitlines()))
        self.assertEqual(rows[1][:3], [inventory.INDEX, "", ""])
        self.assertEqual(rows[2][2], "5")
        path.write_bytes(b"other\n")
        self.assertNotEqual(first, inventory.build(self.root, [name]))

    def test_longer_version_is_not_a_match(self):
        for name in ("instalacao.json", "producao.json"):
            (self.root / name).write_bytes((docs.ATLAS / name).read_bytes())
        source = docs.ATLAS / "gpu.json"
        text = source.read_text(encoding="utf8")
        (self.root / source.name).write_text(re.sub(r"\b(v\d+)\b", r"\g<1>0", text), encoding="utf8")
        with patch.object(docs, "ATLAS", self.root):
            with self.assertRaisesRegex(ValueError, "gpu: check motion version"):
                docs.check_versions()

    def test_current_contracts(self):
        docs.check_atlas()
        docs.check_versions()
