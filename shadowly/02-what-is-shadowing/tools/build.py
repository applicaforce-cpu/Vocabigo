"""Zamanlama + dalga zarfları (data/timing.js) ve ses karışımı (assets/audio/mix.wav)."""
import json, os, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR, DELAY = 44100, 0.5
rng = np.random.default_rng(11)
def read(k):
    with wave.open(f"{ROOT}/assets/vo/{k}.wav") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
def dur(k): return len(read(k)) / SR
def words(k, at): return [[w["text"], round(at + w["start"], 3), round(at + w["end"], 3)] for w in json.load(open(f"{ROOT}/assets/vo/{k}.align.json"))["words"]]
def envelope(k, n=56):
    a = np.abs(read(k)); e = np.array([c.mean() for c in np.array_split(a, n)]); return [round(float(v), 3) for v in np.clip(e / np.percentile(e, 95), 0.06, 1)]

voices, t = [], 0.15      # (ses, başlangıç, kazanç)
def say(k, gap=0.2, gain=1.0):
    global t
    at = round(t, 3); voices.append((k, at, gain)); t = at + dur(k) + gap; return at
marks, lines, caps = {}, [], {}
def narr(k, gap=0.2):
    at = say(k, gap); caps[k] = words(k, at); return at
narr("n1", 0.3); marks["explain"] = round(t - 0.1, 3); narr("n2", 0.25); narr("n3", 0.3)
for mode, cue, gap in (("listen", "s1", 0.15), ("shadow", "s2", 0.2), ("solo", "s3", 0.15)):
    marks[mode] = round(t - 0.1, 3); narr(cue, gap)
    for k, who in (("a", "A"), ("b", "B")):
        d = dur(k); at = round(t, 3); seg = {"mode": mode, "k": k, "who": who, "at": at, "dur": round(d, 3), "env": envelope(k), "words": words(k, at)}
        if mode == "listen":
            say(k, 0.25)
        elif mode == "shadow":  # "sen": 0,5 sn geriden gelen ikinci ses
            say(k, 0, 0.9); voices.append(("e" + k, round(at + DELAY, 3), 0.55)); t = max(t, at + DELAY + dur("e" + k)) + 0.25
        else:  # yalnız: cümle süresi kadar sessiz sıra
            seg["turn"] = at; t = at + d * 1.05 + 0.3
        seg["end"] = round(t - 0.05, 3); lines.append(seg)
marks["app"] = round(t, 3); t += 0.15; narr("n4", 0.25)
marks["cta"] = round(t, 3); t += 0.15; cta = say("cta", 0.3)
DUR = round(max(t, marks["cta"] + 3.4), 2)
json.dump({"duration": DUR, "delay": DELAY, "marks": marks, "caps": caps, "lines": lines}, open(f"{ROOT}/data/timing.json", "w"))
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
for k in ("explain", "listen", "app", "cta"): add(sfx, whoosh(), marks[k] - 0.1, 0.5)
for s in lines:
    if s["mode"] == "solo": add(sfx, tone(880, 0.2, 0.06), s["at"] - 0.06, 0.25); add(sfx, tone(1320, 0.25, 0.08), s["at"] + 0.05, 0.2)
# özgün sentez müzik (telifsiz): Am - F - C - G, 92 bpm, marimba benzeri
BEAT = 60 / 92
for bar in range(int(DUR / (4 * BEAT)) + 1):
    ch = [[220, 262, 330], [175, 220, 262], [262, 330, 392], [196, 247, 294]][bar % 4]
    for k, n in enumerate((0, 2, 1, 2)): add(music, tone(ch[n] * 2, 0.6, 0.16), bar * 4 * BEAT + k * BEAT, 0.13)
    for f in ch: add(music, tone(f / 2, 4 * BEAT, 1.8), bar * 4 * BEAT, 0.07)
env = np.convolve(np.abs(voice), np.ones(SR // 4) / (SR // 4), mode="same")
music *= 1 - 0.65 * np.clip(env / 0.04, 0, 1)
for s in lines:
    if s["mode"] == "solo": music[int(s["at"] * SR):int(s["end"] * SR)] *= 0.4
music[-SR:] *= np.linspace(1, 0, SR)
raw = f"{ROOT}/assets/audio/_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice + sfx * 0.5 + music * 0.7, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", f"{ROOT}/assets/audio/mix.wav"], check=True)
os.remove(raw); print("ok", DUR, marks)

# kompozisyon: şablondaki süreleri doldur
m = marks
h = open(f"{ROOT}/tools/template.html").read()
for key, val in {"DUR": DUR, "HOOK": m["explain"], "EXP_D": round(m["listen"] - m["explain"], 3), "LISTEN": m["listen"], "PR_D": round(m["app"] - m["listen"], 3),
                 "APP": m["app"], "APP_D": round(m["cta"] - m["app"], 3), "CTA": m["cta"], "CTA_D": round(DUR - m["cta"], 3)}.items():
    h = h.replace("{{" + key + "}}", str(val))
open(f"{ROOT}/index.html", "w").write(h)
