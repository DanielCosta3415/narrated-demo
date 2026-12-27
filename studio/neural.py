"""Offline neural presenter. The trusted operator supplies both local environments."""
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave
from io import BytesIO

from .clone import _vclibs
from .consent import plain_local
from .portrait import controls
from . import visemes
from .estimated import ALIGNMENT as ESTIMATED
from .runner import run

SIDE = 512
LIMIT = 3600
WINDOW = 1800
ACOUSTIC_LAM = "qwen-acoustic-lam-v1"


def _poses(samples, count, offset, levels=None):
    import numpy as np
    if not 1 <= count <= LIMIT:
        raise ValueError("Neural scenes are limited to 60 seconds")
    moves = controls(samples, count)
    # Gate the smoothed drive in silence. Use a smaller aperture on unvoiced consonants.
    raw = samples.astype("f4") / 32768
    if count % 2:
        raw = np.pad(raw, (0,800))
    rms = np.sqrt(np.mean(raw.reshape(-1,1600)**2, axis=1))
    if levels is not None:
        levels.extend(rms.tolist())
    result = []
    for i, (jaw, rounding) in enumerate(moves):
        level = min(1., float(rms[i])/.015)
        result.append([offset/60+i/30, min(.94,float(jaw)*(.42+.58*level)), float(rounding)])
    return result


