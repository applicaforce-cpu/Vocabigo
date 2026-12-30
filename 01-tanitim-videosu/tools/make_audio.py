"""VocaBigo tanıtım videosu için müzik ve efektleri sentezler (telifsiz, deterministik). Sahne zamanları index.html ve tools/make_voice.py ile aynıdır.

Çıktı: ../assets/audio/music.wav ve ../assets/audio/sfx.wav (44.1 kHz, stereo, DUR sn)
Kullanım: python3 tools/make_audio.py
"""
import os
import wave

import numpy as np

SR = 44100
DUR = 25.4
# sahne başlangıçları (sn) — Puck seslendirmesine göre, index.html ile aynı
S2, LOGO, CAP1, CAP2, CAP3, CAP4, CTA = 3.77, 6.47, 8.45, 13.53, 15.4, 18.06, 20.54
N = int(SR * DUR)
BPM = 120
BEAT = 60 / BPM
rng = np.random.default_rng(7)  # sabit tohum: her çalıştırmada aynı ses

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
os.makedirs(OUT, exist_ok=True)


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(round(at * SR))
    if i < 0:
        sig = sig[-i:]
        i = 0
    if i >= len(buf) or len(sig) == 0:
        return
    sig = sig[: len(buf) - i]
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[i : i + len(sig), 0] += sig * gain * l * 1.414
    buf[i : i + len(sig), 1] += sig * gain * r * 1.414


def env(n, a=0.005, d=0.2, s=0.0, r=0.05):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-6), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-6)))
    rel = int(r * SR)
    if rel and rel < n:
        e[-rel:] *= np.linspace(1, 0, rel)
    return e


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def lowpass(x, cutoff):
    # tek kutuplu basit alçak geçiren filtre
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


# ---------------- enstrümanlar ----------------
def kick():
    t = t_arr(0.35)
    f = 50 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def snare_clap():
    t = t_arr(0.25)
    noise = rng.uniform(-1, 1, len(t))
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    return (noise * 0.7 * np.exp(-t * 16) + body * 0.5)


def hat(open_=False):
    t = t_arr(0.12 if not open_ else 0.3)
    n = rng.uniform(-1, 1, len(t))
    n = n - np.concatenate([[0], n[:-1]])  # yüksek geçiren
    return n * np.exp(-t * (60 if not open_ else 14)) * 0.5


def pluck(note, d=0.35):
    t = t_arr(d)
    f = hz(note)
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t))
    return s * env(len(t), 0.003, 0.12, 0.0, 0.05) * 0.5


def bass(note, d):
    t = t_arr(d)
    f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sign(np.sin(2 * np.pi * f * t)) * 0.4
    return s * env(len(t), 0.004, 0.35, 0.55, 0.04) * 0.6


def pad(notes, d):
    t = t_arr(d)
    s = np.zeros(len(t))
    for n in notes:
        for det in (-0.12, 0.0, 0.12):
            f = hz(n + det)
            s += 2 * ((f * t) % 1) - 1  # testere dişi
    s = lowpass(s / (len(notes) * 3), 1400)
    e = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.3)
    return s * e * 0.5


def chime(freqs, step=0.12, last=0.6):
    out = np.zeros(int(SR * (step * len(freqs) + last + 0.1)))
    for i, f in enumerate(freqs):
        d = last if i == len(freqs) - 1 else 0.25
        t = t_arr(d)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * (4 if d > 0.3 else 10))
        j = int(i * step * SR)
        out[j : j + len(s)] += s
    return out * 0.35


def pop(f=900):
    t = t_arr(0.12)
    fr = f * (1 + 1.2 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 40) * 0.6


def tick():
    t = t_arr(0.03)
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 200) * 0.35


def whoosh(d=0.45, up=True):
    t = t_arr(d)
    n = rng.uniform(-1, 1, len(t))
    cut = np.linspace(400, 5000, len(t)) if up else np.linspace(5000, 400, len(t))
    # zamanla değişen filtre: blok blok
    y = np.zeros_like(n)
    blk = 512
    for i in range(0, len(n), blk):
        y[i : i + blk] = lowpass(n[i : i + blk], cut[min(i, len(cut) - 1)])
    e = np.sin(np.pi * t / d) ** 2
    return y * e * 1.2


def riser(d):
    t = t_arr(d)
    f = 200 * (2 ** (t / d * 2.5))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + rng.uniform(-1, 1, len(t)) * 0.15
    return s * (t / d) ** 2


