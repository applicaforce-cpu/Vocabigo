"""Kayıttan Part 8'i derler: gameplay.mp4, data/timing.js (kanca, kartlar, dudak senkronu, el hareketleri), data/captions.js,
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
hw = al("h01")
if [w["text"] for w in hw[:3]] == ["Ye", "De", "Se"]:  # seslendirmede "Ye De Se", ekranda YDS
    hw = [{"text": "YDS", "start": hw[0]["start"], "end": hw[2]["end"]}] + hw[3:]
cards = []
for i, (w, m) in enumerate(CARDS):
    sw = next((t, n) for t, n in ev if n.startswith("swipe:") and n.endswith(":" + w))
    cards.append({"w": w, "m": m, "listen": E["tap:listen:" + w], "swipe": sw[0], "ok": sw[1].startswith("swipe:right")})
e1 = al("e01"); cs = round(pl["e01"] + next(w["start"] for w in e1 if w["text"].startswith("Bir")) - 0.05, 3)
root = round(max(cs + 2.2, end + 0.3), 2)

# dudak senkronu: yalnız anlatıcı (h01, c*, e01). Konuşma bandı (250-3500 Hz) enerjisi, her satır kendi içinde
# normalize; heceler arası çukurlarda ağız kapanır; ağız sesten 1 kare önce açılır (doğal görünüm). 0 kapalı .. 3 tam açık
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
for k, t in pl.items():
    if k.startswith("p"): continue
    a, sr = read(f"assets/vo/{k}.wav"); e = band_env(a, sr)
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same"); e = e / (np.percentile(e, 95) + 1e-9)
    l = np.digitize(e, [0.10, 0.30, 0.62])
    for i in range(len(e)):  # hece çukuru: iki yanındaki tepelerden belirgin düşükse ağız kapanmaya gider
        lo, hi = e[max(0, i - 3):i], e[i + 1:i + 4]
        if len(lo) and len(hi) and e[i] < 0.6 * min(lo.max(), hi.max()): l[i] = min(l[i], 1 if e[i] > 0.18 else 0)
    for j, v in enumerate(l):
        fi = int(round(t * FPS)) + j - 1
        if 0 <= fi < nf: lv[fi] = max(lv[fi], v)
mouth = []; prev = -1
for i, v in enumerate(lv):
    if v != prev: mouth.append([round(i / FPS, 3), int(v)]); prev = v

# el hareketleri: R = sağdaki el, L = soldaki el; aynı el için en az 1.15 sn ara
def wt(k, w, d=0.0):
    x = next((x for x in al(k) if x["text"].lower().startswith(w.lower())), None)
    return None if x is None else round(pl[k] + x["start"] + d, 3)
G = [(wt("h01", "TikTok", -0.3), "swipeR"), (wt("h01", "ezberliyorum", -0.1), "both")]
for n in range(1, 7):
    k = f"c{n}"; G.append((round(pl[k] + 0.02, 3), "beatL" if n % 2 else "beatR"))
    for w, g in (("Eyvah", "both"), ("sağa", "swipeR"), ("geç", "swipeR"), ("tekrara", "swipeL")):
        t = wt(k, w, -0.15)
        if t is not None: G.append((t, g))
G += [(wt("e01", "Sen", 0.0), "beatL"), (wt("e01", "görüşmek", -0.25), "wave")]
G.sort(); gest = []; last = {"R": -9, "L": -9}
for t, g in G:
    hands = "RL" if g == "both" else ("L" if g.endswith("L") else "R")
    if t is None or any(t - last[h] < 1.15 for h in hands):
        # sonraki önemli hareket (kaydırma, eyvah, el sallama) önceliklidir: öncekini at
        if g in ("beatL", "beatR"): continue
        gest = [x for x in gest if not (x[1].startswith("beat") and t - x[0] < 1.15 and set(hands) & set("RL" if x[1] == "both" else x[1][-1]))]
    gest.append([t, g])
    for h in hands: last[h] = t
T = {"hook": [[w["text"], round(pl["h01"] + w["start"], 3)] for w in hw], "hookEnd": round(pl["h01"] + hw[-1]["end"] + 0.15, 3),
     "deck": E["deck"], "cards": cards, "end": cs, "mouth": mouth, "gest": gest}
open("data/timing.js", "w").write("window.T = " + json.dumps(T, ensure_ascii=False) + ";\n")

# --- altyazı (kanca ekranda büyük yazı; "Bir sonraki bölümde görüşürüz" kapanış kartında)
DISPLAY = {"sekiz!": "8!", "Vokabigo'da": "Vocabigo'da"}
chunks = []
for k in sorted(pl):
    at = pl[k]; words = al(k)
    if k == "h01": continue  # kanca ekranda büyük yazı olarak var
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
