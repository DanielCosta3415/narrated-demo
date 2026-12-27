"""Articulated portrait relief. Inputs come from the authorized in-memory snapshot."""
from io import BytesIO
import math
from pathlib import Path
import sys
import wave

from .runner import run

SIDE = 640
SHADERS = Path(__file__).resolve().parent


def controls(samples, frames):
    """Return jaw and rounding drives per 30 Hz pose from the final speech samples."""
    import numpy as np
    if frames <= 0 or len(samples) != frames * 800:
        raise ValueError("Invalid PCM coverage")
    if frames % 2:
        samples = np.pad(samples, (0, 800))
    blocks = samples.astype(np.float32).reshape(-1, 1600) / 32768.
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    spectrum = abs(np.fft.rfft(blocks * np.hanning(1600)))**2
    low = spectrum[:, 4:24].sum(axis=1)
    high = spectrum[:, 50:150].sum(axis=1)
    voiced = low/(low+high+.0001)
    level = np.clip((rms-.002)/max(.015, float(np.percentile(rms, 94))), 0, 1)
    drive = np.sqrt(level)*(.45+.55*voiced)
    jaw = np.convolve(np.pad(drive, 1), [.19,.57,.24], mode="valid")
    return list(zip(jaw, voiced**4 * jaw))


def relief_controls(samples, frames):
    """Stabilize the relief only. The neural path consumes the original controls."""
    import numpy as np
    base = controls(samples, frames)
    pcm = samples.astype("f4") / 32768.
    if frames % 2:
        pcm = np.pad(pcm, (0, 800))
    # Gate after convolution so a vowel cannot reopen a silent closure.
    energy = np.std(pcm.reshape(-1, 1600), axis=1)
    gate = np.clip((energy - .002) / .007, 0., 1.)
    jaw, rounded = np.asarray(base).T
    # Smooth the rounded fraction, keeping the aperture tied to the current pose.
    ratio = rounded / np.maximum(jaw, 1e-8)
    kernel = [.22, .56, .22]
    weights = np.convolve(np.pad(gate, 1), kernel, mode="valid")
    rounded = np.convolve(np.pad(ratio * gate, 1), kernel, mode="valid")
    rounded = np.clip(rounded / np.maximum(weights, 1e-8), 0., 1.)
    jaw = np.clip(jaw * gate, 0., 1.)
    return list(zip(jaw, jaw * rounded))


def blink_at(t):
    """Time in seconds on the project clock, including cuts without a portrait."""
    cycle = math.floor(t / 3.65)
    center = 1.52 + .64 * math.sin(2.41 * cycle + .5)
    dt = t - (3.65 * cycle + center)
    # Fast closure, brief contact, slower opening. Vary timing without random state.
    span = .071 if dt < 0 else .125 + .016 * math.sin(1.73 * cycle)
    fraction = min(1., max(0., abs(dt) - .017) / span)
    return 1. - fraction**2 * (3. - 2. * fraction)


def head_poses(moves, offset):
    """Keep rapid articulation out of head pitch; preserve the 60 Hz edit clock."""
    import numpy as np
    jaw = np.asarray([j for j, _ in moves])
    envelope = np.convolve(np.pad(jaw, 4), np.bartlett(11)[1:-1] / 5, mode="valid")
    for i, level in enumerate(envelope):
        t = (offset + 2 * i) / 60
        yaw = .025 * math.sin(2.2 * t) + .009 * math.sin(.83 * t)
        pitch = .012 * math.sin(3.6 * t) + .005 * math.sin(1.17 * t) + .016 * level
        yield yaw, float(pitch), blink_at(t)


