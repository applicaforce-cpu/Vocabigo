"""Zamanlama (data/timing.js), ses karışımı ve index.html (tools/template.html'den)."""
import json, os, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = 44100; rng = np.random.default_rng(5)
def read(k):
    with wave.open(f"{ROOT}/assets/vo/{k}.wav") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
def dur(k): return len(read(k)) / SR
voices, caps, t = [], {}, 0.15
def say(k, gap=0.2, gain=1.0, cap=None):
    global t
    at = round(t, 3); voices.append((k, at, gain))
    caps[cap or k] = [[w["text"], round(at + w["start"], 3), round(at + w["end"], 3)] for w in json.load(open(f"{ROOT}/assets/vo/{k}.align.json"))["words"]]
    t = at + dur(k) + gap; return at
m = {}
say("n1", 0.3); m["tr"] = round(t - 0.05, 3); say("n2", 0.45)
m["try1"] = round(t, 3); t += 0.2; say("bad", 0.35)
m["bad"] = round(t, 3); t += 0.2; say("m1", 0.9)
m["shadow"] = round(t, 3); t += 0.1; say("m2", 0.25)
for n in (1, 2):  # iki tur: model + 0,5 sn geriden sen
    at = say("model", 0, 0.95, cap=f"model{n}"); voices.append(("good", round(at + 0.5, 3), 0.55)); m[f"r{n}"] = at; t = at + 0.5 + dur("good") + 0.25
m["try2"] = round(t, 3); t += 0.1; say("m3", 0.15); say("good", 0.3, cap="good2")
m["good"] = round(t, 3); t += 0.3; say("n4", 0.35)
m["reply"] = round(t, 3); t += 0.2; say("reply", 0.35)
m["cta"] = round(t, 3); t += 0.15; say("cta", 0.3)
DUR = round(max(t, m["cta"] + 3.4), 2)
json.dump({"duration": DUR, "marks": m, "caps": caps}, open(f"{ROOT}/data/timing.json", "w"))
open(f"{ROOT}/data/timing.js", "w").write("window.T=" + open(f"{ROOT}/data/timing.json").read() + ";")
N = int(SR * DUR)
def add(buf, s, at, g=1.0):
    i = min(int(at * SR), len(buf)); e = min(len(buf), i + len(s)); buf[i:e] += s[: e - i] * g
def tone(f, d, decay):
    x = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * f * x) * np.exp(-x / decay) * np.minimum(1, x / 0.005)
def whoosh(d=0.35):
    n = int(SR * d); y = np.convolve(rng.uniform(-1, 1, n), np.ones(24) / 24, mode="same"); return y * np.sin(np.pi * np.arange(n) / n) ** 2
voice, sfx, music = np.zeros(N), np.zeros(N), np.zeros(N)
for k, at, g in voices: add(voice, read(k), at, g)
for k in ("try1", "bad", "shadow", "good", "reply", "cta"): add(sfx, whoosh(), m[k] - 0.1, 0.45)
add(sfx, tone(220, 0.3, 0.1), m["bad"] + 0.15, 0.35)
for i, f in enumerate((660, 880, 1320)): add(sfx, tone(f, 0.3, 0.1), m["good"] + 0.1 + i * 0.09, 0.25)
for b in np.arange(m["tr"] + 0.1, m["try1"], 0.16): add(sfx, tone(1500, 0.04, 0.01), b, 0.18)  # "çeviriyor" tıkırtısı
# özgün sentez müzik: C - G - Am - F, hafif ve neşeli
BEAT = 60 / 104                                                                          # özgün sentez müzik
for bar in range(int(DUR / (4 * BEAT)) + 1):
    ch = [[262, 330, 392], [196, 247, 294], [220, 262, 330], [175, 220, 262]][bar % 4]
    for f in ch: add(music, tone(f / 2, 4 * BEAT, 1.6), bar * 4 * BEAT, 0.08)
    for k in range(8): add(music, tone(ch[(k * 2) % 3] * 2, 0.4, 0.12), bar * 4 * BEAT + k * BEAT / 2, 0.07)
env = np.convolve(np.abs(voice), np.ones(SR // 4) / (SR // 4), mode="same")
music *= 1 - 0.65 * np.clip(env / 0.04, 0, 1); music[-SR:] *= np.linspace(1, 0, SR)
raw = f"{ROOT}/assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice + sfx * 0.5 + music * 0.7, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=45,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", f"{ROOT}/assets/audio/mix.wav"], check=True)
os.remove(raw); print("ok", DUR, m)
h = open(f"{ROOT}/tools/template.html").read()
D = lambda a, b: round(b - a, 3)
for key, val in {"DUR": DUR, "TRY1": m["try1"], "BAD": m["bad"], "BAD_D": D(m["bad"], m["shadow"]), "TRY_D": D(m["try1"], m["bad"]), "SHADOW": m["shadow"], "SH_D": D(m["shadow"], m["good"]),
                 "GOOD": m["good"], "GOOD_D": D(m["good"], m["reply"]), "REPLY": m["reply"], "REPLY_D": D(m["reply"], m["cta"]), "CTA": m["cta"], "CTA_D": D(m["cta"], DUR)}.items():
    h = h.replace("{{" + key + "}}", str(val))
open(f"{ROOT}/index.html", "w").write(h)
