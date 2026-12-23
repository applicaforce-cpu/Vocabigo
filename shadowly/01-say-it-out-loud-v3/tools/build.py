"""Zamanlama (data/timing.js) + ses karışımı (assets/audio/mix.wav). Kullanım: python3 tools/build.py"""
import json, os, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = 44100
def vodur(k):
    with wave.open(f"{ROOT}/assets/vo/{k}.wav") as w:
        return w.getnframes() / w.getframerate()
PLACE = {"n1": 0.15, "n2": 1.85, "n3": 3.15, "n4": 4.3}
t, segs = 6.2, []
for i in range(1, 7):  # garson: sadece dinle; müşteri (çift): dinle + tekrar et
    k = f"d{i}"; PLACE[k] = round(t + 0.1, 3); end = PLACE[k] + vodur(k)
    seg = {"k": k, "i": i, "at": round(t, 3)}
    if i % 2 == 0:
        seg["turn"] = round(end + 0.1, 3); t = seg["turn"] + vodur(k) * 0.85 + 0.1
    else:
        t = end + 0.15
    seg["end"] = round(t, 3); segs.append(seg)
OPEN = round(t, 3); PLACE["n5"] = OPEN + 0.3
END = round(PLACE["n5"] + vodur("n5") + 0.25, 3); PLACE["n6"] = END + 0.15
DUR = round(max(PLACE["n6"] + vodur("n6") + 0.3, END + 3.4), 2)
rng = np.random.default_rng(3)

caps = {}
for k, at in PLACE.items():
    ws = json.load(open(f"{ROOT}/assets/vo/{k}.align.json"))["words"]
    caps[k] = [[w["text"], round(at + w["start"], 3), round(at + w["end"], 3)] for w in ws]
json.dump({"duration": DUR, "segs": segs, "open": OPEN, "end": END, "place": PLACE, "caps": caps}, open(f"{ROOT}/data/timing.json", "w"))
open(f"{ROOT}/data/timing.js", "w").write("window.T=" + open(f"{ROOT}/data/timing.json").read() + ";")

N = int(SR * DUR)
def add(buf, s, t, g=1.0):
    i = min(int(t * SR), len(buf)); e = min(len(buf), i + len(s)); buf[i:e] += s[: e - i] * g
def read(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
def tone(f, d, decay):
    t = np.arange(int(SR * d)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / decay) * np.minimum(1, t / 0.005)
def whoosh(d=0.35):
    n = int(SR * d); x = rng.uniform(-1, 1, n)
    y = np.convolve(x, np.ones(24) / 24, mode="same")
    return y * np.sin(np.pi * np.arange(n) / n) ** 2

voice, sfx, music = np.zeros(N), np.zeros(N), np.zeros(N)
for k, at in PLACE.items():
    add(voice, read(f"{ROOT}/assets/vo/{k}.wav"), at)
for t in (2.95, 5.95, OPEN - 0.05, END - 0.05):
    add(sfx, whoosh(), t, 0.5)
for g in segs:
    if "turn" in g:
        add(sfx, tone(880, 0.2, 0.06), g["turn"] - 0.05, 0.25); add(sfx, tone(1320, 0.25, 0.08), g["turn"] + 0.06, 0.2)
for i in range(16):  # fermuar açılırken tıkırtı
    add(sfx, whoosh(0.025), OPEN + 0.1 + i * 0.028, 0.5)
# özgün, sentezlenmiş müzik altlığı (telifsiz): C - Am - F - G
BEAT = 60 / 100
for bar in range(int(DUR / (4 * BEAT)) + 1):
    ch = [[262, 330, 392], [220, 262, 330], [175, 220, 262], [196, 247, 294]][bar % 4]
    for k in range(8):
        add(music, tone(ch[[0, 1, 2, 1, 0, 2, 1, 2][k]] * 2, 0.5, 0.14), bar * 4 * BEAT + k * BEAT / 2, 0.14)
    for f in ch:
        add(music, tone(f, 4 * BEAT, 1.6), bar * 4 * BEAT, 0.06)
env = np.convolve(np.abs(voice), np.ones(SR // 4) / (SR // 4), mode="same")
music *= 1 - 0.6 * np.clip(env / 0.04, 0, 1)
for g in segs:
    if "turn" in g:
        music[int(g["turn"] * SR):int(g["end"] * SR)] *= 0.5  # izleyici tekrar ederken müzik kısılır
music[-SR:] *= np.linspace(1, 0, SR)
mix = np.clip(voice + sfx * 0.5 + music * 0.7, -1, 1)
raw = f"{ROOT}/assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar", str(SR), "-ac", "2", f"{ROOT}/assets/audio/mix.wav"], check=True)
os.remove(raw)
print("ok", DUR)
