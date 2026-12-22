"""Tüyo videosu (adverse / averse): seslendirmeyi sıraya dizer, data/timing.js (sahne anları, dudak senkronu,
el hareketleri), data/captions.js, ses karışımı ve index.html sürelerini üretir.
Kullanım: python3 tools/build.py
"""
import json, os, re, subprocess, sys, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
REPO = ".."
KEYS = ["t01", "t02", "t03", "t04", "t05", "t06"]
GAP = {"t02": 0.35, "t03": 0.25, "t04": 0.35, "t05": 0.35, "t06": 0.3}
al = lambda k: json.load(open(f"assets/vo/{k}.align.json"))["words"]
dur = lambda k: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/vo/{k}.wav"]))
pl = {}; t = 0.35
for k in KEYS:
    t += GAP.get(k, 0); pl[k] = round(t, 3); t += dur(k)
vo_end = t; end = round(vo_end + 0.35, 3); root = round(end + 2.0, 2)  # kapanış kartı ~2 sn

def wt(k, w, d=0.0, n=0, which="start"):
    xs = [x for x in al(k) if x["text"].lower().startswith(w.lower())]
    return round(pl[k] + xs[n][which] + d, 3)

# sahne anları (kelime zamanlarından)
S = {
    "title": pl["t01"], "pair": wt("t01", "Edvörs", -0.1),
    "adv": pl["t02"], "dmark": wt("t02", "D", -0.05), "dusman": wt("t02", "Düşmanı", -0.05), "olumsuz": wt("t02", "olumsuz", -0.05),
    "advEx": wt("t03", "edvörs", -0.1),
    "ave": pl["t04"] - 0.15, "isteksiz": wt("t04", "isteksiz", -0.05), "aveEx": wt("t04", "evörs", -0.1, 1),
    "rule": pl["t05"] - 0.1, "ruleD": wt("t05", "D", -0.05), "ruleNo": wt("t05", "yoksa", -0.05),
    "save": wt("t06", "kaydet", -0.1), "brand": wt("t06", "Vokabigo", -0.1), "end": end,
}

# dudak senkronu (Part 8 ile aynı yöntem)
FPS = 30; nf = int(root * FPS) + 2; lv = np.zeros(nf, dtype=int)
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

# el hareketleri
gest = [[wt("t01", "tüyo", -0.25), "both"], [wt("t02", "D", -0.2), "beatR"], [wt("t02", "Düşmanı", -0.2), "both"],
        [wt("t03", "Mesela", 0.0), "beatL"], [wt("t04", "Diğeri", 0.0), "beatR"], [wt("t04", "evörs", -0.2, 1), "beatL"],
        [wt("t05", "Yani", -0.1), "both"], [wt("t06", "kaydet", -0.25), "beatR"], [wt("t06", "Vokabigo", -0.1), "wave"]]

T = {"S": S, "mouth": mouth, "gest": gest}
open("data/timing.js", "w").write("window.T = " + json.dumps(T, ensure_ascii=False) + ";\n")
json.dump(pl, open("data/place.json", "w"), indent=1)

# altyazı: okunuşla yazılanlar doğru yazımla
DISPLAY = {"Edvörs": "Adverse", "Evörs.": "Averse.", "Evörs": "Averse", "edvörs": "adverse", "uedır:": "weather:", "evörs": "averse",
           "tu": "to", "Vokabigo'da": "Vocabigo'da", "Düşmanı": "Düşmanı"}
chunks = []
for k in KEYS:
    cur = []; words = al(k)
    for i, w in enumerate(words):
        txt = DISPLAY.get(w["text"], w["text"]); cur.append({"t": txt, "s": round(pl[k] + w["start"], 3), "e": round(pl[k] + w["end"], 3)})
        if txt.endswith((".", "!", "?", ",", ":", ";")) or len(cur) >= 3 or len(" ".join(x["t"] for x in cur)) >= 16 or i == len(words) - 1:
            chunks.append(cur); cur = []
caps = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.6
    caps.append({"start": round(c[0]["s"] - 0.05, 3), "end": round(min(c[-1]["e"] + 0.6, nxt, end), 3), "words": c})
open("data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
print(len(caps), "altyazı:", " | ".join(" ".join(w["t"] for w in c["words"]) for c in caps))

# index.html süreleri
s = open("index.html").read(); f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")
s = re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="(?:mix|avwrap)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="main-scene"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(end), s)
s = re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+', lambda m: m.group(1) + f(end) + m.group(2) + f(root - end), s)
s = re.sub(r'(id="endsfx"[^>]*data-start=")[\d.]+', lambda m: m.group(1) + f(end + 0.2), s)
open("index.html", "w").write(s)

# ses: seslendirme + kart geçiş sesleri + müzik altlığı
ev = [[S[k], k] for k in ("title", "pair", "adv", "dmark", "dusman", "olumsuz", "advEx", "ave", "isteksiz", "aveEx", "rule", "ruleD", "ruleNo", "save", "brand")]
json.dump(ev, open("data/events.json", "w"), indent=1)
subprocess.run([sys.executable, "tools/make_mix.py", str(root)], check=True)
print("vo_end", round(vo_end, 2), "end", end, "root", root)
