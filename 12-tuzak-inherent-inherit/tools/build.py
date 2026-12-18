"""Tuzak videosu (inherent / inherit): kayıttan gameplay.mp4, data/timing.js (sahne anları, dudak senkronu, el
hareketleri), data/captions.js, ses karışımı ve index.html süreleri.
Kullanım: python3 tools/build.py <kayıt klasörü>
"""
import json, os, re, shutil, subprocess, sys, wave
import numpy as np
R = os.path.abspath(sys.argv[1]); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
for f in ("events.json", "place.json"): shutil.copy(os.path.join(R, f), "data/")
fr = json.load(open(R + "/frames.json")); ev = json.load(open("data/events.json")); pl = json.load(open("data/place.json"))
end = ev[-1][0]; E = {n: t for t, n in ev}; root = round(end + 1.9, 2)
al = lambda k: json.load(open(f"assets/vo/{k}.align.json"))["words"]
dur = lambda k: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/vo/{k}.wav"]))

# oyun videosu
L = []
for i, t in enumerate(fr):
    if t >= end: break
    n = fr[i + 1] if i + 1 < len(fr) else end
    L.append(f"file '{R}/f/{i:05d}.jpg'\nduration {max(min(n, end) - t, 0.001):.4f}")
L.append(f"file '{R}/f/{i:05d}.jpg'")
open(R + "/list.txt", "w").write("\n".join(L))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", R + "/list.txt", "-vf",
                "fps=30,scale=900:1600:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-g", "30", "assets/gameplay.mp4"], check=True)

def wt(k, w, d=0.0, n=0):
    xs = [x for x in al(k) if x["text"].lower().startswith(w.lower())]
    return round(pl[k] + xs[n]["start"] + d, 3)
S = {"tuzak": wt("s01", "tuzağına", -0.05), "pair": wt("s01", "inhirınt", -0.05),
     "phone": pl["s02"] - 0.05, "notes": wt("s02", "aynı", -0.05), "neq": wt("s02", "bambaşka", -0.05),
     "p1": pl["p1"], "e1": pl["e1"] - 0.1, "e1End": pl["e1"] + dur("e1") + 0.5,
     "p2": pl["p2"], "e2": pl["e2"] - 0.1, "e2End": pl["s05"] + dur("s05") + 0.2,
     "exam2": pl["s06"] - 0.25, "ok": wt("s06", "ikisini", -0.05), "dur": wt("s06", "duraksama", -0.05),
     "back": pl["s07"] - 0.2, "add1": E["tap:add:inherit"], "add2": E["tap:add:inherent"], "end": end}

# dudak senkronu: yalnız anlatıcı (s01-s07); İngilizce telaffuz ve örnekler uygulama/kart sesi
NARR = [k for k in pl if k.startswith("s")]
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
for k in NARR:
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

gest = [[wt("s01", "tuzağına", -0.25), "both"], [wt("s02", "bambaşka", -0.2), "beatR"], [wt("s03", "Hani", -0.1), "beatL"],
        [wt("s04", "doğasında", -0.2), "beatR"], [wt("s05", "doğası", -0.2), "beatL"], [wt("s06", "duraksama", -0.3), "both"],
        [wt("s07", "kaydet", -0.25), "beatR"], [wt("s07", "Vokabigo", -0.1), "wave"]]
T = {"S": S, "mouth": mouth, "gest": gest}
open("data/timing.js", "w").write("window.T = " + json.dumps(T, ensure_ascii=False) + ";\n")

# altyazı: anlatıcı satırları; İngilizce örnekler ekrandaki kartta yazılı
DISPLAY = {"inhirınt": "inherent", "Vokabigo'da": "Vocabigo'da"}
chunks = []
for k in sorted(NARR):
    if k == "s05": continue  # çevirisi örnek kartında yazılı
    cur = []; words = al(k)
    for i, w in enumerate(words):
        txt = DISPLAY.get(w["text"], w["text"]); cur.append({"t": txt, "s": round(pl[k] + w["start"], 3), "e": round(pl[k] + w["end"], 3)})
        if txt.endswith((".", "!", "?", ",", ":")) or len(cur) >= 3 or len(" ".join(x["t"] for x in cur)) >= 16 or i == len(words) - 1:
            chunks.append(cur); cur = []
for k, txt in (("p1", "🔊 inherit"), ("p2", "🔊 inherent")):
    chunks.append([{"t": txt, "s": pl[k], "e": round(pl[k] + dur(k) - 0.1, 3)}])
chunks.sort(key=lambda c: c[0]["s"]); caps = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0]["s"] - 0.05 if i + 1 < len(chunks) else c[-1]["e"] + 0.6
    capend = min(c[-1]["e"] + 0.6, nxt, end)
    if S["e1"] < c[-1]["e"] + 0.6 and c[0]["s"] < S["e1"]: capend = min(capend, S["e1"])  # örnek kartı gelince kapan
    if S["e2"] < c[-1]["e"] + 0.6 and c[0]["s"] < S["e2"]: capend = min(capend, S["e2"])
    caps.append({"start": round(c[0]["s"] - 0.05, 3), "end": round(capend, 3), "words": c})
open("data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
print(len(caps), "altyazı:", " | ".join(" ".join(w["t"] for w in c["words"]) for c in caps))

s = open("index.html").read(); f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")
s = re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="(?:mix|avwrap)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(root), s)
s = re.sub(r'(id="(?:game|main-scene)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + f(end), s)
s = re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+', lambda m: m.group(1) + f(end) + m.group(2) + f(root - end), s)
s = re.sub(r'(id="endsfx"[^>]*data-start=")[\d.]+', lambda m: m.group(1) + f(end + 0.2), s)
open("index.html", "w").write(s)

# ses olayları: uygulamadaki dokunmalar + sahne vurguları
sev = [[t, n] for t, n in ev if n.startswith(("tap:", "key:"))] + [[S[k], "fx:" + k] for k in ("tuzak", "pair", "phone", "neq", "p1", "p2", "e1", "e2", "exam2", "ok", "dur", "back")]
json.dump(sorted(sev), open("data/sfx.json", "w"), indent=1)
subprocess.run([sys.executable, "tools/make_mix.py", str(root)], check=True)
print("end", end, "root", root, "mouth", len(mouth))
