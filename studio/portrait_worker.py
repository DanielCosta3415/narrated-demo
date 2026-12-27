"""Local inference using pinned LivePortrait modules. Only the Studio starts this worker."""
import ctypes
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import time
from functools import lru_cache
from bisect import bisect_right


def check(ok):
    if not ok:
        raise ValueError("Invalid neural portrait inputs")


def block(event, args):
    if event in ("socket.connect", "socket.bind", "socket.sendto", "socket.getaddrinfo",
                 "subprocess.Popen", "os.system", "os.startfile", "os.spawn", "os.exec"):
        raise PermissionError("Offline portrait worker")


def stage(lab, root):
    """Check the exact content that will be imported or decoded."""
    manifest = json.loads(Path(__file__).with_name("liveportrait.json").read_text())
    models = {}
    for name, expected in manifest["files"].items():
        source = lab/name
        check(source.resolve().is_relative_to(lab) and source.is_file() and not source.is_symlink())
        data = source.read_bytes()
        check(hashlib.sha256(data).hexdigest() == expected)
        if name.startswith("weights/"):
            models[source.stem] = data
        else:
            dst = root/name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open("xb") as stream:
                stream.write(data)
    # Do not let unrelated namespace packages replace verified model code.
    for package in ("modules", "utils"):
        (root/"upstream/src"/package/"__init__.py").touch(exist_ok=False)
    return models


@lru_cache(maxsize=4)
def schedule(seed):
    """Precompute irregular fixations and blinks for the global five-minute clock."""
    import random
    clock = random.Random(seed)
    center = clock.uniform(1.1, 2.6)
    blinks = []
    while center < 307:
        blinks.append(center)
        center += clock.uniform(2.45, 5.65)
    times, targets = [0.], [(0.,0.)]
    while times[-1] < 301:
        times.append(times[-1]+clock.uniform(1.15,3.45))
        # Return attention towards the camera after each larger glance.
        extent = .28 if len(times)%2 else 1.
        targets.append((extent*clock.uniform(-1,1),extent*clock.uniform(-.65,.65)))
    return tuple(blinks),tuple(times),tuple(targets)


def blink_at(t, seed):
    blinks,_,_ = schedule(seed)
    center = blinks[bisect_right(blinks,t-.5)]
    # Change duration per event without resampling a clock at a scene boundary.
    width = 1+.14*math.sin(center*2.37+seed)
    return math.exp(-((t-center)/(width*(.054 if t < center else .097)))**2)


def fixation(t, seed, lag=0., span=.12):
    """Eyes acquire a target first. The head follows more slowly."""
    _,times,targets = schedule(seed)
    t = max(0.,t-lag)
    i = bisect_right(times,t)-1
    if i == 0:
        return targets[0]
    u = min(1.,(t-times[i])/span)
    w = u*u*(3-2*u)
    return tuple(a+(b-a)*w for a,b in zip(targets[i-1],targets[i]))


def motion(t, jaw, seed=0):
    blink = blink_at(t,seed)
    x,y = fixation(t,seed,.12,.68)
    pitch = .19*math.sin(2.8*t)+.09*math.sin(4.7*t)+.06*jaw+.54*y+.16*blink
    yaw = .33*math.sin(1.62*t)+.16*math.sin(2.47*t)+1.04*x
    roll = .23*math.sin(1.31*t)+.14*math.sin(2.23*t)-.23*x
    return blink,pitch,yaw,roll


def performance(t, jaw, seed, accent, nod):
    blink,pitch,yaw,roll = motion(t,jaw,seed)
    # Emphasis brings the gaze towards the lens. The head follows the eyes
    # during the nod, with less tilt when the speaker looks off-axis.
    focus,_ = fixation(t,seed,.12,.68)
    pitch += (.69-.09*abs(focus))*nod-.22*accent
    yaw -= .24*focus*nod
    roll += (.12-.07*focus)*nod
    return blink,pitch,yaw,roll


