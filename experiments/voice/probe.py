from pathlib import Path
import hashlib,sys,json,os,time,io

root=Path.cwd()
if (root/"probe.wav").exists() or (root/"metrics.json").exists():
    raise FileExistsError("Preserve previous lab output")
def require(ok):
    if not ok:
        raise ValueError("Invalid synthetic laboratory input or environment")

def sha(path):
    with open(path,"rb") as src:
        return hashlib.file_digest(src,"sha256").hexdigest()

def plain(path):
    require(not path.is_symlink() and not path.is_junction() and path.resolve().is_relative_to(root))

ref_path=root/"synthetic.wav"
plain(ref_path)
require(ref_path.is_file() and ref_path.stat().st_size<1000000)
payload=ref_path.read_bytes()
require(hashlib.sha256(payload).hexdigest()=="b1951741a8222b7acb5026f3f3c0abc7c3e2c854fa4a09adfcd2920c11837f81")
meta={"sha":"5d83992436eae1d760afd27aff78a71d676296fc"}
expected=json.loads(Path(__file__).with_name("weights.json").read_text(encoding="utf-8"))
base=root/"weights"
plain(base)
plain(base/"speech_tokenizer")
require({x.relative_to(base).as_posix() for x in base.rglob("*")}==set(expected)|{"speech_tokenizer"})
for name,digest in expected.items():
    path=base/name
    plain(path)
    require(path.is_file() and sha(path)==digest)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',
                  NUMBA_CACHE_DIR=str(root/'numba'),HF_HOME=str(root/'hf'),TORCH_HOME=str(root/'torch'))
def guard(event,args):
    if event in ('socket.connect','socket.getaddrinfo','socket.bind','os.system','subprocess.Popen','os.startfile'):
        raise PermissionError("Offline lab")
sys.addaudithook(guard)
import torch
import soundfile as sf
import numpy as np
require(torch.cuda.is_available())
gpu=torch.cuda.get_device_name()
free,total=torch.cuda.mem_get_info()
print(gpu,free//2**20,torch.__version__,flush=True)
require("4050" in gpu and free>3900*2**20)
torch.cuda.reset_peak_memory_stats()
torch.manual_seed(3)
sys.path.insert(0,str(root/"vendor"))
from qwen_tts import Qwen3TTSModel
start=time.perf_counter()
model=Qwen3TTSModel.from_pretrained(str(root/'weights'),device_map="cuda:0",dtype=torch.bfloat16,
       attn_implementation="sdpa",local_files_only=True,trust_remote_code=False)
torch.cuda.synchronize()
loaded=time.perf_counter()
print("Loaded",loaded-start,flush=True)
require(next(model.model.parameters()).device.type=="cuda")
ref=sf.read(io.BytesIO(payload),dtype="float32")
text="O pedido foi salvo. Confira a mensagem na tela."
with torch.inference_mode():
    wavs,rate=model.generate_voice_clone(text=text,language="Portuguese",ref_audio=ref,
        ref_text="Esta voz artificial foi criada no computador. Ela serve para testar o nosso estúdio de vídeo.",
        x_vector_only_mode=False,max_new_tokens=144)
torch.cuda.synchronize()
end=time.perf_counter()
a=np.asarray(wavs[0])
require(a.ndim==1 and np.isfinite(a).all() and .5<len(a)/rate<12 and np.abs(a).max()>.01)
sf.write("probe.wav",a,rate)
report=dict(gpu=gpu,torch=torch.__version__,cuda=torch.version.cuda,model=meta['sha'],rate=rate,
            length=len(a)/rate,load=loaded-start,inference=end-loaded,rtf=(end-loaded)*rate/len(a),
            peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
            peak_reserved_mib=torch.cuda.max_memory_reserved()/2**20,sha256=sha("probe.wav"))
print(report)
Path("metrics.json").write_text(json.dumps(report,indent=2))
