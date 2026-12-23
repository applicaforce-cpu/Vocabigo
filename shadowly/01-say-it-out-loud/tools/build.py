"""Zamanlama (data/timing.js) + ses karışımı (assets/audio/mix.wav). Kullanım: python3 tools/build.py"""
import json, os, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR, DUR = 44100, 19.8
PLACE = {"n1": 0.2, "n2": 1.95, "n3": 3.5, "n4": 4.75, "l1": 6.9, "n5": 14.1, "n6": 16.5}
rng = np.random.default_rng(3)

caps = {}
for k, at in PLACE.items():
    ws = json.load(open(f"{ROOT}/assets/vo/{k}.align.json"))["words"]
    caps[k] = [[w["text"], round(at + w["start"], 3), round(at + w["end"], 3)] for w in ws]
json.dump({"duration": DUR, "place": PLACE, "caps": caps}, open(f"{ROOT}/data/timing.json", "w"))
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
for t in (3.25, 6.45, 13.7, 16.2):
    add(sfx, whoosh(), t, 0.5)
add(sfx, tone(880, 0.25, 0.08), 10.05, 0.35); add(sfx, tone(1320, 0.3, 0.1), 10.17, 0.3)  # "sıra sende"
for i in range(22):  # fermuar açılırken tıkırtı
    add(sfx, whoosh(0.025), 13.85 + i * 0.028, 0.5)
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
music[int(10.3 * SR):int(13.6 * SR)] *= 0.35  # izleyici tekrar ederken müzik kısılır
music[-SR:] *= np.linspace(1, 0, SR)
mix = np.clip(voice + sfx * 0.5 + music * 0.7, -1, 1)
raw = f"{ROOT}/assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar", str(SR), "-ac", "2", f"{ROOT}/assets/audio/mix.wav"], check=True)
os.remove(raw)
print("ok", DUR)
