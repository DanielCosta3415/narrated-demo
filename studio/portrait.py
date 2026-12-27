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
        for i,(jaw,rounded) in enumerate(moves):
            t = offset/60+i/30
            blink = math.exp(-(((t+1.1)%3.7-1.85)/.062)**2)
            prog["pose"] = (.032*math.sin(2.2*t), .016*math.sin(3.6*t)+.019*jaw,
                            float(jaw), float(rounded))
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
                moves = controls(pcm, count)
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
