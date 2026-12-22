"""Kafa karıştıran kelime çiftleri videosu: seslendirmeyi sıraya dizer; data/timing.js (sahne anları, dudak senkronu,
el hareketleri), data/captions.js, ses karışımı ve index.html sürelerini üretir.
Kullanım: python3 tools/build.py   (önce: python3 ../tools/tts_google.py data/lines.tsv assets/vo)
"""
import json, os, re, subprocess, sys, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
KEYS = ["k01", "k02", "k03", "k04", "k05", "k06"]
GAP = {"k02": 0.4, "k03": 0.4, "k04": 0.4, "k05": 0.4, "k06": 0.35}
FPS = 30

def trl(s): return re.sub(r"[^\wçğıöşü]", "", s.replace("İ", "i").replace("I", "ı").lower())
def load(k):  # noktalama-only belirteçleri önceki kelimeye yapıştır
    out = []
    for w in json.load(open(f"assets/vo/{k}.align.json"))["words"]:
        if not trl(w["text"]) and out: out[-1]["text"] += w["text"]; out[-1]["end"] = w["end"]
        else: out.append(dict(w))
    return out
AL = {k: load(k) for k in KEYS}
dur = lambda k: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/vo/{k}.wav"]))
pl = {}; t = 0.35
for k in KEYS:
    t += GAP.get(k, 0); pl[k] = round(t, 3); t += dur(k)
vo_end = t; end = round(vo_end + 0.35, 3); root = round(end + 2.0, 2)

def wt(k, w, n=0, d=0.0):
    xs = [x for x in AL[k] if trl(x["text"]) == trl(w)]
    return round(pl[k] + xs[n]["start"] + d, 3)

# çift başına sahne anları: show = kelime kartı, chip = ipucu, mean = anlam
ANCH = {
    "k02": dict(aShow=("Emınınt", 0), aChip=("E", 0), aMean=("seçkin", 0), bShow=("İminınt", 0), bChip=("İ", 0), bMean=("yaklaşan", 0)),
    "k03": dict(aShow=("Sensıbıl", 0), aChip=("sens", 0), aMean=("mantıklı", 0), bShow=("Sensıtiv", 0), bChip=("hisleri", 0), bMean=("hassas", 0)),
    "k04": dict(aShow=("prinsipıl", 0), aChip=("pal", 0), aMean=("müdür", 0), bShow=("prinsipıl", 1), bChip=("le", 0), bMean=("ilke", 0)),
    "k05": dict(aShow=("komplımınt", 0), aChip=("E", 0), aMean=("eklenen", 0), bShow=("komplımınt", 1), bChip=("İ", 0), bMean=("iltifat", 0)),
}
S = {"hook": pl["k01"], "hookPair": wt("k01", "kelime", 0, -0.1), "end": end}
P = []
for i, k in enumerate(["k02", "k03", "k04", "k05"]):
    d = {n: wt(k, w, c, -0.08) for n, (w, c) in ANCH[k].items()}
    d["start"] = round(pl[k] - 0.1, 3)
    d["stop"] = round((pl[KEYS[i + 2]] - 0.15) if i < 3 else (pl["k06"] - 0.15), 3)
    P.append(d)
S["pairs"] = P; S["recap"] = round(pl["k06"] - 0.1, 3); S["save"] = wt("k06", "Kaydet", 0, -0.1); S["brand"] = wt("k06", "Vokabigo'da", 0, -0.1)

