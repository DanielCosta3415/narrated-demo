"""Offline PT-BR caption vs ASR word alignment. Output may contain private text."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins/narrated-demo/app"))
from studio import digest, fields, load, local, require
import host_profiles
import voice_asr
import voice_clone


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text.casefold()))


def compare(reference, transcript):
    """Levenshtein with deterministic backtracking: diagonal, omission, insertion."""
    a, b = words(reference), words(transcript)
    n, m = len(a), len(b)
    require(0 < n <= 1920 and m <= 1920, "Invalid word count")
    costs = [list(range(m+1))]
    for i, left in enumerate(a, 1):
        prev = costs[-1]
        row = [i]
        for j, right in enumerate(b, 1):
            row.append(min(prev[j-1] + (left != right), prev[j]+1, row[-1]+1))
        costs.append(row)

    i, j = n, m
    edits = []
    counts = dict(substitutions=0, omissions=0, insertions=0)
    while i or j:
        if i and j and costs[i][j] == costs[i-1][j-1] + (a[i-1] != b[j-1]):
            i, j = i-1, j-1
            if a[i] == b[j]:
                continue
            op = "substitutions"
        elif i and costs[i][j] == costs[i-1][j]+1:
            i -= 1
            op = "omissions"
        else:
            j -= 1
            op = "insertions"
        counts[op] += 1
        edits.append(dict(operation=op, reference_index=i, asr_index=j,
                          reference=None if op == "insertions" else a[i],
                          asr=None if op == "omissions" else b[j]))
    return dict(reference_words=n, asr_words=m, edit_distance=costs[n][m],
                wer=costs[n][m]/n, edits=edits[::-1], **counts)


def review_points(scenes, tracks, edits):
    """Locate reference-side ASR differences, without inventing insertion times."""
    import ptbr_motion
    locations = []
    for scene_no, (scene, track) in enumerate(zip(scenes, tracks, strict=True), 1):
        tokens = words(scene["caption"])
        lexicon, _ = ptbr_motion.lexicon(scene["caption"])
        if tokens != [w.rstrip("?!") for w in lexicon]:
            # The lexical score also accepts foreign words. Never guess
            # their word indices or shift the anchors in later scenes.
            locations.extend([None]*len(tokens))
            continue
        start = track["start_frame"]*1000/60
        anchors = [[] for _ in tokens]
        for ms, _, _, source, word in track["events"]:
            require(0 <= word < len(tokens) and 0 <= ms < track["duration_ms"], "Bad event")
            if source == "ctc":
                anchors[word].append(round(start+ms))
        for i, times in enumerate(anchors):
            locations.append(dict(scene=scene_no, word=i+1,
                                  first_ctc_ms=min(times) if times else None,
                                  last_ctc_ms=max(times) if times else None))
    return [None if edit["operation"] == "insertions" else locations[edit["reference_index"]]
            for edit in edits]


def pinned(path, expected):
    path = local(path)
    require(path.is_file() and path.stat().st_size <= 65536 and digest(path) == expected,
            "Unexpected JSON receipt or input")
    doc = load(path)
    require(digest(path) == expected, "Input changed")
    return doc


def check(plan, plan_hash, folder, asr, asr_hash):
    doc = pinned(plan, plan_hash)
    draft = pinned(asr, asr_hash)
    folder = local(folder)
    show = load(local(folder/"show.json"))
    manifest = pinned(folder/"delivery/manifest.json", show["delivery"])
    host = pinned(folder/"host/presenter.json", manifest["presenter_manifest"])
    require(all(type(d["schema_version"]) is int and d["schema_version"] == 1
                for d in (doc, draft, show, manifest, host)), "Unsupported schema")
    fields(doc, ("schema_version", "profile", "scenes"))
    scenes = doc["scenes"]
    require(doc["profile"] in voice_clone.PROFILES and type(scenes) is list
            and 1 <= len(scenes) <= 12, "Invalid plan")
    require(manifest["host"] == host and show["plan_sha256"] == host["plan_sha256"] == plan_hash
            and host["takes"] == [s["take_sha256"] for s in scenes], "Unrelated plan or host")
    require(host_profiles.from_receipt(host).name == doc["profile"], "Wrong presenter profile")
    reference = " ".join(voice_clone.script(s["caption"]) for s in scenes)
    wav = local(folder/"speech.wav")
    samples = len(voice_asr.check_wav(wav))//2
    duration = round(samples/48)
    audio_hash = digest(wav)
    require(host["sample_rate"] == 48000 and host["audio_samples"] == samples
            and host["audio_sha256"] == audio_hash == draft["audio_sha256"]
            and type(draft["duration_ms"]) is int and draft["duration_ms"] == duration,
            "Unrelated master or duration")
    lock = load(local(voice_asr.LOCK))
    require(draft["language"] == "pt" and draft["status"] == "review_required"
            and draft["adapter_sha256"] == digest(voice_asr.__file__)
            and draft["model"] == lock["model"] and draft["revision"] == lock["revision"],
            "Unexpected ASR adapter or model")
    segments = draft["segments"]
    require(type(segments) is list and segments, "No transcript")
    last = 0
    for segment in segments:
        start, end, text = segment["start_ms"], segment["end_ms"], segment["text"]
        require(type(start) is type(end) is int and last <= start < end <= duration
                and type(text) is str and text.isprintable() and text.strip(), "Invalid segment")
        last = end
    report = compare(reference, " ".join(s["text"] for s in segments))
    if "phones_sha256" in host:
        import ptbr_show
        path = local(folder/"host/phones.json")
        require(digest(path) == host["phones_sha256"], "Wrong phonetic track")
        record = ptbr_show.read_track(path)
        require(digest(path) == host["phones_sha256"] and record["timebase"] == 60
                and record["audio_sha256"] == audio_hash
                and record["plan_sha256"] == plan_hash, "Unrelated phonetic track")
        report["review_points"] = review_points(scenes, record["tracks"], report["edits"])
    return dict(status="review_required", note="Divergência ASR. A dicção exige revisão auditiva.",
                plan_sha256=plan_hash, asr_sha256=asr_hash, audio_sha256=audio_hash,
                delivery_sha256=show["delivery"], model=draft["model"], revision=draft["revision"],
                **report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("plan", "plan_hash", "folder", "asr", "asr_hash"):
        parser.add_argument(key)
    try:
        print(json.dumps(check(**vars(parser.parse_args())), indent=2))
    except (ValueError, OSError, TypeError, EOFError, KeyError, wave.Error, RecursionError) as exc:
        sys.exit(f"Comparison unavailable ({type(exc).__name__})")
