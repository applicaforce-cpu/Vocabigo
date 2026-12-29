"""Original, fully synthesised sound design + offline narration (Kokoro-82M, Apache-2.0).

  python -m engine.audio projects/<slug>/poc.json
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


def load_voice():
    from kokoro_onnx import Kokoro
    MODELS.mkdir(exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (MODELS / f).exists():
            urllib.request.urlretrieve(URL + f, MODELS / f)
    return Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))


def narration(cfg, total):
    k = load_voice()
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
    hushes = []
    air = filt(rng.standard_normal((N, 2)), [120, 700], "bandpass")
    place(bed, air * env(N, 2, 2)[:, None], 0.0, 0.025)
    for c in cfg["audio"]:                        # every cue comes from the project file
        kind, at, gain = c["fx"], c["at"], c.get("gain", 0.3)
        d = c.get("dur", 2.0)
        if kind == "pad":
            place(bed, pad(c["freqs"], min(d, total - at), rng, c.get("attack", 2.0), c.get("release", 2.0),
                           c.get("bright", 900)), at, gain)
        elif kind == "melody":                     # sparse soft piano-like notes
            r2 = np.random.default_rng(c.get("seed", 0) + 20)
            x = at
            while x < at + d - 4:
                f = r2.choice(c["freqs"]) * (2 if r2.random() < 0.2 else 1)
                tn = tl(4.0)
                note = sum(np.sin(2 * np.pi * f * k * tn) * np.exp(-tn * (1.1 + k * 0.8)) / k ** 1.6 for k in (1, 2, 3))
                place(fx, note * env(len(tn), 0.012, 0.8), x, gain, r2.uniform(-0.4, 0.4))
                x += r2.choice([1.6, 2.4, 3.2, 4.8])
        elif kind == "boom":
            place(fx, boom(rng), at, gain)
        elif kind == "riser":
            place(fx, riser(rng, d, c.get("lo", 200), c.get("hi", 6000)), at, gain)
        elif kind == "shimmer":
            place(fx, shimmer(rng), at, gain)
        elif kind == "pings":
            for i in range(c.get("count", 10)):
                t = tl(0.18)
                place(fx, np.sin(2 * np.pi * (660 + 55 * i) * t) * np.exp(-t * 30), at + i * 0.21, gain, (-1) ** i * 0.6)
        elif kind == "ambience":
            x = filt(rng.standard_normal((int(min(d, total - at) * SR), 2)), [180, 1400], "bandpass")
            place(bed, x * env(len(x), 0.5, 1.0)[:, None], at, gain)
        elif kind == "wind":                       # slow gusts, wide
            n = int(min(d, total - at) * SR)
            g = np.interp(np.arange(n) / SR, np.arange(0, d + 3, 1.7), rng.uniform(0.35, 1.0, len(np.arange(0, d + 3, 1.7))))
            low = filt(rng.standard_normal((n, 2)), [90, 420], "bandpass") + 0.35 * filt(rng.standard_normal((n, 2)), [500, 1100], "bandpass") * g[:, None]
            place(bed, low * (g * env(n, c.get("attack", 1.5), c.get("release", 1.5)))[:, None], at, gain)
        elif kind == "hum":                        # mains / generator
            t = tl(min(d, total - at))
            x = sum(np.sin(2 * np.pi * 50 * k * t + k) / k ** 1.3 for k in (1, 2, 3, 4)) * (1 + 0.08 * np.sin(2 * np.pi * 6.3 * t))
            place(bed, x * env(len(t), 0.6, 0.8), at, gain)
        elif kind == "silence":                    # everything but the voice drops away, then breathes back
            hushes.append((at, d, c.get("fall", 0.12), c.get("rise", 3.0)))
        elif kind == "whoosh":
            t = tl(1.3)
            sw = filt(rng.standard_normal(len(t)), [300, 2200], "bandpass") * np.sin(np.pi * t / 1.3) ** 4
            place(fx, sw, at, gain, c.get("pan", 0.0))
        elif kind == "train":                      # soft rail rhythm
            t = tl(d)
            beat = (np.exp(-((t * 5.2) % 1.0) * 22) + 0.7 * np.exp(-((t * 5.2 + 0.72) % 1.0) * 22))
            x = filt(rng.standard_normal(len(t)), [90, 900], "bandpass") * beat * np.sin(np.pi * t / d) ** 2
            place(fx, x, at, gain, c.get("pan", 0.0))
        else:
            sys.exit(f"unknown audio cue '{kind}'")
    music = reverb(bed + fx, rng)
    for a, d, fall, rise in hushes:
        x = np.arange(N) / SR
        music *= np.interp(x, [a - fall, a, a + d, a + d + rise], [1, 0.04, 0.04, 1])[:, None]
    if "narration_wav" in cfg:
        v = sf.read(Path(path).resolve().parent / cfg["narration_wav"])[0]
        voice = np.zeros((N, 2))
        place(voice, v, 0.0, 0.75)
        spans = cfg["spans"]
    else:
        voice, spans = narration(cfg, total)
    duck = np.ones(N)
    for a, b in spans:
        duck[int(max(a - 0.15, 0) * SR):int(min(b + 0.25, total) * SR)] = 0.5
    k = int(0.25 * SR)
    duck = fftconvolve(duck, np.ones(k) / k, "same")
    mix = music * duck[:, None] * cfg.get("music_gain", 0.75) + reverb(voice, rng, 1.4, 0.10)
    mix *= env(N, 0.3, 0.9)[:, None]
    mix = np.tanh(mix / max(np.abs(mix).max(), 1e-9) * 1.3) * 0.85
    cache = Path(path).resolve().parent / "cache"
    cache.mkdir(exist_ok=True)
    sf.write(cache / f"{Path(path).stem}-audio.wav", mix.astype("f4"), SR, subtype="PCM_24")
    print("audio written")


if __name__ == "__main__":
    main(sys.argv[1])
