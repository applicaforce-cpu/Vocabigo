"""StuckFlow v16: seslendirmeyi sıraya dizer; data/timing.js (sahne ve ipucu anları), data/captions.js
(kelime kelime altyazı, kelime zamanları whisper hizalamasından) ve assets/audio/mix.wav (ses + efekt + müzik) üretir.
Kullanım: python3 tools/build.py   (önce: python3 ../../tools/tts_google.py data/lines.tsv vo en-US-Chirp3-HD-Achird 1.18)
"""
import json, os, re, subprocess, wave
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
KEYS = [f"s0{i}" for i in range(1, 10)]
GAP = {"s02": 0.3, "s03": 0.35, "s04": 0.5, "s05": 0.45, "s06": 0.5, "s07": 0.6, "s08": 0.35, "s09": 0.6}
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
    s01=pl["s01"], am=wt("s01", "AM"), exhausted=wt("s01", "exhausted"), brain=wt("s01", "brain"), meeting=wt("s01", "meeting"),
    s02=pl["s02"], y2019=wt("s02", "2019"), list2=wt("s02", "list"), song=wt("s02", "song"), years=wt("s02", "years"),
    s03=pl["s03"], stop=wt("s03", "stop"), only=wt("s03", "only"), louder=wt("s03", "louder"),
    s04=pl["s04"], fight=wt("s04", "fight"), give=wt("s04", "Give"), slower=wt("s04", "slower"), follow4=wt("s04", "follow"),
    s05=pl["s05"], light5=wt("s05", "light"), loop5=wt("s05", "loop"), follow5=wt("s05", "Follow"), breathing=wt("s05", "breathing"),
    s06=pl["s06"], warm6=wt("s06", "warm"), dim=wt("s06", "dim"), bright=wt("s06", "bright"), going=wt("s06", "going"),
    s07=pl["s07"], mind7=wt("s07", "Mind"), slow7=wt("s07", "Slow"), drifts=wt("s07", "drifts"), follow7=wt("s07", "follow"),
    s08=pl["s08"], warm8=wt("s08", "Warm"), on8=wt("s08", "on"), softens=wt("s08", "softens"),
    s09=pl["s09"], send=wt("s09", "Send"), awake=wt("s09", "awake"), end=END,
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
add(sfx, pop(), C["meeting"] - 0.05, 0.5)
for k in ("y2019", "list2", "song"): add(sfx, tick(), C[k], 0.5)
add(sfx, thud(), C["louder"], 0.4)
for at in (C["s04"], END): add(sfx, whoosh(0.6), at - 0.2, 0.35)
add(sfx, pop(), C["slow7"], 0.4)
add(sfx, chime(523), C["on8"] - 0.05, 0.4)

# müzik: gece pad (Dm9 - Bbmaj7 - Gm9 - Am7), yavaş, konuşmada kısılır
def pad(ch, d):
    n = int(SR * d); x = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) + 0.3 * np.sin(4 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) for m in ch)
    return y * np.minimum(x / 0.6, 1) * np.minimum((d - x) / 0.6, 1) / len(ch)
music = np.zeros(N); BAR = 3.2; prog = [[50, 57, 64, 69], [46, 53, 57, 62], [43, 50, 57, 62], [45, 52, 55, 64]]; t0, b = 0.0, 0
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
# ekran kaydı (başa 3 sn sabit kare): Slow Anchor dokunuşu 5.88 sn, Warm light On dokunuşu 12.996 sn
VA = (C["slow7"] - 0.25, C["s08"] - 0.2); VB = (C["s08"] - 0.2, C["s09"] - 0.3)
VID = {"vA": (VA[0], VA[1] - VA[0], 5.88 - (C["slow7"] - VA[0])), "vB": (VB[0], VB[1] - VB[0], 12.996 - (C["on8"] - VB[0]))}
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
