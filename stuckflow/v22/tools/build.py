"""StuckFlow v22: seslendirmeyi sıraya dizer; data/timing.js (sahne ve ipucu anları), data/captions.js
(kelime kelime altyazı, kelime zamanları whisper hizalamasından) ve assets/audio/mix.wav (ses + efekt + müzik) üretir.
Kullanım: python3 tools/build.py   (önce: python3 ../../tools/tts_google.py data/lines.tsv vo en-US-Chirp3-HD-Achird 1.18)
"""
import json, os, re, subprocess, wave
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
KEYS = [f"s0{i}" for i in range(1, 10)]
GAP = {"s02": 0.35, "s03": 0.4, "s04": 0.4, "s05": 0.45, "s06": 0.45, "s07": 0.4, "s08": 0.5, "s09": 1.2}
SR = 44100
rng = np.random.default_rng(11)

def trl(s): return re.sub(r"[^\w]", "", s.lower())
AL = {k: json.load(open(f"vo/{k}.align.json"))["words"] for k in KEYS}
dur = lambda k: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"vo/{k}.wav"]))

pl, t = {}, 0.3
for k in KEYS:
    t += GAP.get(k, 0); pl[k] = round(t, 3); t += dur(k)
vo_end = t
END = round(vo_end + 0.3, 3)          # kapanış kartı (mağaza rozetleri) son cümleden sonra açılır
BR_AT = round(END + 0.9, 3)          # marka cümlesi kapanış kartında okunur
ROOT_DUR = round(BR_AT + dur("s99") + 0.55, 2)

def wt(k, w, n=0, d=0.0):
    xs = [x for x in AL[k] if trl(x["text"]) == trl(w)]
    return round(pl[k] + xs[n]["start"] + d, 3)

C = dict(
    s01=pl["s01"], sit=wt("s01", "sit"), voice=wt("s01", "voice"), earned=wt("s01", "earned"),
    s02=pl["s02"], scroll2=wt("s02", "scroll"), get2=wt("s02", "get"), thing2=wt("s02", "thing"), another=wt("s02", "another"),
    s03=pl["s03"], earn3=wt("s03", "earn"),
    s04=pl["s04"], list4=wt("s04", "list"), closes=wt("s04", "closes"), ticking=wt("s04", "ticking"), break4=wt("s04", "break"), falling=wt("s04", "falling"),
    s05=pl["s05"], start5=wt("s05", "start"), end5=wt("s05", "end"), minute5=wt("s05", "minute"), stolen=wt("s05", "stolen"), planned=wt("s05", "Planned"),
    s06=pl["s06"], calm6=wt("s06", "Calm"), brown6=wt("s06", "brown"),
    s07=pl["s07"], tap7=wt("s07", "tap"), offer7=wt("s07", "offer"), not7=wt("s07", "not", 1), allowed=wt("s07", "allowed"),
    s08=pl["s08"], breathe8=wt("s08", "breathe"), in8=wt("s08", "In"), out8=wt("s08", "out"), free8=wt("s08", "free"),
    s09=pl["s09"], minute9=wt("s09", "minute"), tap9=wt("s09", "tap"), end=END,
)
json.dump({"pl": pl, "C": C, "root": ROOT_DUR}, open("data/place.json", "w"), indent=1)
open("data/timing.js", "w").write("window.T = " + json.dumps({"pl": pl, "C": C, "root": ROOT_DUR}) + ";\n")

# altyazı: en çok 3 kelime / 18 karakter, noktalama sonunda böl
chunks = []
for k in KEYS:
    cur = []
    for i, w in enumerate(AL[k]):
        cur.append({"t": w["text"], "s": round(pl[k] + w["start"], 3), "e": round(pl[k] + w["end"], 3)})
        if w["text"].endswith((".", "?", ",")) or len(cur) >= 3 or len(" ".join(x["t"] for x in cur)) >= 18 or i == len(AL[k]) - 1:
            chunks.append(cur); cur = []
caps = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0]["s"] - 0.04 if i + 1 < len(chunks) else c[-1]["e"] + 0.5
    caps.append({"start": round(c[0]["s"] - 0.04, 3), "end": round(min(c[-1]["e"] + 0.45, nxt), 3), "words": c})
open("data/captions.js", "w").write("window.CAPTIONS = " + json.dumps(caps, ensure_ascii=False) + ";\n")