def impact():
    t = t_arr(1.2)
    f = 45 + 60 * np.exp(-t * 8)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3)
    n = rng.uniform(-1, 1, len(t)) * np.exp(-t * 12) * 0.4
    return (s + n) * 0.9


# ---------------- müzik ----------------
music = np.zeros((N, 2))
# Akorlar (2 sn = 1 ölçü): C - G - Am - F
prog = [
    (48, [60, 64, 67]),
    (43, [59, 62, 67]),
    (45, [60, 64, 69]),
    (41, [60, 65, 69]),
]
arp_pat = [0, 1, 2, 1, 2, 1, 0, 2]  # sekizlik arpej

bar = 0
t0 = LOGO - 8.0  # ölçüler logo vuruşuna hizalı (2 sn'lik ölçüler)
while t0 < DUR - 0.01:
    root, chord = prog[bar % 4]
    full = LOGO - 0.1 <= t0 < CTA - 0.2
    cta = t0 >= CTA - 0.2
    intro = t0 < S2

    # pad: her zaman
    add(music, pad(chord, 2.0), t0, 0.7 if intro else 0.28)

    # arpej
    for k in range(8):
        at = t0 + k * BEAT / 2
        if at >= DUR:
            break
        n = chord[arp_pat[k]] + 12
        g = 0.45 if intro else 0.26
        add(music, pluck(n), at, g, pan=-0.3 if k % 2 else 0.3)

    if not intro:
        # bas: sekizlik, kök nota
        for k in range(8):
            at = t0 + k * BEAT / 2
            if at < DUR:
                add(music, bass(root if k % 4 != 3 else root + 7, BEAT / 2 * 0.95), at, 0.45 if (full or cta) else 0.3)
        # davul
        for k in range(4):
            at = t0 + k * BEAT
            if at < DUR:
                add(music, kick(), at, 0.9)
                if (full or cta) and k in (1, 3):
                    add(music, snare_clap(), at, 0.45)
        if full or cta:
            for k in range(8):
                at = t0 + k * BEAT / 2
                if at < DUR:
                    add(music, hat(open_=(k % 2 == 1)), at, 0.25 if k % 2 else 0.18, pan=0.4)
    bar += 1
    t0 += 4 * BEAT

# girişte yükselen ses, logoda vuruş, son akorda tını
add(music, riser(2.2), S2 - 2.2, 0.5)  # girişte yükselen ses
add(music, impact(), LOGO, 0.9)
add(music, impact(), CTA, 0.7)
add(music, pad([60, 64, 67, 72], 1.5), CTA + 2.3, 0.4)

# bitişte yumuşak sönüm
fade = np.ones(N)
fade[int((DUR - 1.0) * SR) :] = np.linspace(1, 0, N - int((DUR - 1.0) * SR))
music *= fade[:, None]

# ---------------- efektler ----------------
sfx = np.zeros((N, 2))
for at in (S2 - 0.1, CAP1 - 0.1, CAP2 - 0.1, CAP3 - 0.1, CAP4 - 0.1, CTA - 0.1):
    add(sfx, whoosh(0.45), at - 0.1, 0.55)
add(sfx, whoosh(0.3, up=False), 4.48, 0.45)  # "sende" üstü çizilirken
add(sfx, chime([523.25, 659.25, 783.99, 1046.5]), LOGO + 0.2, 0.8)  # logo
add(sfx, pop(700), CAP1 + 0.85, 0.8)  # sayaç rozeti
for i in range(16):  # sayaç tıkları
    add(sfx, tick(), CAP1 + 0.95 + i * 0.1 * (1 + i * 0.04), 0.7)
for at, f in ((CAP2 + 0.4, 800), (CAP2 + 0.65, 950), (CAP2 + 0.9, 1100)):
    add(sfx, pop(f), at, 0.75)
for at, f in ((CAP3 + 0.5, 850), (CAP3 + 0.9, 1000)):
    add(sfx, pop(f), at, 0.7)
for at, f in ((CAP4 + 0.34, 700), (CAP4 + 0.54, 850), (CAP4 + 0.74, 1000), (CAP4 + 0.94, 1200)):
    add(sfx, pop(f), at, 0.7)
add(sfx, chime([587.33, 783.99, 987.77, 1174.66], step=0.09, last=0.45), CTA + 2.96, 0.8)  # buton


def write(path, x, peak_db=-1.0):
    x = np.tanh(x * 1.2)
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    pcm = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


write(os.path.join(OUT, "music.wav"), music, -3.0)
write(os.path.join(OUT, "sfx.wav"), sfx, -3.0)
print("ok")
