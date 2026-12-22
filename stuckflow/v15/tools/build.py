"""StuckFlow v15: seslendirmeyi sıraya dizer; data/timing.js (sahne ve ipucu anları), data/captions.js
(kelime kelime altyazı, kelime zamanları whisper hizalamasından) ve assets/audio/mix.wav (ses + efekt + müzik) üretir.
Kullanım: python3 tools/build.py   (önce: python3 ../../tools/tts_google.py data/lines.tsv vo en-US-Chirp3-HD-Aoede 1.18)
"""
import json, os, re, subprocess, wave
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
KEYS = [f"s0{i}" for i in range(1, 9)]
GAP = {"s02": 0.4, "s03": 0.5, "s04": 0.5, "s05": 0.5, "s06": 0.7, "s07": 0.4, "s08": 0.7}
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
    s01=pl["s01"], mess=wt("s01", "mess"), eleven=wt("s01", "eleven"), today=wt("s01", "today"),
    s02=pl["s02"], care=wt("s02", "care"), clean=wt("s02", "Clean"), hour=wt("s02", "hour"), later=wt("s02", "later"),
    s03=pl["s03"], trick=wt("s03", "trick"), whole=wt("s03", "whole"), promise=wt("s03", "Promise", 1), five=wt("s03", "five"), timer=wt("s03", "timer"), stop=wt("s03", "stop"),
    s04=pl["s04"], tiny=wt("s04", "tiny"), throw=wt("s04", "Throw"), stack=wt("s04", "Stack"), put=wt("s04", "Put"),
    s05=pl["s05"], hard=wt("s05", "hard"), moving=wt("s05", "moving"), going=wt("s05", "going"),
    s06=pl["s06"], routines=wt("s06", "routines"), start6=wt("s06", "Start"), runs=wt("s06", "runs"),
    s07=pl["s07"], tick=wt("s07", "Tick"), step7=wt("s07", "step"), three=wt("s07", "Three"), done=wt("s07", "done"),
    s08=pl["s08"], walking=wt("s08", "walking"), week=wt("s08", "week"), end=END,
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
for at in (C["s03"], C["s06"], END): add(sfx, whoosh(), at - 0.12, 0.45)
add(sfx, thud(), C["later"], 0.35)
for k in ("throw", "stack", "put"): add(sfx, tick(), C[k], 0.55)
add(sfx, pop(), C["start6"], 0.5)
add(sfx, chime(659), C["done"] - 0.1, 0.5)

# müzik: sakin pad (Am - F - C - G), konuşmada kısılır
def pad(ch, d):
    n = int(SR * d); x = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) + 0.3 * np.sin(4 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) for m in ch)
    return y * np.minimum(x / 0.6, 1) * np.minimum((d - x) / 0.6, 1) / len(ch)
music = np.zeros(N); BAR = 2.4; prog = [[50, 57, 65], [46, 53, 62], [48, 55, 64], [45, 52, 60]]; t0, b = 0.0, 0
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
# ekran kaydı klipleri (kayıt başına 3 sn sabit kare eklendi): Start dokunuşu 4.514 sn, ilk adım 7.382 sn
VA = (C["s06"] - 0.4, C["s07"] - 0.15); VB = (C["s07"] - 0.15, C["s08"] - 0.3)
VID = {"vA": (VA[0], VA[1] - VA[0], 4.514 - (C["start6"] - VA[0])), "vB": (VB[0], VB[1] - VB[0], 7.382 - (C["step7"] - VB[0]))}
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
