"""Tuzak videosu ses karışımı: seslendirme (Türkçe anlatım + İngilizce telaffuz/örnekler) + uygulamadaki dokunma ve
klavye sesleri + sahne vurguları (TUZAK damgası, doğru şık, geçiş vınlaması) + gerilimli hafif müzik altlığı.
Kullanım: python3 tools/make_mix.py <süre>  (çıktı: assets/audio/mix.wav)
"""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); REPO = os.path.join(ROOT, "..")
SR = 44100; rng = np.random.default_rng(7)
src6 = open(os.path.join(REPO, "07-part6-lig-turnuvasi", "tools", "make_mix.py")).read()
g6 = {"SR": SR, "rng": rng, "np": np, "subprocess": subprocess}
exec(src6[src6.index("def read_wav"):src6.index("voice = np.zeros")], g6)
read_wav, tap, choice_ok, jump, tick, add = (g6[k] for k in "read_wav tap choice_ok jump tick add".split())
srcm = open(os.path.join(REPO, "01-tanitim-videosu", "tools", "make_audio.py")).read().split("# ---------------- müzik")[0]
gm = {"__file__": "/dev/null/x"}; exec(srcm.replace("os.makedirs(OUT, exist_ok=True)", ""), gm)
pad, pluck, kick, hat = (gm[k] for k in "pad pluck kick hat".split())

ev = json.load(open(os.path.join(ROOT, "data", "sfx.json")))
place = json.load(open(os.path.join(ROOT, "data", "place.json")))
import sys
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else ev[-1][0] + 0.2; N = int(SR * DUR)

voice = np.zeros(N, dtype=np.float64)
for k, at in place.items():
    add(voice, read_wav(os.path.join(ROOT, "assets", "vo", k + ".wav")), at)

def whoosh(d=0.32):  # kart kaydırma: yükselip alçalan filtreli gürültü
    n = int(SR * d); x = rng.uniform(-1, 1, n); y = np.zeros(n); f = np.linspace(0.05, 0.3, n); acc = 0.0
    for i in range(n): acc += f[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.pi * np.arange(n) / n) ** 2 * 1.6

def low(d=0.22):  # "tekrara" tonu
    t = np.arange(int(SR * d)) / SR; return (np.sin(2 * np.pi * 330 * t) + 0.5 * np.sin(2 * np.pi * 247 * t)) * np.exp(-t / 0.08) * 0.35

def stamp(d=0.35):  # damga: alçak gümleme + kısa gürültü
    t = np.arange(int(SR * d)) / SR
    return (np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t / 0.09) + rng.uniform(-1, 1, len(t)) * np.exp(-t / 0.02) * 0.5) * 0.9

def buzz(d=0.32):  # yanlış cevap sesi
    t = np.arange(int(SR * d)) / SR
    return np.sign(np.sin(2 * np.pi * 140 * t)) * 0.18 * np.exp(-t / 0.2)

sfx = np.zeros(N)
for t, name in ev:
    if name.startswith("tap:"): add(sfx, tap(), t, 1.0)
    elif name.startswith("key:"): add(sfx, tick(1500, 0.04), t, 0.6)
    elif name == "fx:tuzak": add(sfx, stamp(), t, 1.0); add(sfx, buzz(), t + 0.05, 0.8)
    elif name in ("fx:phone", "fx:back", "fx:exam2"): add(sfx, whoosh(), t - 0.1, 0.9)
    elif name in ("fx:e1", "fx:e2"): add(sfx, whoosh(0.2), t, 0.5)
    elif name == "fx:neq": add(sfx, low(), t, 0.8)
    elif name == "fx:pair": add(sfx, tap(), t, 0.8)
    elif name == "fx:ok": add(sfx, choice_ok(), t, 0.9)
    elif name == "fx:dur": add(sfx, stamp(0.25), t, 0.6)

# müzik altlığı: sakin, oyunsu (C - Am - F - G), konuşmada kısılır
music = np.zeros(N); BEAT = 60 / 104; prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am - F - C - G
t0, bar = 0.0, 0
while t0 < DUR:
    ch = prog[bar % 4]
    s = pad(ch, 4 * BEAT + 0.1); add(music, s, t0, 0.18)
    for k in range(8): add(music, pluck(ch[[0, 1, 2, 1, 2, 1, 0, 2][k]] + 12), t0 + k * BEAT / 2, 0.12)
    for k in range(4):
        if k in (0, 2): add(music, kick(), t0 + k * BEAT, 0.25)
        add(music, hat(), t0 + k * BEAT + BEAT / 2, 0.06)
    t0 += 4 * BEAT; bar += 1
env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
music *= 1 - 0.6 * np.clip(env / 0.04, 0, 1)
fs = int((DUR - 1.2) * SR); music[fs:] *= np.linspace(1, 0, N - fs)

tmp = os.path.join(ROOT, "assets", "audio", "_mix_raw.wav")
mix = np.clip(np.stack([voice + sfx * 0.55 + music * 0.5] * 2, axis=1), -1, 1)
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
out = os.path.join(ROOT, "assets", "audio", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9",
                "-ar", str(SR), out], check=True, stdin=subprocess.DEVNULL)
os.remove(tmp); print("ok", out, f"{DUR:.2f}s")
