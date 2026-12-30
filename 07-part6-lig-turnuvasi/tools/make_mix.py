"""Part 6 ses karışımı: Google TTS (Chirp3-HD Puck) seslendirme + uygulamanın kendi sesleri (lig turnuvası) + sıralama yükselme sesi.

Oyun sesleri VocaBigo audio modülündeki Web Audio tasarımının aynısıdır:
doğru şık (r: 523→659→784 Hz süzülme), yaprak atlama (x: arpej), suya düşme (s: üçgen ton + su sıçraması),
dokunma (u: 58→36 Hz kısa vuruş).
Kullanım: python3 tools/make_mix.py   (çıktı: assets/audio/mix.wav)
"""
import json
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SR = 44100
rng = np.random.default_rng(5)
ev = json.load(open(os.path.join(ROOT, "data", "events.json")))
place = json.load(open(os.path.join(ROOT, "data", "place.json")))
DUR = ev[-1][0] + 0.2


def read_wav(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def sweep(f0, f1, d, kind="sine"):
    n = int(SR * d)
    f = f0 * (f1 / f0) ** (np.arange(n) / n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return 2 / np.pi * np.arcsin(np.sin(ph)) if kind == "triangle" else np.sin(ph)


def decay(n, a0, d):
    return a0 * np.exp(-np.arange(n) / SR * (6.9 / d))


def tap():
    d = 0.07
    return sweep(58, 36, d) * decay(int(SR * d), 0.24, d)


def choice_ok():  # r(): 523 -> 659 -> 784 süzülen sinüs
    d = 0.35
    n = int(SR * d)
    f = np.interp(np.arange(n) / SR, [0, 0.1, 0.22, d], [523.25, 659.25, 783.99, 783.99])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, 0.18, d)


def jump():  # x(): 523/659/784/1046 arpeji
    out = np.zeros(int(SR * 1.1))
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        d = 0.6 if i == 3 else 0.2
        s = np.sin(2 * np.pi * f * t_arr(d)) * decay(int(SR * d), 0.18, d)
        j = int(i * 0.12 * SR)
        out[j:j + len(s)] += s
    return out


def fall():  # b() üçgen düşüş tonu + su sıçraması
    d = 0.28
    s = np.zeros(int(SR * 0.9))
    tone = sweep(260, 195, d, "triangle") * decay(int(SR * d), 0.16, d)
    s[:len(tone)] += tone
    n = int(SR * 0.6)
    noise = rng.uniform(-1, 1, n)
    lp = np.convolve(noise, np.ones(18) / 18, "same")
    splash = lp * np.exp(-np.arange(n) / (SR * 0.12)) * 1.4
    j = int(0.18 * SR)
    s[j:j + n] += splash
    return s


def tick(f=1250, d=0.06):  # tahta blok benzeri kısa tık
    return np.sin(2 * np.pi * f * t_arr(d)) * decay(int(SR * d), 0.35, d * 0.6)


def add(buf, sig, at, g=1.0):
    i = int(at * SR)
    sig = sig[: max(0, len(buf) - i)]
    buf[i:i + len(sig)] += sig * g


voice = np.zeros(int(SR * DUR), dtype=np.float32)
for k, at in place.items():
    add(voice, read_wav(os.path.join(ROOT, "assets", "vo", k + ".wav")), at)

sfx = np.zeros_like(voice)
for t, name in ev:
    if name.startswith("tap:"):
        add(sfx, tap(), t, 1.0)
        if name.startswith("tap:ok:"):
            add(sfx, choice_ok(), t + 0.05, 0.9)
        elif name.startswith("tap:wrong:"):
            add(sfx, fall()[: int(SR * 0.3)], t + 0.05, 1.0)  # yalnızca üçgen "yanlış" tonu, su sesi yok

    elif name == "scroll:me2":  # sıralamada yükselme: kısa yükselen arpej
        add(sfx, jump(), t + 0.7, 0.9)
    elif name == "countdown":  # "Sen de dene" sayacı: 3 tık + kısa bitiş sesi
        for i in range(3):
            add(sfx, tick(1250), t + 0.15 + i, 0.8)
        add(sfx, tick(1750, 0.12), t + 3.1, 0.7)

tmp = os.path.join(ROOT, "assets", "audio", "_mix_raw.wav")
mix = np.clip(np.stack([voice + sfx * 0.55] * 2, axis=1), -1, 1)
with wave.open(tmp, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
out = os.path.join(ROOT, "assets", "audio", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9",
                "-ar", str(SR), out], check=True, stdin=subprocess.DEVNULL)
os.remove(tmp)
print("ok", out, f"{DUR:.2f}s")