def geometry():
    """Two indexed surfaces share a seam at the lips in the neutral pose."""
    import numpy as np
    n = 224
    axis = np.linspace(0, 1, n+1, dtype="f4")
    x, y = np.meshgrid(axis, axis)
    y = .21*y+.79*y**2
    nodes = np.concatenate([np.stack((x, y, side*np.ones_like(x)), axis=-1)
                            for side in (-1, 1)]).astype("f4")
    start = np.arange((n+1)**2, dtype="u4").reshape(n+1,n+1)[:-1,:-1]
    tris = start.reshape(-1,1) + np.array([0,1,n+1,1,n+2,n+1], dtype="u4")
    return nodes, np.concatenate([tris,tris+(n+1)**2]).astype("u4")


def render(ctx, image, rights, moves, offset, target):
    import numpy as np
    prog = ctx.program(vertex_shader=(SHADERS/"face.vert").read_text(),
                       fragment_shader=(SHADERS/"face.frag").read_text())
    tex = ctx.texture(image.size, 3, image.tobytes(), alignment=1)
    tex.build_mipmaps()
    tex.use()
    nodes, tris = geometry()
    buf = ctx.buffer(nodes.tobytes())
    idx = ctx.buffer(tris.tobytes())
    mesh = ctx.vertex_array(prog, [(buf,"3f","node")], index_buffer=idx)
    frame = ctx.simple_framebuffer((SIDE, SIDE), components=3)
    frame.use()
    prog["photo"] = 0
    for field in ("mouth", "eyes"):
        prog[field] = tuple(x/image.width for x in rights[field])
    ctx.enable(ctx.DEPTH_TEST)
    with target.open("xb") as raw:
        for (jaw, rounded), (yaw, pitch, blink) in zip(moves, head_poses(moves, offset), strict=True):
            prog["pose"] = (yaw, pitch, float(jaw), float(rounded))
            prog["blink"] = blink
            frame.clear()
            for cavity in (True, False):
                prog["cavity"] = cavity
                mesh.render()
            raw.write(frame.read(components=3, alignment=1))
    for resource in (mesh, frame, idx, buf, tex, prog):
        resource.release()


def animate(c, scenes, tl, rights, runtime, work, encoder):
    from PIL import Image
    import numpy as np
    # The renderer package directory is a trusted operator option, never an EDL field.
    from .doctor import graphics
    graphics(runtime)
    sys.path.insert(0, str(runtime.resolve()))
    try:
        import moderngl
        if not Path(moderngl.__file__).resolve().is_relative_to(runtime.resolve()):
            raise ValueError("Wrong graphics runtime")
        ctx = moderngl.create_standalone_context(require=330)
    finally:
        sys.path.pop(0)
    try:
        with Image.open(BytesIO(rights["photo"])) as source:
            image = source.convert("RGB")
        with wave.open(str(work/"master.wav")) as audio:
            if audio.getparams()[:3] != (1, 2, 48000):
                raise ValueError("Expected mono 48 kHz PCM16")
            for i, (scene, cut) in enumerate(zip(scenes, tl["cuts"], strict=True)):
                if "presenter" not in scene:
                    continue
                count = scene["frames"]
                if count > 1800:
                    raise ValueError("Presenter scenes limited to 30 seconds")
                audio.setpos(cut["start_frame"]*800)
                pcm = np.frombuffer(audio.readframes(count*800), dtype="<i2")
                moves = relief_controls(pcm, count)
                raw = work/f"mesh{i}.rgb"
                clip = work/f"portrait{i}.mp4"
                render(ctx, image, rights, moves, cut["start_frame"], raw)
                run([c["ffmpeg"], "-v","error","-f","rawvideo","-pix_fmt","rgb24",
                     "-s",f"{SIDE}x{SIDE}","-r","30","-i",raw,"-an","-c:v",encoder,
                     "-bf","0","-pix_fmt","yuv420p",clip])
                raw.unlink()
                scene["overlay"] = dict(path=clip, corner=scene["presenter"], in_frame=0)
                cut["portrait"] = dict(engine="relief-1", fps=30, width=SIDE, height=SIDE,
                                       frames=len(moves), driver=ctx.info["GL_RENDERER"])
    finally:
        ctx.release()
