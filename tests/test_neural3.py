"""Local regression tests without model downloads."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from studio import __main__ as core
from studio import neural, portrait_worker
from tools import prepare_liveportrait as provision


class LivePortraitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root/"project.json"
        self.doc = dict(schema_version=3, voice="Dora", presenter_engine="liveportrait",
                        scenes=[dict(kind="slide", id="intro", text="Bom dia.", title="Introdução",
                                     body="Uma cena", presenter="panel", frames=181)])
        core.p.write(self.file, self.doc)

    def test_explicit_provider(self):
        self.assertEqual(core.project(self.file), self.doc)
        self.doc["presenter_engine"] = "fallback"
        core.p.write(self.file, self.doc)
        with self.assertRaises(ValueError):
            core.project(self.file)

    def test_missing_environment_no_fallback(self):
        with patch("studio.portrait.animate") as old, self.assertRaisesRegex(ValueError,"neural provider"):
            core.build(self.file,self.file,self.root/"out","libx264",False)
        old.assert_not_called()

    def test_control_timing(self):
        a = np.zeros(800*181,dtype="<i2")
        moves = neural._poses(a,181,60)
        self.assertEqual(len(moves),91)
        self.assertEqual(moves[0],[1.,0.,0.])
        self.assertEqual(moves[-1],[4.,0.,0.])
        a[3200:4800] = 5000
        self.assertGreater(neural._poses(a,181,0)[2][1],0)
        with self.assertRaises(ValueError):
            neural._poses(a,3601,0)

    def track(self):
        manifest = json.loads(provision.MANIFEST.read_text())
        tl = dict(cuts=[dict(start_frame=0,end_frame=181,portrait=dict(engine="liveportrait",
                       width=512,height=512,fps=30,frames=91))],
                  native=[dict(overlay=dict(fps="30/1",width=512,height=512,corner="panel"))],
                  neural=dict(metrics={"frames":91},code=manifest["code"],weights=manifest["weights"]))
        return tl

    def test_wrong_revision(self):
        for key in ("code", "weights"):
            with self.subTest(key=key):
                tl = self.track()
                tl["neural"][key] = "0"*40
                with self.assertRaisesRegex(ValueError,"revision mismatch"):
                    neural.verify_track(self.doc,tl)

    def test_incomplete_track(self):
        tl = self.track()
        neural.verify_track(self.doc,tl)
        tl["cuts"][0]["portrait"]["frames"] = 90
        with self.assertRaises(ValueError):
            neural.verify_track(self.doc,tl)

    def test_hash_mismatch_blocks_stage_and_install(self):
        tmp = self.root/"tmp"
        tmp.mkdir()
        weights = self.root/"weights"
        weights.mkdir()
        (weights/"appearance_feature_extractor.pth").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            portrait_worker.stage(self.root,tmp)
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            provision.prepare(self.root/"runtime",self.root)
        self.assertFalse((self.root/"runtime").exists())

    def test_cannot_overwrite_existing_assets(self):
        (self.root/"old").write_bytes(b"old")
        with self.assertRaises(ValueError):
            provision.prepare(self.root,self.root)
        self.assertEqual((self.root/"old").read_bytes(),b"old")

    def test_pinned_sources(self):
        manifest = json.loads(provision.MANIFEST.read_text())
        self.assertEqual(len([x for x in manifest["files"] if x.startswith("weights/")]),5)
        for name in manifest["files"]:
            url = provision.url_for(manifest,name)
            revision = manifest["code" if name.startswith("upstream/") else "weights"]
            self.assertIn(revision,url)
            self.assertNotIn("insightface",url.lower())

    def test_block_network_and_shell(self):
        for event in ("socket.connect","socket.sendto","os.system","subprocess.Popen"):
            with self.assertRaises(PermissionError):
                portrait_worker.block(event,())

    def test_worker_cancellation(self):
        with patch("studio.neural.subprocess.Popen") as popen, patch.dict(os.environ,{"DEMO_SECRET":"test"}):
            worker = popen.return_value.__enter__.return_value
            worker.communicate.side_effect = KeyboardInterrupt()
            with self.assertRaises(KeyboardInterrupt):
                neural._launch(self.root,{})
            worker.kill.assert_called_once()
            worker.wait.assert_called_once()
            self.assertNotIn("DEMO_SECRET",popen.call_args.kwargs["env"])
