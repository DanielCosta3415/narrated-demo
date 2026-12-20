"""Reproduce S16 lexical checks on the two synthetic Studio plans. No timing ground truth."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
import ptbr_motion as motion
import studio
import visemes
import voice_show

# Word positions, zero based. From independent text-only review.
REFERENCE = {
    "85936c2c72c014c2544319664118ff5bb45ee5ce823febbd1054ab3584352770": [
        ([0, 3, 4, 6, 8, 10], [1, 4], [10]), ([1, 4, 6], [2, 6], [6])],
    "83e4b1506b3732c01cde2c9ddc03a0af79edac56cd5f39841c4cc31049b7143b": [
        ([0, 3, 4, 6, 8, 10], [1, 4], [10]), ([1, 4, 6], [2, 6], [6])],
    "8f56431ac2a42f04ea4dcd143d161edff3b009a9f841d7065c1f58527fe07e9a": [
        ([1, 2, 3, 11], [2, 5, 7], [1]), ([2, 6, 10], [0, 4, 14], [8]),
        ([1, 2, 9, 11], [1, 2, 4, 6], [11, 12])],
}


def check(plan, phones):
    signature = studio.digest(plan)
    expected = REFERENCE[signature]
    doc = studio.load(plan)
    for index, (scene, reference) in enumerate(zip(doc["scenes"], expected, strict=True)):
        data, frames, _ = voice_show.take(plan.parent, scene, "Dora")
        peaks = visemes.recognize(phones, np.frombuffer(data, dtype="<i2"))
        events, _ = motion.align(scene["caption"], peaks, round(frames*1000/60))
        for name, words in zip(("MBP", "FV", "AO"), reference, strict=True):
            raw = sum(motion.acoustic(p) == name for _, p in peaks)
            actual = [w for _, _, group, _, w in events if group == name]
            print(index, name, "raw count", raw, "aligned words", actual)
            studio.require(words == actual, "Lexical mismatch")
        studio.require(studio.digest(plan) == signature, "Changed plan")


if __name__ == "__main__":
    check(*map(studio.local, sys.argv[1:]))
