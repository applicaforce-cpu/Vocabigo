#!/bin/bash
# Kayıttan bölümü derler: gameplay.mp4, data/{events,place,timing}.js(on), ses, altyazı, index.html süreleri
# Kullanım: tools/build.sh <kayıt klasörü>
set -e; R="$1"; cd "$(dirname "$0")/.."
cp "$R/events.json" "$R/place.json" data/; cp assets/vo/*.align.json data/
python3 - "$R" <<'PY'
import json,sys,re
R=sys.argv[1]; fr=json.load(open(R+'/frames.json')); ev=json.load(open(R+'/events.json')); end=ev[-1][0]
L=[]
for i,t in enumerate(fr):
    if t>=end: break
    n=fr[i+1] if i+1<len(fr) else end
    L.append(f"file '{R}/f/{i:05d}.jpg'\nduration {max(min(n,end)-t,0.001):.4f}")
L.append(f"file '{R}/f/{i:05d}.jpg'")
open(R+'/list.txt','w').write("\n".join(L))
pl=json.load(open('data/place.json')); E={n:t for t,n in ev}
ok=[E[k] for k in ("tap:ok:oysaki, halbuki","tap:ok:while","tap:ok:similarly","tap:spoke","done")]
hw=json.load(open("data/z01.align.json"))["words"]; hw=hw[:next(i for i,w in enumerate(hw) if w["text"].startswith("Part"))]
z8=json.load(open("data/z08.align.json"))["words"]; cs=round(pl["z08"]+next(w["start"] for w in z8 if w["text"].startswith("Part"))-0.05,3); root=max(cs+2.2,end+0.3)
T={"hook":[[w["text"],round(pl["z01"]+w["start"],3)] for w in hw],"hookEnd":round(pl["z01"]+hw[-1]["end"]+0.15,3),"rolled":E["rolled"],"roll":E["tap:roll"],"stages":[[pl[k],o] for k,o in zip(("z03","z04","z05","z06","z07"),ok)],"done":E["done"],"end":cs}
open('data/timing.js','w').write("window.T = "+json.dumps(T)+";\n")
s=open('index.html').read(); f=lambda x:f"{x:.2f}".rstrip('0').rstrip('.')
s=re.sub(r'(id="root"[^>]*data-duration=")[\d.]+',lambda m:m.group(1)+f(root),s)
for i in ("game","sidewrap"):
    s=re.sub(r'(id="%s"[^>]*data-duration=")[\d.]+'%i,lambda m:m.group(1)+f(cs),s)
s=re.sub(r'(id="mix"[^>]*data-duration=")[\d.]+',lambda m:m.group(1)+f(end),s)
s=re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+',lambda m:m.group(1)+f(cs)+m.group(2)+f(root-cs),s)
s=re.sub(r'(id="endsfx"[^>]*data-start=")[\d.]+',lambda m:m.group(1)+f(cs+0.2),s)
open('index.html','w').write(s); print("end",end)
PY
ffmpeg -v error -y -f concat -safe 0 -i "$R/list.txt" -vf "fps=30,scale=900:1600:flags=lanczos,format=yuv420p" -c:v libx264 -crf 17 -g 30 assets/gameplay.mp4
python3 tools/make_mix.py; python3 tools/make_captions.py