# ---------------- ses karışımı ----------------
N = int(SR * ROOT_DUR)
def add(dst, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(dst): return
    x = x[: len(dst) - i]; dst[i:i + len(x)] += x * g
def rd(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        return a.reshape(-1, w.getnchannels()).mean(1)
def env(n, a=0.005, d=0.15):
    x = np.arange(n) / SR; return np.minimum(x / a, 1) * np.exp(-x / d)
def pop():
    n = int(SR * 0.18); x = np.arange(n) / SR; f = 520 * np.exp(-x * 14) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.05) * 0.8
def tick():
    n = int(SR * 0.05); return rng.uniform(-1, 1, n) * env(n, 0.001, 0.008) * 0.5
def whoosh(d=0.35):
    n = int(SR * d); x = rng.uniform(-1, 1, n); y = np.zeros(n); acc = 0.0; f = np.linspace(0.03, 0.25, n)
    for i in range(n): acc += f[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.pi * np.arange(n) / n) ** 2 * 1.8
def chime(base=660):
    n = int(SR * 0.9); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * base * m * x) * a for m, a in ((1, 1), (1.5, .5), (2, .35))) * env(n, 0.003, 0.28) * 0.35
def thud():
    n = int(SR * 0.4); x = np.arange(n) / SR; return np.sin(2 * np.pi * 70 * np.exp(-x * 5) * x * 3 + 2 * np.pi * 55 * x) * env(n, 0.002, 0.12) * 0.9

voice = np.zeros(N)
for k, at in pl.items(): add(voice, rd(f"vo/{k}.wav"), at)
add(voice, rd("vo/s99.wav"), BR_AT)
sfx = np.zeros(N)
# efektler az
add(sfx, thud(), C["earned"], 0.25)
for k in ("scroll2", "thing2", "another"): add(sfx, tick(), C[k], 0.25)
add(sfx, whoosh(0.4), C["falling"] - 0.1, 0.25)
add(sfx, chime(587), C["end5"], 0.25)
add(sfx, pop(), C["calm6"], 0.3)
add(sfx, pop(), C["tap7"], 0.3)
add(sfx, chime(784), C["allowed"], 0.25)
add(sfx, chime(523), C["free8"], 0.25)
add(sfx, pop(), C["tap9"], 0.3)
add(sfx, whoosh(0.5), END - 0.15, 0.3)

# müzik: çok yavaş gece pad (Am9 - Fmaj7 - Cmaj7 - G6), konuşmada kısılır
def pad(ch, d):
    n = int(SR * d); x = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) + 0.3 * np.sin(4 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) for m in ch)
    return y * np.minimum(x / 0.6, 1) * np.minimum((d - x) / 0.6, 1) / len(ch)
music = np.zeros(N); BAR = 3.0; prog = [[45, 52, 59, 64], [41, 52, 57, 64], [48, 55, 59, 64], [43, 52, 59, 64]]; t0, b = 0.0, 0
while t0 < ROOT_DUR:
    add(music, pad(prog[b % 4], BAR + 0.3), t0, 0.16); t0 += BAR; b += 1
envv = np.convolve(np.abs(voice), np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
music *= 1 - 0.65 * np.clip(envv / 0.04, 0, 1)
fs = int((ROOT_DUR - 1.0) * SR); music[fs:] *= np.linspace(1, 0, N - fs)

import re as _re
_h = open("index.html").read(); _f = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")
_h = _re.sub(r'(id="(?:root|scene|mix|ov2)"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + _f(ROOT_DUR), _h)
_h = _re.sub(r'(id="root"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + _f(ROOT_DUR), _h)
_h = _re.sub(r'(id="endcard"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+', lambda m: m.group(1) + _f(END) + m.group(2) + _f(ROOT_DUR - END), _h)
_h = _re.sub(r'(id="capsw"[^>]*data-duration=")[\d.]+', lambda m: m.group(1) + _f(END), _h)
# ekran kaydı (başa 3 sn sabit kare): Calm my mind dokunuşu 1.383 sn
V = (C["s06"] - 0.3, C["s08"] - 0.25)
VID = {"vA": (V[0], V[1] - V[0], 1.383 + 3 - (C["calm6"] - V[0]))}
for vid, (st, du, ms) in VID.items():
    _h = _re.sub(r'(id="%s"[^>]*data-start=")[\d.]+(" data-duration=")[\d.]+(" data-media-start=")[\d.]+' % vid, lambda m: m.group(1) + _f(st) + m.group(2) + _f(du) + m.group(3) + _f(ms), _h)
open("index.html", "w").write(_h)
os.makedirs("assets/audio", exist_ok=True)
mix = np.clip(np.stack([voice + sfx * 0.5 + music * 0.5] * 2, axis=1), -1, 1)
raw = "assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "44100", "assets/audio/mix.wav"], check=True)
os.remove(raw)
print("vo_end", round(vo_end, 2), "end", END, "root", ROOT_DUR); print(json.dumps(C))
