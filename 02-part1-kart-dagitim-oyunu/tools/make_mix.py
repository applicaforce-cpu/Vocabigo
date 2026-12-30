"""Part 1 ses karışımı: Google Cloud TTS (Chirp3-HD Puck) seslendirme satırları + uygulamanın kendi oyun sesleri.

Oyun sesleri VocaBigo'nun audio modülündeki Web Audio tasarımının aynısıdır
(doğru cevap arpeji, yanlış cevap tonu, kart karıştırma sesi, tuş tıkı).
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
DUR = 39.1
rng = np.random.default_rng(3)


def read_wav(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def osc(freqs, d, kind="sine"):
    t = t_arr(d)
    ph = 2 * np.pi * np.cumsum(freqs if np.ndim(freqs) else np.full(len(t), freqs)) / SR
    if kind == "triangle":
        return 2 / np.pi * np.arcsin(np.sin(ph))
    return np.sin(ph)


def expenv(n, a0, a1, d):
    return a0 * (a1 / a0) ** (np.minimum(np.arange(n) / SR, d) / d)


def correct():  # uygulamadaki x(): 523/659/784/1046 sinüs arpeji
    out = np.zeros(int(SR * 1.1))
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        d = 0.6 if i == 3 else 0.2
        s = osc(f, d) * expenv(int(SR * d), 0.18, 0.001, d)
        j = int(i * 0.12 * SR)
        out[j:j + len(s)] += s
    return out


def wrong():  # uygulamadaki b(): üçgen 260→195 Hz
    d = 0.28
    n = int(SR * d)
    f = expenv(n, 260, 195, 0.25)
    return osc(f, d, "triangle") * expenv(n, 0.16, 0.001, d)


def shuffle():  # uygulamadaki v(): bant geçiren gürültü süpürmesi
    d = 0.3
    n = int(SR * d)
    noise = rng.uniform(-1, 1, n)
    # basit süpürme: iki farklı yumuşatma arasında geçiş
    k1 = np.convolve(noise, np.ones(24) / 24, "same")
    k2 = noise - np.convolve(noise, np.ones(4) / 4, "same")
    mix = np.linspace(0, 1, n)
    s = k1 * (1 - mix) * 3 + k2 * mix
    e = np.minimum(np.arange(n) / (0.09 * SR), 1) * expenv(n, 1, 0.0005, d)
    return s * e * 0.28


def key():  # telefon klavyesi tıkı
    d = 0.035
    n = int(SR * d)
    s = rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / (SR * 0.004)) * 0.25
    s += osc(1800, d) * np.exp(-np.arange(n) / (SR * 0.006)) * 0.08
    return s


def tap():  # ekrana dokunma
    d = 0.06
    n = int(SR * d)
    return osc(expenv(n, 90, 45, d), d) * np.exp(-np.arange(n) / (SR * 0.012)) * 0.3


def add(buf, sig, at, g=1.0):
    i = int(at * SR)
    sig = sig[: max(0, len(buf) - i)]
    buf[i:i + len(sig)] += sig * g


ev = json.load(open(os.path.join(ROOT, "data", "events.json")))
place = json.load(open(os.path.join(ROOT, "data", "place.json")))

# --- seslendirme ---
voice = np.zeros(int(SR * DUR), dtype=np.float32)
for k, at in place.items():
    add(voice, read_wav(os.path.join(ROOT, "assets", "vo", k + ".wav")), at)

# --- oyun sesleri ---
sfx = np.zeros_like(voice)
words = {1: "candy", 2: "mechanic", 3: "staff", 4: "nutrition", 5: "shine"}
card = 0
t_start = None
pauses = []
for t, name in ev:
    if name == "tap_level":
        add(sfx, tap(), t)
    elif name.startswith("card"):
        card += 1
        add(sfx, shuffle(), t - 0.45, 0.9)
        pauses = []
    elif name == "type_start":
        t_start = t
        add(sfx, tap(), t - 0.35, 0.8)  # yazı kutusuna dokunma
    elif name == "pause":
        pauses.append(t)
    elif name == "type_end":
        w = words[card]
        # harfleri yazma süresine yay; duraklama varsa ilk kısım duraklamadan önce biter
        if pauses:
            p = pauses[0]
            first = 4
            pause_len = {2: 1.2, 4: 1.4}[card]  # record_gameplay.js PLAN ile aynı
            times = list(np.linspace(t_start, p - 0.05, first)) + list(np.linspace(p + pause_len, t, len(w) - first))
        else:
            times = list(np.linspace(t_start, t, len(w)))
        for kt in times:
            add(sfx, key(), kt, 0.9)
    elif name == "submit":
        add(sfx, key(), t, 1.1)
        if card == 5:
            add(sfx, wrong(), t + 0.35, 1.0)
        else:
            add(sfx, correct(), t + 0.35, 0.9)

tmp = os.path.join(ROOT, "assets", "audio", "_mix_raw.wav")
mix = np.stack([voice + sfx * 0.55, voice + sfx * 0.55], axis=1)
mix = np.clip(mix, -1, 1)
with wave.open(tmp, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())

out = os.path.join(ROOT, "assets", "audio", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9",
                "-ar", str(SR), out], check=True)
os.remove(tmp)
print("ok", out)