def projection(jaw, rounding, seed):
    """Boost strong vowel targets only. LAM alone contributes at most .34."""
    u = min(1.,max(0.,(rounding-.34)/.46))
    # Preserve the v7 depth calibration independently of the prosody track.
    gain = .00235 if seed == 8093 else .00195
    return min(1.,jaw*9.)*rounding*(.010+gain*u*u*(3-2*u))


def expression(t, jaw, rounding, emphasis, blink, seed):
    """Small canonical displacements, calibrated for frontal portraits.
    See LivePortrait gradio_pipeline.py (MIT), license in the verified runtime.
    """
    d = [[0.,0.,0.] for _ in range(21)]
    # Leave /p b m/ and rest intact. Depth is independent of jaw aperture.
    push = projection(jaw,rounding,seed)
    d[20][2] = push
    d[17][2] = -push
    phase = (seed%113)/19.
    focus,vertical = fixation(t,seed)
    attention = 1.-.36*emphasis
    focus *= attention
    vertical *= attention
    # Small settling drift within each fixation, gated by eyelid closure.
    focus += .055*math.sin(5.3*t+phase)*min(1.,abs(focus)*4)
    gaze = .0022*focus*(1-blink)
    for eye in (11,15):
        d[eye][0] = gaze
        d[eye][1] = .0015*vertical*(1-blink)
    # Relax the brow during blinks and let the cheeks follow the eyelids.
    brow = (.0034*emphasis + .00032*math.sin(t*1.41+phase))*(1-.38*blink)
    # An asymmetric lift follows a stressed syllable, then relaxes with it.
    bias = (.15+.09*emphasis)*focus + .17*math.sin(.91*t+phase)
    d[1][1],d[2][1] = brow*(1+bias),-brow*(1-bias)
    d[3][1] = d[7][1] = -.0009*emphasis-.00035*blink
    return d


