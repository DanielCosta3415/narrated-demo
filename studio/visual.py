"""Compile fixed-length visual tracks from staged PNG and MP4 assets."""
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .runner import run


def _input(path, video):
    options = ["-protocol_whitelist", "file", "-max_pixels", "8847360"]
    if video:
        options += ["-f", "mov", "-enable_drefs", "0", "-use_absolute_path", "0"]
    else:
        options += ["-f", "png_pipe", "-framerate", "60"]
    return [*options, "-i", path]


def _probe(c, path, video, verify=False):
    fields = "codec_name,width,height,avg_frame_rate,pix_fmt,time_base,duration_ts,nb_read_frames"
    proc = run([c["ffprobe"], "-v", "error", "-of", "json", "-show_entries",
                "stream=" + fields, *(["-count_frames"] if verify else ["-select_streams", "v:0"]),
                *_input(path, video)])
    streams = json.loads(proc.stdout)["streams"]
    if proc.stderr or len(streams) != 1 or streams[0]["codec_name"] != ("h264" if video else "png"):
        raise ValueError("Expected decodable H.264 video or PNG still")
    width, height = streams[0]["width"], streams[0]["height"]
    if not (0 < width <= 4096 and 0 < height <= 4096 and width*height <= 4096*2160):
        raise ValueError("Source exceeds the Studio pixel budget")
    return streams[0]


def _check(c, path, frames):
    s = _probe(c, path, True, verify=True)
    if (s["width"] != c["width"] or s["height"] != c["height"]
            or s["pix_fmt"] != "yuv420p" or s["avg_frame_rate"] != "60/1"
            or s.get("nb_read_frames") != str(frames)
            or Fraction(s["time_base"]) * s.get("duration_ts", 0) != Fraction(frames, 60)):
        raise ValueError("Visual track does not cover the requested frames at 60 fps")


def _overlay(c, layer, count, base, fades):
    corner, start = layer["corner"], layer["in_frame"]
    path = Path(layer["path"])
    if (corner not in ("panel", "top-left", "top-right", "bottom-left", "bottom-right")
            or type(start) is not int or start < 0 or not path.is_absolute()):
        raise ValueError("Invalid overlay")
    src = _probe(c, path, True)
    # Keep the box and margins on even pixels for subsampled chroma.
    w, h = c["width"], c["height"]
    box_w, box_h = w * 3 // 20 * 2, h * 3 // 20 * 2
    mx, my = round(w * .015) * 2, round(h * .015) * 2
    if not box_w or not box_h:
        raise ValueError("Overlay box too small")
    x = str(mx) if corner.endswith("left") else f"W-w-{mx}"
    y = str(my) if corner.startswith("top") else f"H-h-{my}"
    if corner == "panel":
        box_h = box_w = h * 3 // 10 * 2
        x = str(round(w * (1475-324) / 3840) * 2)
        y = "(H-h)/2"
    # Stop when either input ends. _check rejects any missing frames.
    graph = (f"[0:v:0]{','.join(base)}[base];"
             f"[1:v:0]setpts=PTS-STARTPTS,fps=60,trim=start_frame={start}:end_frame={start+count},"
             f"settb=1/60,setpts=N,scale={box_w}:{box_h}:force_original_aspect_ratio=decrease:"
             f"force_divisible_by=2:reset_sar=1[pip];"
             f"[base][pip]overlay=x={x}:y={y}:shortest=1,format=yuv420p"
             + "".join("," + fade for fade in fades) + "[out]")
    args = [*_input(path, True), "-filter_complex", graph, "-map", "[out]"]
    meta = dict(codec=src["codec_name"], width=src["width"], height=src["height"],
                fps=src["avg_frame_rate"], frames=count, corner=corner, in_frame=start)
    return args, meta


def _segment(c, scene, dest, encoder):
    video = scene["kind"] == "video"
    path = Path(scene["path"])
    start, count, fade = scene.get("in_frame", 0), scene["frames"], scene.get("fade", 0)
    if (scene["kind"] not in ("image", "slide", "video") or not path.is_absolute()
            or any(type(n) is not int or n < 0 for n in (start, count, fade))
            or not count or 2 * fade > count or (start and not video)):
        raise ValueError("Invalid visual scene")
    src = _probe(c, path, video)
    w, h = c["width"], c["height"]
    filters = ["setpts=PTS-STARTPTS", "fps=60",
               f"trim=start_frame={start}:end_frame={start + count}"] if video else [
                   "loop=loop=-1:size=1:start=0", f"trim=end_frame={count}"]
    filters += ["settb=1/60", "setpts=N",
                f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2:reset_sar=1",
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black", "format=yuv420p"]
    fades = [f"fade=in:s=0:n={fade}", f"fade=out:s={count - fade}:n={fade}"] if fade else []
    meta = dict(codec=src["codec_name"], width=src["width"], height=src["height"],
                fps=src["avg_frame_rate"] if video else None, frames=count)
    if "overlay" in scene:
        mapping, meta["overlay"] = _overlay(c, scene["overlay"], count, filters, fades)
    else:
        mapping = ["-map", "0:v:0", "-vf", ",".join(filters + fades)]
    opts = ["-preset", "fast", "-crf", "18"] if encoder == "libx264" else ["-cq", "18"]
    run([c["ffmpeg"], "-nostdin", "-v", "error", "-xerror", *_input(path, video),
         *mapping, "-an", "-map_metadata", "-1", "-map_chapters", "-1",
         "-fps_mode", "passthrough", "-bf", "0",
         "-c:v", encoder, *opts, "-video_track_timescale", "60000", dest])
    _check(c, dest, count)
    return meta


def render_visual(c, scenes, work, encoder):
    """Validate each encoded segment before concatenating, without padding short video."""
    if (encoder not in ("libx264", "h264_nvenc") or not scenes
            or any(type(n) is not int or n <= 0 or n % 2 for n in (c["width"], c["height"]))):
        raise ValueError("Invalid visual output profile")
    with TemporaryDirectory(dir=work) as tmp:
        root = Path(tmp)
        parts = [root / f"{i}.mp4" for i in range(len(scenes))]
        metadata = [_segment(c, scene, path, encoder) for scene, path in zip(scenes, parts)]
        result = parts[0]
        if len(parts) > 1:
            # Only generated basenames enter the manifest, never user paths.
            manifest = root / "list.txt"
            # FFmpeg concat uses microseconds. Round absolute boundaries to avoid drift.
            entries = []
            total = previous = 0
            for part, row in zip(parts, metadata):
                total += row["frames"]
                boundary = round(total * 1_000_000 / 60)
                entries.append(f"file {part.name}\nduration {(boundary - previous)/1e6:.6f}\n")
                previous = boundary
            manifest.write_text("".join(entries), encoding="ascii")
            result = root / "joined.mp4"
            run([c["ffmpeg"], "-nostdin", "-v", "error", "-xerror",
                 "-protocol_whitelist", "file", "-f", "concat", "-safe", "1",
                 "-i", manifest.name, "-map", "0:v:0", "-an", "-c:v", "copy",
                 "-video_track_timescale", "60000", result.name], cwd=root)
            _check(c, result, sum(row["frames"] for row in metadata))
        result.replace(Path(work) / "visual.mp4")
    return metadata
