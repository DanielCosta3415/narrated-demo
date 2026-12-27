"""Offline CPU motion refinement from myned-ai/wav2arkit_cpu (LAM + Wav2Vec2)."""
import hashlib
from pathlib import Path

from .consent import plain_local

REVISION = "48b7d27a147d4dfcce4c8225b11209ce4cd76e05"
MODEL = "wav2arkit_cpu.onnx"
FILES = {
    MODEL: (1862753, "cdecbfad3915dd20b2f0718942d0b8894b2ee11edcc5a9a9da45d29a46af2ed9"),
    MODEL+".data": (402063360, "c0f0364673c6e50be126b193e2b56809c16ac6bee4805aea9b8251ce53429bf8"),
}


def verify(folder: Path):
    """Pin the graph (including its external data location) and its companion."""
    plain_local(folder, directory=True)
    for name,(size,expected) in FILES.items():
        path = folder/name
        info = plain_local(path)
        if info.st_nlink != 1 or info.st_size != size:
            raise ValueError("Invalid LAM asset")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream,"sha256").hexdigest() != expected:
                raise ValueError("LAM SHA-256 mismatch")


class Driver:
    def __init__(self, folder: Path):
        verify(folder)
        import native_runtime
        native_runtime.prepare()
        import onnxruntime as ort
        options = ort.SessionOptions()
        options.intra_op_num_threads = 3
        self.session = ort.InferenceSession(str(folder/MODEL),options,providers=["CPUExecutionProvider"])

    def apply(self, pcm, poses, *, acoustic=False):
        """Keep the global pose clock and original 48 kHz PCM. Commit only on success."""
        import numpy as np
        count = len(poses)
        if (not 1 <= count <= 9000 or pcm.ndim != 1 or pcm.dtype != np.dtype("<i2")
                or pcm.size not in (count*1600,count*1600-800)
                or any(type(p) is not list or len(p)!=3 or not 0<=p[1]<=1.001
                       or not 0<=p[2]<=1.001 for p in poses)):
            raise ValueError("Invalid LAM input coverage")
        # Centered low-pass FIR before 3:1 decimation, with no group delay.
        taps = .3*np.sinc(.3*np.arange(-48,49))*np.hamming(97)
        audio = np.convolve(pcm.astype("f4")/32768,(taps/taps.sum()).astype("f4"),"same")[::3]
        # Eight seconds of output with one second of context at either end.
        # Starts and spans are multiples of 30 poses so resampling never drifts.
        padded = np.pad(audio,(16000,16000+((count+239)//240)*128000-len(audio)))
        tracks = []
        for i in range(0,count,240):
            n = min(240,count-i)
            span = 2+(n+29)//30
            start = i//30*16000
            block = padded[None,start:start+span*16000]
            y = self.session.run(["blendshapes"],{"audio_waveform":block})[0]
            if (y.ndim!=3 or y.shape[0]!=1 or y.shape[2]!=52
                    or abs(y.shape[1]-span*30)>1 or not np.isfinite(y).all()):
                raise ValueError("Invalid LAM output")
            tracks.append(y[0,30:30+n][:,[24,31,37]])
        controls = np.clip(np.concatenate(tracks),0,1)
        jaw,funnel,pucker = map(float,controls.max(axis=0))
        if acoustic:
            # QwenClone has no phoneme clock. Weight the measured motion by the
            # local signal, closing the lips in silence even if context bleeds in.
            blocks = np.pad(pcm.astype("f4")/32768,(0,count*1600-pcm.size)).reshape(count,1600)
            rms = np.sqrt(np.mean(blocks**2,axis=1))
            strength = np.clip((rms-.002)/.010,0,1)
            gate = strength*strength*(3-2*strength)
        # Mild correction. Never reopen an explicit bilabial seal or silent pose.
        for i,(pose,(j,f,p)) in enumerate(zip(poses,controls.tolist(),strict=True)):
            if acoustic:
                weight = float(gate[i]) if pose[1] > 0 else 0.
                pose[1] = weight*(.65*pose[1]+.35*min(1.,j*6))
                pose[2] = weight*(.42*pose[2]+.58*min(1.,p*3+f*5))
            elif pose[1] > 0:
                pose[1] = min(1.,pose[1]*(.86+.28*min(1.,j*6)))
                pose[2] = min(1.,.78*pose[2]+.34*min(1.,p*3+f*5))
        return dict(revision=REVISION,frames=count,jaw=jaw,funnel=funnel,pucker=pucker)
