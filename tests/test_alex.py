"""Profile parity through PT-BR staging, with no models or media tools."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import ptbr_show as show
import studio
import voice_clone as voice


PORTRAITS = {
    "Dora": "1f7b285f229debfa626144adf5193564ee66fb2a37a3d2f833a1f59fb5c0dfe1",
    "Alex": "3116792ab58444cc7ed7b98b44ec672428f0b9f8643479bbd8fa3fbc16bbacfa",
}


def plan_for(root, profile, speaker):
    take = root/"take"
    take.mkdir()
    audio = take/"narration.wav"
    with wave.open(str(audio), "wb") as stream:
        stream.setparams((1, 2, 48000, 0, "NONE", ""))
        stream.writeframes(bytes(135*1600))
    caption = "Posso confirmar? Sim."
    record = take/"voice.json"
    studio.save(record, dict(schema_version=1, synthetic_only=True, profile=speaker,
                model_lock=studio.digest(voice.MODEL), adapter_sha256=studio.digest(voice.__file__),
                script_sha256=hashlib.sha256(caption.encode()).hexdigest(),
                audio_sha256=studio.digest(audio), frames=135))
    slide = root/"slide.png"
    slide.write_bytes(b"sample")
    scene = dict(caption=caption, take=take.name, take_sha256=studio.digest(record), source=slide.name)
    plan = root/"plan.json"
    studio.save(plan, dict(schema_version=1, profile=profile, scenes=[scene]))
    return plan, [studio.digest(slide)]


def analyze(project, phones):
    # One question and an isolated stressed answer, followed by the default 15-frame pause.
    events = [[ms, "a", "A", "ctc", word] for ms, word in
              [(300, 0), (650, 0), (920, 1), (1232, 1), (1812, 2), (1892, 2)]]
    tracks = [dict(start_frame=0, duration_ms=2250, events=events, questions=[1232])]
    cues = [(.6, .1, .4, .3, 0., 0., .3, .5, 0., .2)]*75
    cues[54:59] = [(*cues[0][:8], .85, .2)]*5
    return tracks, cues, 150


def render(project, source, runtime):
    source.mkdir()
    audio = studio.digest(project.parent/"speech.wav")
    studio.save(source/"manifest.json", dict(audio_asset=0, assets=[dict(sha256=audio)]))


def compose(source, manifest, signature, host, output, runtime, frames, receipt, info, neural):
    output.mkdir()
    studio.save(output/"manifest.json", dict(receipt=receipt))


class ProfileParity(unittest.TestCase):
    def build(self, profile, speaker, **options):
        motion = []

        def encode(host, tools, models, photo, cues, device, driver, volume):
            self.assertEqual(photo, profile.encode())
            self.assertEqual(len(cues), 75)
            for i, cue in enumerate(cues):
                delta = np.zeros((1, 21, 3))
                pose = driver(i/30, cue, delta)
                motion.append((*cue, *pose, *delta.ravel()))
            video = host/"presenter.mp4"
            video.write_bytes(b"video")
            return video

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            plan, visuals = plan_for(root, profile, speaker)
            output = root/"result"
            portrait = root/"portrait.png"
            with (patch.object(show.face, "checked", return_value=profile.encode()) as checked,
                  patch.object(studio, "tools"), patch.object(studio, "verify"),
                  patch.object(studio, "build", render), patch.object(show, "analyze", analyze),
                  patch.object(show.face, "encode", encode), patch.object(show.hybrid, "_compose", compose)):
                try:
                    show.build(plan, studio.digest(plan), root, root, portrait, output, root, 0,
                               visuals=visuals, **options)
                finally:
                    self.assertFalse(list(root.glob(".ptbr-*")))
                    if speaker != profile:
                        self.assertFalse(output.exists())
                        self.assertFalse(motion)
                checked.assert_called_once_with(portrait, PORTRAITS[profile], 3_000_000)
            info = studio.load(output/"host/presenter.json")
            self.assertEqual(info["schema_version"], 1)
            self.assertEqual(info["kind"], f"synthetic_{profile.lower()}_ptbr")
            self.assertEqual(info["portrait_sha256"], PORTRAITS[profile])
            self.assertEqual(info["audio_sha256"], studio.digest(output/"speech.wav"))
            self.assertEqual(info["takes"], [studio.digest(root/"take/voice.json")])
            return info, motion

    def test_shared_direction(self):
        for flags, expected in [
            ("", "script_ctc_ptbr_v2"), ("gestures", "ptbr_shoulders_v1"),
            ("cadence", "ptbr_cadence_v1"), ("dialogue", "ptbr_dialogue_v1"),
            ("replies", "ptbr_replies_v1"), ("posture", "ptbr_cadence_v1"),
            ("smooth", "ptbr_cadence_v1"), ("recovery", "ptbr_cadence_v1"),
            ("emphasis", "ptbr_cadence_v1"), ("replies smooth", "ptbr_replies_v1"),
        ]:
            with self.subTest(flags=flags):
                options = dict.fromkeys(flags.split(), True)
                dora, first = self.build("Dora", "Dora", **options)
                alex, second = self.build("Alex", "Alex", **options)
                self.assertEqual(dora.keys(), alex.keys())
                self.assertEqual(dora["motion"], expected)
                self.assertEqual(alex["motion"], expected)
                layers = ["posture", "continuity", "recovery", "emphasis"]
                depth = {"posture": 1, "smooth": 2, "recovery": 3, "emphasis": 4}
                enabled = layers[:depth.get(flags.split()[-1] if flags else "", 0)]
                for field in layers:
                    self.assertEqual(field in alex, field in enabled)
                    if field in enabled:
                        self.assertEqual(dora[field], alex[field])
                        self.assertEqual(dora[field+"_sha256"], alex[field+"_sha256"])
                np.testing.assert_array_equal(first, second)

    def test_mismatched_take_is_not_published(self):
        for profile, speaker in (("Dora", "Alex"), ("Alex", "Dora")):
            with self.subTest(profile=profile), self.assertRaisesRegex(ValueError, "Stale voice"):
                self.build(profile, speaker)

    def test_incompatible_directions(self):
        for mode in ("gestures", "dialogue", "replies"):
            for option in ("emphasis", "recovery", "cadence"):
                with self.subTest(mode=mode, option=option), self.assertRaises(ValueError):
                    show.build(*([None]*8), **{mode: True, option: True})
