"""Join completed, trusted, unprotected Studio chapters offline on one 60 fps clock."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile

from . import __main__ as studio
from .consent import plain_local, _local
from .runner import run

p = studio.p
require = studio.require
MAX_FRAMES = 60 * 3600
FILES = {"final.mp4", "timeline.json", "qa.json", "captions.srt", "captions.vtt"}


def clock(chapters):
    """Apply one integer sample offset per chapter, independent of AAC padding."""
    cursor, cuts, rows = 0, [], []
    for info, tl in chapters:
        count = tl["frames"]
        require(type(count) is int and 0 < count <= 18000 and cursor + count <= MAX_FRAMES
                and (tl["fps"], tl["sample_rate"], tl["channels"]) == (60, 48000, 1)
                and tl["speech"] and tl["speech"] == tl["captions"], "Invalid chapter duration or clock")
        cuts.append(dict(info, start_frame=cursor, end_frame=cursor+count))
        end = 0
        for row in tl["speech"]:
            first, length = row["start_sample"], row["samples"]
            require(type(first) is type(length) is int and length > 0 and end <= first
                    and first+length <= count*800 and studio.label(row["text"], 240),
                    "Invalid speech window")
            end = first + length
            offset = cursor*800
            rows.append(dict(text=row["text"], start_sample=offset+first, samples=length,
                             start=(offset+first)/48000, end=(offset+end)/48000))
        cursor += count
    require(2 <= len(cuts) <= 60, "Supply 2 to 60 chapters")
    return dict(schema_version=1, fps=60, sample_rate=48000, channels=1, parts=[],
                duration=cursor/60, frames=cursor, chapters=cuts, speech=rows, captions=rows)


def inspect(folder):
    plain_local(folder, directory=True)
    for name in FILES | {"project.json", "receipt.json"}:
        plain_local(folder/name)
    doc = p.read(folder/"project.json")
    require(doc["voice"] in ("Dora", "Alex") and not any("presenter" in s for s in doc["scenes"]),
            "Only unprotected Kokoro chapters are eligible")
    studio.verify(folder)
    receipt = p.read(folder/"receipt.json")
    tl = p.read(folder/"timeline.json")
    require("neural" not in tl and all("portrait" not in c for c in tl["cuts"]),
            "Protected media cannot be reused")
    tech = p.read(folder/"qa.json")["technical"]
    video, audio = tech["metadata"]["streams"]
    require(video["codec_name"] == "h264" and video["avg_frame_rate"] == "60/1"
            and audio["codec_name"] == "aac" and audio["sample_rate"] == "48000"
            and audio["channels"] == 1 and tl["frames"] == tech["decoded_frames"],
            "Incompatible chapter media")
    profile = (video["width"], video["height"], video["pix_fmt"], receipt["encoder"])
    return profile, dict(voice=doc["voice"], receipt_sha256=p.digest(folder/"receipt.json"),
                         video_sha256=receipt["files"]["final.mp4"]), tl


def verify(folder):
    plain_local(folder, directory=True)
    plain_local(folder/"book.json")
    receipt = p.read(folder/"book.json")
    require(receipt["schema_version"] == 1 and set(receipt["files"]) == FILES, "Incomplete book")
    for name in FILES:
        plain_local(folder/name)
        require(p.digest(folder/name) == receipt["files"][name], "Changed book file")
    tl, qa = p.read(folder/"timeline.json"), p.read(folder/"qa.json")
    require(qa["technical"]["status"] == "pass" and qa["technical"]["decoded_frames"] == tl["frames"]
            and qa["sha256"] == receipt["files"]["final.mp4"] and qa["timeline_sha256"] == p.signature(tl),
            "Book verification failed")


def assemble(folders, runtime, out):
    require(2 <= len(folders) <= 60, "Supply 2 to 60 trusted chapters")
    _local(out)
    plain_local(out.parent, directory=True)
    plain_local(runtime)
    require(not os.path.lexists(out) and all(not out.is_relative_to(f) for f in folders),
            "Choose a new output outside the chapters")
    sources = {f: inspect(f) for f in dict.fromkeys(folders)}
    profiles = {v[0] for v in sources.values()}
    require(len(profiles) == 1, "Use the same resolution, pixel format and encoder")
    width, height, _, _ = profiles.pop()
    tl = clock([sources[f][1:] for f in folders])
    rt = p.read(runtime)
    c = dict(ffmpeg=rt["ffmpeg"], ffprobe=rt["ffprobe"], width=width, height=height,
             fps=60, lufs=-16, true_peak=-1)
    for key in ("ffmpeg", "ffprobe"):
        plain_local(Path(c[key]))
    ff = [c["ffmpeg"], "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file"]
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        dest = work/"delivery"
        dest.mkdir()
        ids = {}
        # Demux once per distinct input. Concatenate PCM without AAC priming packets.
        for i, (folder, (_, info, track)) in enumerate(sources.items()):
            ids[folder] = i
            local = work/f"{i}.mp4"
            shutil.copyfile(folder/"final.mp4", local)
            require(p.digest(local) == info["video_sha256"], "Chapter changed")
            samples = track["frames"]*800
            run([*ff, "-i", local, "-map", "0:v:0", "-c:v", "copy", "-an", work/f"v{i}.mp4",
                 "-map", "0:a:0", "-af", f"atrim=end_sample={samples}", "-f", "s16le", work/f"{i}.pcm"])
            require((work/f"{i}.pcm").stat().st_size == samples*2, "Chapter audio is short")
        entries, previous = [], 0
        with (work/"master.pcm").open("xb") as master:
            for folder, cut in zip(folders, tl["chapters"], strict=True):
                i = ids[folder]
                boundary = round(cut["end_frame"]*1_000_000/60)
                entries.append(f"file v{i}.mp4\nduration {(boundary-previous)/1e6:.6f}\n")
                previous = boundary
                with (work/f"{i}.pcm").open("rb") as stream:
                    shutil.copyfileobj(stream, master)
        (work/"list.txt").write_text("".join(entries), encoding="ascii")
        video = dest/"final.mp4"
        run([*ff, "-f", "concat", "-safe", "1", "-i", work/"list.txt",
             "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", work/"master.pcm",
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-video_track_timescale", "60000", "-movflags", "+faststart", video], timeout=900)
        for vtt, name in ((True, "captions.vtt"), (False, "captions.srt")):
            text = "WEBVTT\n\n" if vtt else ""
            for i, row in enumerate(tl["speech"], 1):
                text += f"{i}\n{p.stamp(row['start'],vtt)} --> {p.stamp(row['end'],vtt)}\n{row['text']}\n\n"
            (dest/name).write_text(text, encoding="utf8")
        # A separate instance keeps long decode budgets out of regular Studio jobs.
        pipeline = studio.importlib.util.module_from_spec(studio.spec)
        studio.spec.loader.exec_module(pipeline)
        pipeline.execute = lambda args, cwd=None: run(args, cwd=cwd, timeout=900)
        qa = pipeline.validate(c, video, tl, dest/"qa.json")
        qa["output"] = qa["technical"]["metadata"]["format"]["filename"] = video.name
        p.write(dest/"qa.json", qa)
        p.write(dest/"timeline.json", tl)
        p.write(dest/"book.json", dict(schema_version=1, files={f:p.digest(dest/f) for f in sorted(FILES)}))
        verify(dest)
        require(not os.path.lexists(out), "Output appeared during assembly")
        dest.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    path = lambda value: Path(os.path.abspath(value))
    parser.add_argument("folders", nargs="*", type=path)
    for opt in ("runtime", "out", "verify"):
        parser.add_argument("--"+opt, type=path)
    args = parser.parse_args()
    if args.verify and not (args.runtime or args.out or args.folders):
        verify(args.verify)
    elif args.out and args.runtime and not args.verify:
        assemble(args.folders, args.runtime, args.out)
    else:
        parser.error("Use --runtime FILE --out NEW FOLDER ... or --verify BOOK")
    print("Chapter receipt verified")


if __name__ == "__main__":
    main()