def _launch(job, request):
    args = [sys._base_executable, "-I", "-B", "-S",
            str(Path(__file__).with_name("portrait_worker.py").resolve())]
    allowed = {"SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "PROGRAMFILES", "PROGRAMDATA",
               "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "LOCALAPPDATA", "PATH"}
    env = {k:v for k,v in os.environ.items() if k.upper() in allowed}
    env.update(TEMP=str(job), TMP=str(job), USERPROFILE=str(job), TORCH_HOME=str(job))
    with subprocess.Popen(args, cwd=job, env=env, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            proc.communicate(json.dumps(request, allow_nan=False).encode(),timeout=600)
        except BaseException:
            proc.kill()
            proc.wait()
            raise
        if proc.returncode == 75:
            raise MemoryError("Insufficient CUDA memory for this window")
        if proc.returncode:
            raise RuntimeError(f"Neural renderer failed ({proc.returncode}). Check CUDA and the local manifest")
    metrics = json.loads((job/"metrics.json").read_text())
    total = sum(map(len,request["scenes"]))
    fields = {"load_seconds","render_seconds","peak_allocated_mib","peak_reserved_mib"}
    if (set(metrics) != fields | {"gpu","frames"} or type(metrics["gpu"]) is not str
            or metrics["frames"] != total or any(type(metrics[k]) not in (int,float)
            or not math.isfinite(metrics[k]) or metrics[k] < 0 for k in fields)):
        raise ValueError("Invalid neural renderer response")
    return metrics


def windows(poses):
    """Bound raw storage without changing frame parity or the global clock."""
    start = used = 0
    for i, group in enumerate(poses):
        if not 0 < len(group) <= WINDOW:
            raise ValueError("Unsupported scene length")
        if used + len(group) > WINDOW:
            yield start,i
            start,used = i,0
        used += len(group)
    if used:
        yield start,len(poses)


def accents(poses, levels):
    """Select prominent syllables across contiguous scenes, before GPU batching."""
    if len(poses) != len(levels):
        raise ValueError("Missing speech levels")
    start = 0
    for i in range(1,len(poses)):
        # Odd-length scenes can shorten the last step but never lengthen it.
        if poses[i][0]-poses[i-1][0] > 1/30+1e-8:
            _accent_run(poses[start:i],levels[start:i])
            start = i
    _accent_run(poses[start:],levels[start:])


def _accent_run(poses, levels):
    peaks = []
    for i,(pose,level) in enumerate(zip(poses,levels)):
        t,jaw,_ = pose
        if jaw < .16 or level < .012:
            continue
        neighbors = [levels[j] for j in range(max(0,i-9),min(len(poses),i+10))
                     if abs(poses[j][0]-t) < .31]
        contrast = 1-sum(neighbors)/(len(neighbors)*level)
        if level < max(neighbors) or contrast < .18:
            continue
        weight = min(1.,(.32+.88*contrast)*min(1.,level/.055))
        if peaks and t-peaks[-1][0] < .94:
            if weight <= peaks[-1][1]:
                continue
            peaks.pop()
        peaks.append((t,weight))
    for pose in poses:
        t = pose[0]
        brow = nod = 0.
        for center,weight in peaks:
            dt = t-center
            if abs(dt) < .65:
                # The brow anticipates speech. The head follows, then settles.
                brow = max(brow,weight*math.exp(-((dt+.085)/(.11 if dt < -.085 else .19))**2))
                nod = max(nod,weight*math.exp(-((dt-.075)/.16)**2))
        pose.extend((brow,nod))


def settle(poses, limits=None):
    """Reduce single-pose flicker without interpolating across a lip closure."""
    if limits is not None and len(limits) != len(poses):
        raise ValueError("Missing viseme contact limits")
    original = [(p[1],p[2]) for p in poses]
    for i in range(1,len(poses)-1):
        left,center,right = original[i-1:i+2]
        if center[0] == 0:
            poses[i][2] = 0.
            continue
        # Keep the peak of a short, isolated vowel and leave all timestamps intact.
        if min(left[0],right[0]) > 0:
            # Preserve narrow /o/ and /u/ peaks without amplifying weak LAM noise.
            peak = max(0.,center[1]-max(left[1],right[1]))
            peak *= min(1.,max(0.,(center[1]-.34)/.46))
            for k,alpha in enumerate((.16,.21-.13*peak)):
                poses[i][k+1] = (1-2*alpha)*center[k]+alpha*(left[k]+right[k])
    # LAM and smoothing must not erase a labiodental contact or open a pause.
    if limits is not None:
        for pose,(jaw,rounding) in zip(poses,limits,strict=True):
            pose[1] = min(pose[1],jaw)
            pose[2] = min(pose[2],rounding)


def render_window(folder, source, request, batch, authorized):
    """Retry only CUDA OOM, in a fresh worker, without reusing partial RGB."""
    for size in ((2, 1) if batch is None else (batch,)):
        if not authorized():
            raise ValueError("Permission changed")
        job = folder / str(size)
        job.mkdir()
        (job/"source.rgb").write_bytes(source)
        try:
            record = _launch(job, dict(request, batch=size))
        except MemoryError:
            if batch is not None or size == 1:
                raise
            shutil.rmtree(job)
            continue
        if not authorized():
            raise ValueError("Permission changed")
        return job, record, size


def animate(c, scenes, tl, rights, lab, work, encoder, packages,
            lam_runtime=None, batch=2, authorized=lambda: True):
    import numpy as np
    from PIL import Image
    plain_local(packages/"torch", directory=True)
    jobs = [(i,s,cut) for i,(s,cut) in enumerate(zip(scenes,tl["cuts"],strict=True))
            if "presenter" in s]
    poses, reports, levels = [], [], []
    seed = 4051 if c["voice"]=="Dora" else 8093
    driver = None
    if lam_runtime is not None:
        from .lam import Driver
        driver = Driver(lam_runtime)
    with wave.open(str(work/"master.wav")) as audio:
        if audio.getparams()[:3] != (1,2,48000):
            raise ValueError("Neural renderer requires 48 kHz PCM16")
        for index,scene,cut in jobs:
            audio.setpos(cut["start_frame"]*800)
            pcm = np.frombuffer(audio.readframes(scene["frames"]*800),dtype="<i2")
            track = _poses(pcm,scene["frames"],cut["start_frame"],levels)
            limits = None
            if "visemes" in cut:
                speech = tl["speech"][index]
                visemes.validate(cut["visemes"],speech["samples"])
                limits = []
                visemes.articulate(track,cut["visemes"],speech["start_sample"]-cut["start_frame"]*800,
                                   limits=limits)
            if driver is not None:
                reports.append(driver.apply(pcm,track,acoustic=c["voice"]=="QwenClone"))
            settle(track,limits)
            poses.append(track)
    del driver
    if not poses or tl["frames"] > 18000:
        raise ValueError("Invalid presentation duration")
    accents([p for track in poses for p in track],levels)
    with Image.open(BytesIO(rights["photo"]), formats=["PNG"]) as photo:
        source = photo.convert("RGB").resize((256,256),Image.Resampling.LANCZOS).tobytes()
    dll = _vclibs()
    records, batches = [], []
    for lo,hi in windows(poses):
        section = poses[lo:hi]
        size = sum(map(len,section))*SIDE**2*3
        if not authorized() or shutil.disk_usage(work).free < size + 512*1024**2:
            raise ValueError("Check permission and available disk before rendering")
        with tempfile.TemporaryDirectory(dir=work) as folder:
            request = dict(dll=dll, lab=str(lab), packages=str(packages), scenes=section, seed=seed)
            job, record, used = render_window(Path(folder), source, request, batch, authorized)
            if batch is None and used == 1:
                batch = 1
            records.append(record)
            batches.append(used)
            for n,(i,scene,cut) in enumerate(jobs[lo:hi]):
                raw = job/f"frames{n}.rgb"
                count = len(section[n])
                if raw.is_symlink() or raw.stat().st_size != SIDE**2*3*count:
                    raise ValueError("Incomplete neural video")
                clip = work/f"live{i}.mp4"
                run([c["ffmpeg"],"-nostdin","-v","error","-xerror","-f","rawvideo","-pix_fmt","rgb24",
                     "-s",f"{SIDE}x{SIDE}","-r","30","-i",raw,"-an","-c:v",encoder,
                     "-bf","0","-pix_fmt","yuv420p",clip])
                scene["overlay"] = dict(path=clip,corner=scene["presenter"],in_frame=0)
                cut["portrait"] = dict(engine="liveportrait",fps=30,width=SIDE,height=SIDE,frames=count)
    metrics = dict(gpu=records[0]["gpu"], window_batches=batches)
    for key in ("frames","load_seconds","render_seconds","peak_allocated_mib","peak_reserved_mib"):
        reduce_metric = max if key.startswith("peak") else sum
        metrics[key] = reduce_metric(r[key] for r in records)
    manifest = json.loads(Path(__file__).with_name("liveportrait.json").read_text())
    tl["neural"] = dict(code=manifest["code"],weights=manifest["weights"],metrics=metrics,
                        motion=dict(version=8,seed=seed,batch=min(batches),windows=len(records)))
    if reports:
        tl["neural"]["lam"] = reports
        if c["voice"] == "QwenClone":
            tl["neural"]["alignment"] = ACOUSTIC_LAM
    if any("visemes" in cut for cut in tl["cuts"]):
        tl["neural"]["alignment"] = ESTIMATED if c["voice"] == "QwenClone" else "kokoro-visemes-v1"


def _verify_acoustic_clock(doc, tl):
    """Verify sample boundaries even across non-presenter scenes and odd cuts."""
    if (doc["voice"] != "QwenClone" or "lam" not in tl["neural"]
            or type(tl.get("channels")) is not int or tl["channels"] != 1
            or type(tl.get("speech")) is not list or type(tl.get("frames")) is not int):
        raise ValueError("Invalid acoustic alignment")
    cursor = 0
    for scene,cut,row in zip(doc["scenes"],tl["cuts"],tl["speech"],strict=True):
        if (type(row) is not dict or type(cut) is not dict or type(scene) is not dict
                or type(scene.get("frames")) is not int or not 30 <= scene["frames"] <= LIMIT
                or scene.get("kind") not in ("slide","image","video")):
            raise ValueError("Invalid acoustic scene")
        start = (cursor+6)*800
        count = row.get("samples")
        if (type(count) is not int or count <= 0 or type(row.get("start_sample")) is not int
                or row["start_sample"] != start or type(row.get("start")) is not float
                or type(row.get("end")) is not float or row["start"] != start/48000
                or row.get("end") != (start+count)/48000 or row.get("id") != scene["id"]
                or cut.get("id") != scene["id"] or type(cut.get("start_frame")) is not int
                or cut["start_frame"] != cursor or type(cut.get("end_frame")) is not int):
            raise ValueError("Invalid acoustic alignment clock")
        minimum = (count+799)//800 + 12
        if scene["kind"] == "video" and minimum > scene["frames"]:
            raise ValueError("Invalid acoustic video length")
        cursor += max(scene["frames"],minimum)
        if cut["end_frame"] != cursor or cursor > 18000:
            raise ValueError("Invalid acoustic scene duration")
    if tl["frames"] != cursor or type(tl.get("duration")) is not float or tl["duration"] != cursor/60:
        raise ValueError("Invalid acoustic track duration")


def verify_track(doc, tl):
    manifest = json.loads(Path(__file__).with_name("liveportrait.json").read_text())
    if any(tl["neural"].get(key) != manifest[key] for key in ("code", "weights")):
        raise ValueError("Neural revision mismatch")
    total = 0
    estimated = tl["neural"].get("alignment") == ESTIMATED
    aligned = estimated or tl["neural"].get("alignment") == "kokoro-visemes-v1"
    acoustic = tl["neural"].get("alignment") == ACOUSTIC_LAM
    if "alignment" in tl["neural"]:
        if tl.get("sample_rate") != 48000 or tl.get("fps") != 60:
            raise ValueError("Invalid neural alignment rate")
        if acoustic or estimated:
            _verify_acoustic_clock(doc,tl)
        elif not aligned or doc["voice"] not in ("Dora","Alex"):
            raise ValueError("Invalid neural alignment")
    for i,(scene, cut, media) in enumerate(zip(doc["scenes"],tl["cuts"],tl["native"],strict=True)):
        if ("visemes" in cut) != (aligned and "presenter" in scene):
            raise ValueError("Unexpected viseme track")
        if "presenter" not in scene:
            continue
        if aligned:
            row = tl["speech"][i]
            if (row["id"] != scene["id"] or row["start_sample"] != (cut["start_frame"]+6)*800
                    or type(row["samples"]) is not int
                    or row["start_sample"]+row["samples"] > cut["end_frame"]*800):
                raise ValueError("Invalid alignment clock")
            visemes.validate(cut["visemes"],row["samples"])
        count = (cut["end_frame"]-cut["start_frame"]+1)//2
        overlay = media["overlay"]
        if (cut.get("portrait") != dict(engine="liveportrait",fps=30,width=SIDE,height=SIDE,frames=count)
                or overlay["fps"] != "30/1" or overlay["corner"] != scene["presenter"]
                or (overlay["width"],overlay["height"]) != (SIDE,SIDE)):
            raise ValueError("Neural track mismatch")
        total += count
    if not total or tl["neural"]["metrics"]["frames"] != total:
        raise ValueError("Neural frame count mismatch")
    counts = [cut["portrait"]["frames"] for cut in tl["cuts"] if "portrait" in cut]
    if "motion" in tl["neural"]:
        motion = tl["neural"]["motion"]
        if (type(motion) is not dict or set(motion) != {"version","seed","batch","windows"}
                or any(type(v) is not int for v in motion.values())
                or motion["version"] not in (2,3,4,5,6,7,8) or motion["batch"] not in (1,2,3)
                or (estimated and motion["version"] != 8)
                or (acoustic and motion["version"] not in (7,8))
                or motion["seed"] != (4051 if doc["voice"]=="Dora" else 8093)
                or motion["windows"] != len(list(windows([range(n) for n in counts])))):
            raise ValueError("Invalid neural motion manifest")
        if "window_batches" in tl["neural"]["metrics"]:
            sizes = tl["neural"]["metrics"]["window_batches"]
            if (type(sizes) is not list or not sizes or len(sizes) != motion["windows"]
                    or any(type(s) is not int or s not in (1,2,3) for s in sizes)
                    or min(sizes) != motion["batch"]
                    or (len(set(sizes)) > 1 and (set(sizes) != {1,2} or sizes != sorted(sizes, reverse=True)))):
                raise ValueError("Invalid GPU batch history")
    if "lam" in tl["neural"]:
        from .lam import REVISION
        reports = tl["neural"]["lam"]
        if not (aligned or acoustic) or "motion" not in tl["neural"] or type(reports) is not list:
            raise ValueError("Invalid LAM alignment")
        for item,count in zip(reports,counts,strict=True):
            if (type(item) is not dict or set(item) != {"revision","frames","jaw","pucker","funnel"}
                    or item["revision"] != REVISION or type(item["frames"]) is not int
                    or item["frames"] != count or any(type(item[key]) not in (int,float)
                    or not 0 <= item[key] <= 1 for key in ("jaw","pucker","funnel"))):
                raise ValueError("Invalid LAM metrics")
