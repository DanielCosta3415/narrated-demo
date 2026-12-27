"""Paired video measurement for the synthetic three-cut 1080p demo only."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess

import numpy as np
from PIL import Image


def decode(ffmpeg,path,*args):
    return subprocess.check_output([ffmpeg,"-nostdin","-v","error","-xerror","-i",str(path/"final.mp4"),*args,"-"])


def compare(ffmpeg,before,after,dest):
    old,new = [json.loads((p/"timeline.json").read_text(encoding="utf8")) for p in (before,after)]
    def clock(t):
        return [{k:v for k,v in row.items() if k!="sha256"} for row in t["speech"]]
    if clock(new) != clock(old) or new["frames"] != old["frames"]:
        raise ValueError("Different source speech or clocks")
    audio = [decode(ffmpeg,p,"-vn","-f","s16le") for p in (before,after)]
    a,b = [np.frombuffer(x,dtype="<i2").astype(float) for x in audio]
    print("PCM identical",audio[0]==audio[1],"samples",len(a),"correlation",np.corrcoef(a,b)[0,1],
          "residual RMS dBFS",20*np.log10(max(1e-12,np.sqrt(np.mean((a-b)**2))/32768)))
    boxes = [(1406,570,144),(1666,208,72),(1406,570,144)]
    for folder in (before,after):
        pairs = {"closed":[],"open":[]}
        for cut,row,(x,y,w) in zip(new["cuts"],new["speech"],boxes,strict=True):
            a,b = cut["start_frame"],cut["end_frame"]
            vf = f"trim=start_frame={a}:end_frame={b},crop={w}:{w//2}:{x}:{y},scale=144:72,format=gray"
            data = decode(ffmpeg,folder,"-vf",vf,"-an","-fps_mode","passthrough","-f","rawvideo")
            frames = np.frombuffer(data,dtype=np.uint8).reshape(b-a,72,144)
            for start,end,shape in cut["visemes"]:
                if shape not in pairs:
                    continue
                idx = int(((start+end)/2 + row["start_sample"]-a*800)//1600)*2
                if 17<=idx<len(frames)-17:
                    pairs[shape].append(frames[idx-8:idx+9:8])
        print(folder, {k:len(v) for k,v in pairs.items()})
        for j in range(3):
            # Bright teeth proxy in the central mouth window; no landmark claim.
            values = [statistics.median(float((im[j,10:68,34:110]>165).mean()) for im in group)
                      for group in pairs.values()]
            print("offset", (j-1)*4, "closed,open,diff", *(round(x,4) for x in [*values,values[1]-values[0]]))
        sheet = np.vstack([np.hstack([im[1] for im in group[:7]]) for group in pairs.values()])
        with (dest/(folder.parent.name+"-"+folder.name+".png")).open("xb") as out:
            Image.fromarray(sheet).save(out,format="PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ffmpeg")
    for name in ("before","after","dest"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    compare(args.ffmpeg,args.before,args.after,args.dest)
