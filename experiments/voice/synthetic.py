"""Generate the one fixed eSpeak reference in an empty local laboratory."""
from pathlib import Path
import ctypes as ct
import wave
import espeakng_loader as e

if Path("synthetic.wav").exists():
    raise FileExistsError("Preserve previous fixture")
lib=e.load_library()
rate=lib.espeak_Initialize(2,0,str(Path(e.get_data_path()).parent).encode(),0x8000)
if not (rate>0): raise ValueError("eSpeak failure")
data=[]
@ct.CFUNCTYPE(ct.c_int,ct.POINTER(ct.c_short),ct.c_int,ct.c_void_p)
def receive(buf,n,events):
 if buf and n>0:data.append(ct.string_at(buf,n*2))
 return 0
lib.espeak_SetSynthCallback(receive)
if not (lib.espeak_SetVoiceByName(b'pt-br')==0): raise ValueError("eSpeak failure")
phrase="Esta voz artificial foi criada no computador. Ela serve para testar o nosso estúdio de vídeo."
b=phrase.encode('utf8')
if not (lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None)==0): raise ValueError("eSpeak failure")
lib.espeak_Synchronize()
lib.espeak_Terminate()
raw=b''.join(data)
if not (len(raw)>rate*6): raise ValueError("eSpeak failure")
with wave.open('synthetic.wav','wb') as f:
 f.setparams((1,2,rate,0,'NONE','NONE'))
 f.writeframes(raw)
print(rate,len(raw)/2/rate)
