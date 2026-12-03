"""Kayıttan Part 8'i derler: gameplay.mp4, data/timing.js (kanca, kartlar, dudak senkronu), data/captions.js,
index.html süreleri, ses karışımı.
Kullanım: python3 tools/build.py <kayıt klasörü>
"""
import json, os, re, shutil, subprocess, sys, wave
import numpy as np
R = os.path.abspath(sys.argv[1]); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)
for f in ("events.json", "place.json"): shutil.copy(os.path.join(R, f), "data/")
for f in os.listdir("assets/vo"):
    if f.endswith(".align.json"): shutil.copy("assets/vo/" + f, "data/")
fr = json.load(open(R + "/frames.json")); ev = json.load(open("data/events.json")); pl = json.load(open("data/place.json"))
end = ev[-1][0]; E = {n: t for t, n in ev}
al = lambda k: json.load(open(f"data/{k}.align.json"))["words"]

# --- oyun videosu
L = []
for i, t in enumerate(fr):
    if t >= end: break
    n = fr[i + 1] if i + 1 < len(fr) else end
    L.append(f"file '{R}/f/{i:05d}.jpg'\nduration {max(min(n, end) - t, 0.001):.4f}")
L.append(f"file '{R}/f/{i:05d}.jpg'")
open(R + "/list.txt", "w").write("\n".join(L))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", R + "/list.txt", "-vf",
                "fps=30,scale=900:1600:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-g", "30", "assets/gameplay.mp4"], check=True)

# --- zamanlar
CARDS = [("subject to", "tabi olmak"), ("adversely affect", "olumsuz etkilemek"), ("arise", "ortaya çıkmak"),
         ("comprehensive", "kapsamlı"), ("absorb", "emmek, özümsemek"), ("accordingly", "buna göre")]
hw = al("h01"); hw = hw[:next(i for i, w in enumerate(hw) if w["text"].startswith("Part"))]
cards = []
for i, (w, m) in enumerate(CARDS):
    sw = next((t, n) for t, n in ev if n.startswith("swipe:") and n.endswith(":" + w))
    cards.append({"w": w, "m": m, "listen": E["tap:listen:" + w], "swipe": sw[0], "ok": sw[1].startswith("swipe:right")})
e1 = al("e01"); cs = round(pl["e01"] + next(w["start"] for w in e1 if w["text"].startswith("Bir")) - 0.05, 3)
root = round(max(cs + 2.2, end + 0.3), 2)

# dudak senkronu: yalnız anlatıcı (h01, c*, e01) sesinin şiddeti -> 0 kapalı .. 3 tam açık, 30 fps
FPS = 30; SR = 44100; nf = int(root * FPS) + 1; env = np.zeros(nf)
def read(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; return a.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
for k, t in pl.items():
    if k.startswith("p"): continue
    a, sr = read(f"assets/vo/{k}.wav"); hop = sr // FPS
    for j in range(len(a) // hop):
        fi = int(round(t * FPS)) + j
        if fi < nf: env[fi] = max(env[fi], np.sqrt(np.mean(a[j * hop:(j + 1) * hop] ** 2)))
pk = np.percentile(env[env > 0.01], 90) if (env > 0.01).any() else 1
lv = np.digitize(env / pk, [0.12, 0.35, 0.7])  # 0..3
for i in range(1, nf - 1):  # tek karelik kapanmaları yumuşat
    if lv[i] == 0 and lv[i - 1] > 0 and lv[i + 1] > 0: lv[i] = 1
mouth = []; prev = -1
for i, v in enumerate(lv):
    if v != prev: mouth.append([round(i / FPS, 3), int(v)]); prev = v
T = {"hook": [[w["text"], round(pl["h01"] + w["start"], 3)] for w in hw], "hookEnd": round(pl["h01"] + hw[-1]["end"] + 0.15, 3),
     "deck": E["deck"], "cards": cards, "end": cs, "mouth": mouth}
open("data/timing.js", "w").write("window.T = " + json.dumps(T, ensure_ascii=False) + ";\n")

# --- altyazı (kanca ekranda büyük yazı; "Bir sonraki bölümde görüşürüz" kapanış kartında)
DISPLAY = {"sekiz!": "8!", "Vokabigo'da": "Vocabigo'da"}
chunks = []
for k in sorted(pl):
    at = pl[k]; words = al(k)
    if k == "h01": continue  # kanca ve "Part 8" ekranda büyük yazı/etiket olarak var
    if k == "e01": words = words[:next(i for i, w in enumerate(words) if w["text"].startswith("Bir"))]
    if k.startswith("p"):  # uygulamanın telaffuzu: tek parça
        chunks.append([{"t": "🔊 " + " ".join(w["text"] for w in words), "s": round(at, 3), "e": round(at + words[-1]["end"], 3)}]); continue
    cur = []
    for i, w in enumerate(words):
        txt = DISPLAY.get(w["text"], w["text"]); cur.append({"t": txt, "s": round(at + w["start"], 3), "e": round(at + w["end"], 3)})
        if txt.endswith((".", "!", "?", ",")) or len(cur) >= 3 or len(" ".join(x["t"] for x in cur)) >= 16 or i == len(words) - 1:
            chunks.append(cur); cur = []
chunks.sort(key=lambda c: c[0]["s"]); caps = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.8
    caps.append({"start": round(c[0]["s"] - 0.05, 3), "end": round(min(c[-1]["e"] + 0.6, nxt, cs), 3), "words": c})
open("data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
print(len(caps), "altyazı:", " | ".join(" ".join(w["t"] for w in c["words"]) for c in caps))

# --- index.html süreleri
s = open("index.html").read(); f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")
s = re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="(?:game|sidewrap)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(cs), s)
s = re.sub(r'(id="(?:mix|avwrap)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+', lambda m: m.group(1) + f(cs) + m.group(2) + f(root - cs), s)
s = re.sub(r'(id="endsfx"[^>]*data-start=")[\d.]+', lambda m: m.group(1) + f(cs + 0.2), s)
open("index.html", "w").write(s)
subprocess.run([sys.executable, "tools/make_mix.py", str(root)], check=True)
print("end", end, "endcard", cs, "root", root, "mouth changes", len(mouth))