# dudak senkronu
nf = int(root * FPS) + 2; lv = np.zeros(nf, dtype=int)
def read(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; return a.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
def band_env(a, sr):
    hop, win = sr / FPS, int(sr * 0.045); out = []
    for j in range(int(len(a) / hop)):
        c = int(j * hop + hop / 2); seg = a[max(0, c - win // 2): c + win // 2]
        if len(seg) < 64: out.append(0.0); continue
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / sr)
        out.append(float(np.sqrt(np.sum(sp[(f > 250) & (f < 3500)] ** 2))))
    return np.array(out)
for k in KEYS:
    a, sr = read(f"assets/vo/{k}.wav"); e = band_env(a, sr)
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same"); e = e / (np.percentile(e, 95) + 1e-9)
    l = np.digitize(e, [0.10, 0.30, 0.62])
    for i in range(len(e)):
        lo, hi = e[max(0, i - 3):i], e[i + 1:i + 4]
        if len(lo) and len(hi) and e[i] < 0.6 * min(lo.max(), hi.max()): l[i] = min(l[i], 1 if e[i] > 0.18 else 0)
    for j, v in enumerate(l):
        fi = int(round(pl[k] * FPS)) + j - 1
        if 0 <= fi < nf: lv[fi] = max(lv[fi], v)
mouth = []; prev = -1
for i, v in enumerate(lv):
    if v != prev: mouth.append([round(i / FPS, 3), int(v)]); prev = v

gest = [[wt("k01", "dört", 0, -0.25), "both"]]
for i, p in enumerate(P):
    gest += [[p["aShow"], "beatR"], [p["bShow"], "beatL"], [round(p["bMean"] + 0.3, 3), "both"] if i % 2 == 0 else [round(p["aMean"] - 0.1, 3), "beatR"]]
gest += [[wt("k06", "Kaydet", 0, -0.25), "beatR"], [wt("k06", "Vokabigo'da", 0, -0.1), "wave"]]
gest.sort()
# art arda jestler çakışmasın (en az 0.8 sn ara)
g2 = []
for t_, g in gest:
    if not g2 or t_ - g2[-1][0] >= 0.85: g2.append([t_, g])
gest = g2

open("data/timing.js", "w").write("window.T = " + json.dumps({"S": S, "mouth": mouth, "gest": gest}, ensure_ascii=False) + ";\n")
json.dump(pl, open("data/place.json", "w"), indent=1)

# altyazı: okunuşla yazılanlar doğru yazımla (sıraya göre ezmeler)
GEN = {"emınınt": "Eminent", "iminınt": "Imminent", "sensıbıl": "Sensible", "sensıtiv": "Sensitive", "vokabigo": "Vocabigo", "rule": "rule"}
POS = {("k04", "prinsipıl", 0): "Principal", ("k04", "prinsipıl", 1): "principle", ("k04", "prinsipal", 0): "Principal", ("k04", "prinsipıl", 2): "Principle",
       ("k05", "komplımınt", 0): "Complement", ("k05", "komplımınt", 1): "compliment", ("k05", "komplımınt", 2): "complement", ("k05", "komplımınt", 3): "compliment"}
def disp(k, w, seen):
    key = trl(w["text"]); n = seen.get(key, 0); seen[key] = n + 1
    txt = w["text"]; pun = re.search(r"[^\wçğıöşü']+$", txt); pun = pun.group(0) if pun else ""
    name = POS.get((k, key, n)) or GEN.get(key.replace("'", "")) or (GEN.get(key[:8]) if key.startswith("vokabigo") else None)
    if key.startswith("vokabigo"): return "Vocabigo'da" + pun
    return (name + pun) if name else txt
chunks = []
for k in KEYS:
    cur = []; seen = {}; words = AL[k]
    for i, w in enumerate(words):
        txt = disp(k, w, seen); cur.append({"t": txt, "s": round(pl[k] + w["start"], 3), "e": round(pl[k] + w["end"], 3)})
        if txt.endswith((".", "!", "?", ",", ":", ";")) or len(cur) >= 3 or len(" ".join(x["t"] for x in cur)) >= 16 or i == len(words) - 1:
            chunks.append(cur); cur = []
caps = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.6
    caps.append({"start": round(c[0]["s"] - 0.05, 3), "end": round(min(c[-1]["e"] + 0.6, nxt, end), 3), "words": c})
open("data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
print(len(caps), "altyazı:", " | ".join(" ".join(w["t"] for w in c["words"]) for c in caps))

s = open("index.html").read(); f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")
s = re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="(?:mix|avwrap)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="main-scene"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(end), s)
s = re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+', lambda m: m.group(1) + f(end) + m.group(2) + f(root - end), s)
s = re.sub(r'(id="endsfx"[^>]*data-start=")[\d.]+', lambda m: m.group(1) + f(end + 0.2), s)
open("index.html", "w").write(s)

ev = [[S["hook"], "title"], [S["hookPair"], "pair"]]
for p in P:
    ev += [[p["start"] + 0.1, "adv"], [p["aShow"], "pair"], [p["bShow"], "pair"], [p["aChip"], "dmark"], [p["bChip"], "dmark"], [p["aMean"], "olumsuz"], [p["bMean"], "olumsuz"]]
ev += [[S["recap"], "rule"], [S["save"], "save"], [S["brand"], "brand"]]
json.dump(sorted(ev), open("data/events.json", "w"), indent=1)
subprocess.run([sys.executable, "tools/make_mix.py", str(root)], check=True)
print("vo_end", round(vo_end, 2), "end", end, "root", root)
