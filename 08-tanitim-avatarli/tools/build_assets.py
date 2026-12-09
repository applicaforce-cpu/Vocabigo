"""Tanıtım (avatar) videosu: klipleri keser, altyazıları ve ses miksini üretir.
Kullanım: python3 tools/build_assets.py   (08-tanitim-avatarli klasöründen)
"""
import json, subprocess, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(R, "assets", "video")
root = os.path.dirname(R)
SRC = {"p6": f"{root}/07-part6-lig-turnuvasi/assets/gameplay.mp4", "p4": f"{root}/05-part4-yds-kelime-testi/assets/gameplay.mp4",
       "p5": f"{root}/06-part5-gerund-infinitive/assets/gameplay.mp4", "br": f"{V}/broll_new.mp4"}
# (ad, kompozisyonda başlangıç, bitiş, kaynak, kaynakta başlangıç)
CLIPS = [("c1", 7.50, 9.05, "p6", 9.75), ("c2", 9.05, 11.10, "br", 4.30), ("c3", 11.10, 13.10, "p6", 1.30),
         ("c4", 13.10, 16.00, "p6", 51.6), ("c5", 16.00, 17.40, "p4", 2.6), ("c6", 17.40, 19.35, "p5", 24.4),
         ("c7", 19.35, 21.00, "br", 1.25), ("c8", 22.55, 24.80, "br", 8.45), ("c9", 24.80, 27.75, "br", 13.2)]
HOLD = {"c3": 1.1}  # bu kliplerde kaynaktan şu kadar alınır, kalan süre son kare dondurularak doldurulur
for name, s, e, src, i in CLIPS:
    total = e - s + 0.35; take = HOLD.get(name, total)
    vf = "fps=30,scale=720:1280:flags=lanczos,format=yuv420p" + (f",tpad=stop_mode=clone:stop_duration={total - take:.2f}" if take < total else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(i), "-i", SRC[src], "-t", f"{take:.2f}", "-an",
                    "-vf", vf, "-c:v", "libx264", "-crf", "17",
                    "-g", "15", f"{V}/{name}.mp4"], check=True)
json.dump(CLIPS, open(f"{R}/data/clips.json", "w"))

# --- altyazılar: kelime zamanları (whisper) + yazım düzeltmeleri ---
W = json.load(open(f"{R}/assets/audio/whisper.json"))
FIX = {"göre.": "göre!", "dene.": "dene!", "listeleri.": "listeleri...", "Hepsi": "hepsi", "yarış.": "yarış!"}
for w in W:
    w["w"] = FIX.get(w["w"], w["w"])
groups, cur = [], []
for w in W:
    cur.append(w)
    txt = " ".join(x["w"] for x in cur)
    if w["w"][-1] in ",.!?" or len(cur) >= 3 or len(txt) >= 14:
        groups.append(cur); cur = []
if cur: groups.append(cur)
caps = []
for k, g in enumerate(groups):
    end = groups[k + 1][0]["s"] if k + 1 < len(groups) else g[-1]["e"] + 0.3
    end = min(end, g[-1]["e"] + 0.45)
    caps.append({"start": g[0]["s"], "end": round(end, 3), "words": [{"t": x["w"], "s": x["s"], "e": x["e"]} for x in g]})
open(f"{R}/data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
print(len(caps), "caption groups")
