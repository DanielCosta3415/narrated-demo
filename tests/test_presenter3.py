"""Regression for the experimental avatar and scene-level permission gate."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from studio import __main__ as core
from studio import consent, portrait
from studio.runner import run


class Presenter(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root/"project"
        self.project.mkdir()
        self.file = self.project/"project.json"
        self.media = self.project/"demo.mp4"
        self.media.write_bytes(b"synthetic")
        self.grant = self.root/"grant.json"
        self.png = self.root/"portrait.png"
        Image.new("RGB", (256,256), "#123456").save(self.png)
        self.doc = core.p.read(Path(core.__file__).with_name("presenter.json"))
        self.doc["voice"] = "Alex"
        core.p.write(self.file,self.doc)
        self.policy = dict(schema_version=1, purpose="local-studio-render", authorized=True,
                           revoked=False, expires_at="2099-01-01T00:00:00Z",
                           project_sha256=core.p.digest(self.file), assets={"demo.mp4":core.p.digest(self.media)},
                           photo=dict(file=self.png.name, sha256=core.p.digest(self.png),
                                      mouth=[128,168,35],eyes=[98,105,158,105]))
        core.p.write(self.grant,self.policy)

    def test_grant_covers_movie_contents(self):
        rights = consent.authorize(self.file,self.grant,self.doc,False,True)
        self.assertEqual(rights["assets"]["demo.mp4"],core.p.digest(self.media))
        self.media.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            consent.authorize(self.file,self.grant,self.doc,False,True)

    def test_schema(self):
        self.assertEqual(core.project(self.file),self.doc)
        for field in (dict(presenter="panel"),dict(presenter="invalid"),dict(overlay={})):
            altered = json.loads(json.dumps(self.doc))
            altered["scenes"][1].update(field)
            core.p.write(self.file,altered)
            with self.assertRaises(ValueError):
                core.project(self.file)

    def test_no_side_effects_without_permission(self):
        self.doc["voice"] = "QwenClone"
        core.p.write(self.file, self.doc)
        runtime = self.root/"runtime.json"
        core.p.write(runtime, {})
        voice, graphics = self.root/"voice", self.root/"graphics"
        voice.mkdir()
        graphics.mkdir()
        consent.local_job(self.file,runtime,self.root/"out",None,voice,graphics,None,None)
        with patch("studio.clone.generate") as generate, \
                self.assertRaisesRegex(ValueError,"Local authorization denied"):
            core.build(self.file,runtime,self.root/"out","libx264",False,
                       avatar_runtime=graphics,voice_lab=voice)
        generate.assert_not_called()
        self.assertFalse((self.root/"out").exists())

    def test_revocation_after_verification(self):
        runtime = self.root/"runtime.json"
        graphics = self.root/"graphics"
        graphics.mkdir()
        core.p.write(runtime,{k:str(self.png) for k in ["ffmpeg","ffprobe","model","voices"]})
        def revoke(_):
            self.policy["revoked"] = True
            core.p.write(self.grant,self.policy)
        def speech(c,scenes,work,*args):
            for name in ("captions.srt","captions.vtt"):
                (work/name).write_text("mock")
            return {"frames":10}
        qa = {"technical":{"decoded_frames":10,"metadata":{"format":{},"streams":[
            {"codec_name":"h264"},{"codec_name":"aac","sample_rate":"48000","channels":1}]}}}
        with patch.object(core.p,"require_tools"), patch.object(core,"narrate",side_effect=speech), \
                patch("studio.portrait.animate"), patch("studio.visual.render_visual",return_value=[]), \
                patch.object(core,"mux"), patch.object(core.p,"validate",return_value=qa), \
                patch.object(core,"verify",side_effect=revoke) as verify, \
                self.assertRaisesRegex(ValueError,"Local authorization denied"):
            core.build(self.file,runtime,self.root/"out","libx264",False,
                       grant=self.grant,avatar_runtime=graphics)
        verify.assert_called_once()
        self.assertFalse((self.root/"out").exists())

    def test_changed_graphics_module(self):
        from studio.doctor import graphics
        (self.root/"unexpected.py").write_text("raise AssertionError")
        with self.assertRaisesRegex(ValueError,"Graphics package"):
            graphics(self.root)

    def test_revocation_before_inference(self):
        self.doc["voice"]="QwenClone"
        (self.root/"project2").mkdir()
        core.p.write(self.file,self.doc)
        runtime = self.root/"runtime.json"
        core.p.write(runtime,{k:str(self.png) for k in ["ffmpeg","ffprobe","model","voices"]})
        with patch("studio.consent.authorize", side_effect=[{},ValueError("revoked")]), \
                patch.object(core.p, "require_tools"), patch.object(core, "prepare", return_value=[]), \
                patch("studio.clone.generate") as gen, self.assertRaisesRegex(ValueError,"revoked"):
            core.build(self.file,runtime,self.root/"out","libx264",False,grant=self.grant,
                       voice_lab=self.root/"project2",avatar_runtime=self.project.parent/"project2")
        gen.assert_not_called()

    def test_network_syntax(self):
        with self.assertRaises(ValueError):
            consent.local_job(self.file,self.file,Path("//remote/share/result"),None,None,None,None,None)

    def test_odd_frame_audio_and_silence(self):
        pcm = np.zeros(9*800,dtype="<i2")
        self.assertEqual(portrait.controls(pcm,9),[(0.,0.)]*5)
        pcm[3200:4800] = (np.sin(np.arange(1600)*.1)*12000).astype("<i2")
        poses = portrait.controls(pcm,9)
        self.assertEqual(np.argmax([j for j,_ in poses]),2)
        with self.assertRaises(ValueError):
            portrait.controls(pcm[:-1],9)

    def test_mesh(self):
        nodes,index = portrait.geometry()
        self.assertTrue(np.isfinite(nodes).all())
        self.assertLess(index.max(),nodes.size//3)
        self.assertEqual(set(nodes[:,:,2].flatten()),{-1,1})

    def test_continuous_aac_after_loudnorm(self):
        runtime=os.environ.get("NARRATED_DEMO_RUNTIME")
        if not runtime:
            self.skipTest("Needs local FFmpeg")
        c=core.p.read(runtime)
        c.update(voice="QwenClone",lufs=-16,true_peak=-1)
        run([c["ffmpeg"],"-v","error","-f","lavfi","-i","color=size=160x90:rate=60",
             "-frames:v","1000",self.root/"visual.mp4"])
        run([c["ffmpeg"],"-v","error","-f","lavfi","-i","sine=frequency=440:sample_rate=48000",
             "-af","atrim=end_sample=800000",self.root/"master.wav"])
        dest=self.root/"test.mp4"
        core.mux(c,self.root,dest)
        rows=core.p.decoded_frames(c,dest,"a:0")
        core.p.check_track_bounds([n/60 for n in range(1000)],60,rows,48000,
                                  dict(speech=[],duration=1000/60))
