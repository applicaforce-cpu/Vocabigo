"""Original, fully synthesised sound design + offline narration (Kokoro-82M, Apache-2.0).

  python -m engine.audio config/poc.json
"""
import json, sys, urllib.request
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from engine.core import ROOT

SR = 48000
MODELS = ROOT / "models"
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


def tl(d):
    return np.arange(int(d * SR)) / SR


def filt(x, f, kind="low", order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def place(mix, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if sig.ndim == 1:
        sig = np.stack([sig * np.sqrt((1 - pan) / 2), sig * np.sqrt((1 + pan) / 2)], 1)
    n = min(len(sig), len(mix) - i)
    if n > 0:
        mix[i:i + n] += sig[:n] * gain


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    e[:a] = np.linspace(0, 1, a) ** 2
    e[-r:] *= np.linspace(1, 0, r) ** 1.5
    return e


def pad(freqs, d, rng, attack=3.0, release=2.0, bright=900):
    t = tl(d)
    out = np.zeros((len(t), 2))
    for f in freqs:
        for ch in (0, 1):
            for det in (-0.35, 0.0, 0.41):
                ph = rng.random() * 6.28
                wob = 1 + 0.25 * np.sin(2 * np.pi * (0.07 + rng.random() * 0.1) * t + ph)
                saw = sum(np.sin(2 * np.pi * (f + det * (ch * 2 - 1)) * k * t + ph * k) / k for k in range(1, 9))
                out[:, ch] += saw * wob
    out = filt(out, bright)
    out /= np.abs(out).max()
    return out * env(len(t), attack, release)[:, None]


def boom(rng, d=3.5, f0=82):
    t = tl(d)
    f = f0 * np.exp(-t * 2.4) + 30
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5)
    click = filt(rng.standard_normal(len(t)), 1800) * np.exp(-t * 18) * 0.5
    return np.tanh((body + click) * 1.6) * env(len(t), 0.004, 0.5)


def riser(rng, d, lo=200, hi=6000):
    t = tl(d)
    n = rng.standard_normal((len(t), 2))
    out = np.zeros_like(n)
    step = SR // 20
    for i in range(0, len(t), step):              # sweeping band-pass
        fc = lo * (hi / lo) ** (i / len(t))
        out[i:i + step] = filt(n[max(0, i - step):i + step], [fc * 0.7, fc * 1.3], "bandpass")[-len(out[i:i + step]):]
    return out * ((t / d) ** 2.6)[:, None] * env(len(t), 0.01, 0.04)[:, None]


def shimmer(rng, d=3.0, count=260):
    out = np.zeros((int(d * SR), 2))
    for _ in range(count):
        at = rng.random() ** 1.4 * (d - 0.5)
        f = rng.choice([1174.7, 1568, 1760, 2349.3, 2637, 3136, 3520]) * rng.uniform(0.997, 1.003)
        t = tl(0.4)
        place(out, np.sin(2 * np.pi * f * t) * np.exp(-t * 14) * env(len(t), 0.004, 0.05), at,
              rng.uniform(0.02, 0.09) * (1 - at / d), rng.uniform(-0.9, 0.9))
    return out


def reverb(x, rng, secs=2.4, wet=0.25):
    t = tl(secs)
    ir = filt(rng.standard_normal((len(t), 2)), 5000) * np.exp(-t * 2.8)[:, None]
    ir /= np.sqrt((ir ** 2).sum(0))
    w = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
    return x + w * wet


def narration(cfg, total):
    from kokoro_onnx import Kokoro
    MODELS.mkdir(exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (MODELS / f).exists():
            urllib.request.urlretrieve(URL + f, MODELS / f)
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    nar = cfg["narration"]
    track = np.zeros((int(total * SR), 2))
    spans = []
    for line in nar["lines"]:
        a, sr = k.create(line["text"], voice=nar["voice"], speed=nar["speed"], lang="en-gb")
        a = resample_poly(a.astype(float), SR, sr)
        a = filt(a, 70, "high")
        a /= np.abs(a).max()
        place(track, a, line["at"], 0.75)
        spans.append((line["at"], line["at"] + len(a) / SR))
        print(f"  voice {line['at']:5.2f} -> {spans[-1][1]:5.2f}  {line['text']}")
    for (_, end), (start, _) in zip(spans, spans[1:]):
        if end > start:
            sys.exit(f"narration lines overlap at {start}s: move the cue in the config")
    return track, spans


def main(path):
    cfg = json.loads(Path(path).read_text())
    total = cfg["duration"]
    rng = np.random.default_rng(3)
    N = int(total * SR)
    bed = np.zeros((N, 2))
    fx = np.zeros((N, 2))
    place(bed, pad([36.7, 73.4, 110, 146.8], 10.5, rng, 2.5, 2.0, 520), 0.0, 0.34)   # D drone: space
    place(bed, pad([58.3, 116.5, 146.8, 174.6, 220], 6.0, rng, 1.5, 1.5, 1100), 8.8, 0.34)
    place(bed, pad([43.65, 87.3, 174.6, 220, 261.6, 349.2], total - 13.3, rng, 0.6, 2.2, 1900), 13.3, 0.42)
    air = filt(rng.standard_normal((N, 2)), [120, 700], "bandpass")
    place(bed, air * env(N, 2, 2)[:, None], 0.0, 0.025)
    for at, g in ((1.0, 0.45), (6.2, 0.30), (8.65, 0.75), (10.4, 0.55), (13.45, 0.9)):
        place(fx, boom(rng), at, g)
    place(fx, riser(rng, 2.2, 150, 3000), 6.45, 0.16)
    place(fx, shimmer(rng), 8.8, 0.9)                                                 # borders breaking
    place(fx, riser(rng, 2.0, 200, 7000), 11.45, 0.42)                                # dive
    for i, at in enumerate(np.arange(10.25, 12.4, 0.21)):                             # routes firing
        t = tl(0.18)
        place(fx, np.sin(2 * np.pi * (660 + 55 * i) * t) * np.exp(-t * 30), at, 0.07, (-1) ** i * 0.6)
    city = filt(rng.standard_normal((int((total - 13.4) * SR), 2)), [180, 1400], "bandpass")
    place(bed, city * env(len(city), 0.5, 1.0)[:, None], 13.4, 0.06)
    for at, pan in ((14.6, -0.8), (16.4, 0.8), (17.8, -0.5)):                          # fly-bys
        t = tl(1.3)
        sw = filt(rng.standard_normal(len(t)), [300, 2200], "bandpass") * np.sin(np.pi * t / 1.3) ** 4
        place(fx, sw, at, 0.22, pan)
    music = reverb(bed + fx, rng)
    voice, spans = narration(cfg, total)
    duck = np.ones(N)
    for a, b in spans:
        duck[int(max(a - 0.15, 0) * SR):int(min(b + 0.25, total) * SR)] = 0.5
    k = int(0.25 * SR)
    duck = np.convolve(duck, np.ones(k) / k, "same")
    mix = music * duck[:, None] * 0.75 + reverb(voice, rng, 1.4, 0.10)
    mix *= env(N, 0.3, 0.9)[:, None]
    mix = np.tanh(mix / max(np.abs(mix).max(), 1e-9) * 1.3) * 0.85
    (ROOT / "output").mkdir(exist_ok=True)
    sf.write(ROOT / "output" / "poc_audio.wav", mix, SR, subtype="PCM_24")
    print("audio written")


if __name__ == "__main__":
    main(sys.argv[1])