def infer(request):
    start = time.monotonic()
    lab, packages = Path(request["lab"]), Path(request["packages"])
    root = Path.cwd()
    files = stage(lab, root)
    sys.addaudithook(block)
    os.environ.update(CUDA_CACHE_DISABLE="1", TORCH_FORCE_WEIGHTS_ONLY_LOAD="1")
    sys.path.extend([str(root/"upstream/src"), str(packages)])
    library = ctypes.WinDLL(request["dll"])
    import torch
    import yaml
    import numpy as np
    from modules.appearance_feature_extractor import AppearanceFeatureExtractor
    from modules.motion_extractor import MotionExtractor
    from modules.spade_generator import SPADEDecoder
    from modules.warping_network import WarpingNetwork
    from modules.stitching_retargeting_network import StitchingRetargetingNetwork
    from utils.camera import headpose_pred_to_degree, get_rotation_matrix

    for name in ("modules","utils"):
        check(Path(sys.modules[name].__file__).resolve().parent == root/"upstream/src"/name)
    if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0] < 2800*2**20:
        raise MemoryError("CUDA not ready")
    torch.set_num_threads(2)
    torch.cuda.reset_peak_memory_stats()
    cfg = yaml.safe_load(Path("upstream/src/config/models.yaml").read_text())["model_params"]

    def load(name):
        return torch.load(io.BytesIO(files.pop(name)), map_location="cpu", weights_only=True)

    def model(cls, name):
        net = cls(**cfg[name+"_params"])
        net.load_state_dict(load(name), strict=True)
        return net.eval().cuda()

    F = model(AppearanceFeatureExtractor, "appearance_feature_extractor")
    M = model(MotionExtractor, "motion_extractor")
    W = model(WarpingNetwork, "warping_module")
    G = model(SPADEDecoder, "spade_generator")
    bundle = load("stitching_retargeting_module")

    def retarget(key, weights):
        net = StitchingRetargetingNetwork(**cfg["stitching_retargeting_module_params"][key])
        net.load_state_dict({k.removeprefix("module."): v for k,v in bundle[weights].items()})
        return net.eval().cuda()

    lips = retarget("lip","retarget_mouth")
    eyes = retarget("eye","retarget_eye")
    stitch = retarget("stitching","retarget_shoulder")
    pixels = Path("source.rgb").read_bytes()
    check(len(pixels) == 256*256*3)
    raw = np.frombuffer(pixels, dtype=np.uint8).copy().reshape(256,256,3)
    image = torch.from_numpy(raw).cuda().float().permute(2,0,1)[None] / 255.
    with torch.inference_mode():
        info = M(image)
        key = info["kp"].view(1,21,3)
        angles = [headpose_pred_to_degree(info[name]) for name in ("pitch","yaw","roll")]
        features = F(image)

        def transform(pitch, yaw, roll):
            R = get_rotation_matrix(angles[0]+pitch, angles[1]+yaw, angles[2]+roll)
            points = (key @ R + info["exp"].view(1,21,3))*info["scale"].view(1,1,1)
            points[:,:,:2] += info["t"][:,None,:2]
            return points

        source = transform(0.,0.,0.)
        def delta(net, ratios):
            x = torch.cat([source.flatten(1),source.new_tensor([ratios])], dim=1)
            return net(x).view(1,21,3)

        rest = delta(lips,[.015,.015])
        awake = delta(eyes,[.32,.32,.32])
        torch.cuda.synchronize()
        ready = time.monotonic()
        total = 0
        seed = request["seed"]
        batch = request["batch"]
        check(type(batch) is int and batch in (1,2,3))
        if batch > 1 and torch.cuda.mem_get_info()[0] < 1200*batch*2**20:
            raise torch.cuda.OutOfMemoryError("Insufficient VRAM for requested batch")
        for scene, poses in enumerate(request["scenes"]):
            check(0 < len(poses) <= 1800)
            with Path(f"frames{scene}.rgb").open("xb") as out:
                for first in range(0,len(poses),batch):
                    targets = []
                    for t,jaw,rounding,accent,nod in poses[first:first+batch]:
                        check(0 <= t <= 300 and all(0 <= x <= 1.001 for x in (jaw,rounding,accent,nod)))
                        blink,pitch,yaw,roll = performance(t,jaw,seed,accent,nod)
                        points = transform(pitch,yaw,roll)
                        points += delta(lips,[.015,.015+.41*jaw*(1-.12*rounding)]) - rest
                        points += delta(eyes,[.32,.32,.32*(1.-blink)]) - awake
                        points += source.new_tensor(expression(t,jaw,rounding,accent,blink,seed))*info["scale"].reshape(1,1,1)
                        targets.append(points)
                    n = len(targets)
                    points = torch.cat(targets)
                    src = source.expand(n,-1,-1)
                    shift = stitch(torch.cat([src.flatten(1),points.flatten(1)],dim=1))
                    points += shift[:,:63].reshape(n,21,3)
                    points[:,:,:2] += shift[:,None,63:]
                    with torch.autocast("cuda", dtype=torch.float16):
                        warped = W(features.expand(n,-1,-1,-1,-1), kp_source=src, kp_driving=points)
                        rgb = G(warped["out"])
                    check(rgb.shape == (n,3,512,512) and torch.isfinite(rgb).all().item())
                    out.write((rgb.permute(0,2,3,1).float()*255).round().clamp(0,255).byte().cpu().numpy().tobytes())
                    total += n
                    del warped, rgb
    return dict(gpu=torch.cuda.get_device_name(), frames=total, load_seconds=ready-start,
                render_seconds=time.monotonic()-ready,
                peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
                peak_reserved_mib=torch.cuda.max_memory_reserved()/2**20)


if __name__ == "__main__":
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    try:
        metrics = infer(json.loads(sys.stdin.buffer.read(2_000_000)))
    except RuntimeError as error:
        torch = sys.modules.get("torch")
        if torch is not None and isinstance(error, torch.cuda.OutOfMemoryError):
            sys.exit(75)
        raise
    Path("metrics.json").write_text(json.dumps(metrics, allow_nan=False))
