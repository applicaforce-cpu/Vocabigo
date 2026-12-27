"""Original, fully synthesised sound design mixed with the narration. No third-party audio is used.

  python -m sound.soundtrack
"""
import json
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from engine.audio import SR, tl, filt, place, env, pad, boom, riser, reverb
from engine.core import ROOT

film = json.loads((ROOT / "film.json").read_text())
timing = json.loads((ROOT / "timing.json").read_text())
T = [s["start"] for s in timing["sentences"]]
total = film["duration"]
rng = np.random.default_rng(3)
N = int(total * SR)
music, amb = np.zeros((N, 2)), np.zeros((N, 2))


def noise(d):
    return rng.standard_normal((int(d * SR), 2))


def slow(d, rate, depth):
    """Smooth random amplitude movement for wind and surf."""
    k = max(int(d * rate) + 3, 4)
    x = np.interp(np.linspace(0, k - 1, int(d * SR)), np.arange(k), rng.random(k))
    return (1 - depth + depth * x)[:, None]


def wind(a, b, gain, hi=900):
    d = b - a
    x = filt(noise(d), [90, hi], "bandpass") * slow(d, 1.3, 0.8) + filt(noise(d), [350, 700], "bandpass") * slow(d, 0.7, 1.0) ** 3 * 1.4
    place(amb, x * env(len(x), 1.2, 1.2)[:, None], a, gain)


def surf(a, b, gain):
    d = b - a
    x = filt(noise(d), [60, 1800], "bandpass") * slow(d, 0.45, 0.9) ** 2 + filt(noise(d), 140) * 2.0
    place(amb, x * env(len(x), 0.8, 1.0)[:, None], a, gain)


def city(a, b, gain):
    d = b - a
    x = filt(noise(d), [80, 420], "bandpass") * slow(d, 0.5, 0.4)          # traffic
    place(amb, x * env(len(x), 0.6, 0.8)[:, None], a, gain)
    at = a + 0.6
    while at < b - 1:                                                      # birds
        f0 = rng.uniform(2600, 4200)
        pan = rng.uniform(-0.8, 0.8)
        for k in range(rng.integers(2, 6)):
            t = tl(0.09)
            chirp = np.sin(2 * np.pi * (f0 * t + rng.uniform(4000, 12000) * t * t)) * np.sin(np.pi * t / 0.09) ** 2
            place(amb, chirp, at + k * 0.13, gain * rng.uniform(0.15, 0.4), pan)
        at += rng.uniform(0.7, 2.4)
    for k in range(int(d / 0.55)):                                         # footsteps
        t = tl(0.06)
        place(amb, filt(rng.standard_normal(len(t)), [200, 1400], "bandpass") * np.exp(-t * 70), a + k * 0.55 + rng.random() * .03, gain * 0.7, -0.4)


def chord(a, b, freqs, gain, bright=700):
    d = min(b, total) - a
    place(music, pad(freqs, d, rng, min(3.0, d / 3), min(3.0, d / 3), bright), a, gain)


def hit(at, gain, f0=82):
    place(music, boom(rng, 4.0, f0), at, gain)


def note(at, f, gain, pan=0.0, decay=1.0):
    t = tl(4.5)
    x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * (0.8 + k * 0.7)) / k ** 1.7 for k in (1, 2, 3))
    place(music, x * env(len(t), 0.012, 0.8), at, gain, pan)


def melody(a, b, freqs, gain, gap=(2.4, 3.2, 4.8), seed=2):
    r = np.random.default_rng(seed)
    x = a
    while x < b - 3:
        note(x, r.choice(freqs), gain, r.uniform(-0.4, 0.4))
        x += r.choice(gap)


D2, A2, F2, C3, G2, E3, D3, F3, A3 = 73.4, 110.0, 87.3, 130.8, 98.0, 164.8, 146.8, 174.6, 220.0
# cold open: life, then the air goes out of the room
city(0, T[6] + 0.1, 0.055)
chord(2.0, T[6], [D3, A3, 293.7], 0.10, 1200)
melody(1.5, T[5] - 1, [587.3, 440, 659.3, 698.5], 0.07, (1.6, 2.4), 1)
place(music, riser(rng, 4.5, 60, 2600), T[6] - 4.5, 0.10)
hit(T[6] + 0.05, 0.85, 110)                          # "Stops."  then true silence
wind(T[7] - 0.2, T[12] - 2, 0.05)
chord(T[7], T[12], [D2, A2], 0.20, 420)
hit(T[9] - 0.1, 0.35)
place(music, riser(rng, 3.0, 100, 4000), T[12] - 5.4, 0.12)
hit(T[12] - 2.4, 0.75)                               # title
chord(T[12] - 2.4, T[16], [D2, A2, D3, F3], 0.20)
chord(T[16] - 1, T[19], [A2, E3], 0.13, 500)
hit(T[19], 0.55, 70)
wind(T[19], T[30], 0.040)
chord(T[20], T[30], [F2, C3, A3], 0.14)
melody(T[21], T[27], [349.2, 440, 523.3], 0.06)
wind(T[30] - 0.5, T[34], 0.08, 1400)
wind(T[34], T[42], 0.20, 2600)
chord(T[30], T[44], [D2, G2 * 1.06, A2], 0.22, 520)
for i in (31, 34, 35, 36):
    hit(T[i], 0.30, 65)
wind(T[42], T[45], 0.06)
surf(T[44], T[48], 0.14)
hit(T[45] - 0.3, 0.55, 60)
wind(T[48], T[53], 0.035)
chord(T[48] - 1, T[55] - 1.2, [D3, A3], 0.10, 800)
chord(T[55], T[68], [F2, C3, F3, A3], 0.17, 800)
melody(T[55], T[73], [523.3, 440, 349.2, 392, 587.3], 0.07)
surf(T[61] - 0.5, T[68], 0.05)
hit(T[64], 0.35, 60)
chord(T[68] - 1, T[73] - 0.5, [G2, D3, 246.9], 0.15, 900)
hit(T[74] + 0.1, 0.30, 55)
chord(T[75], T[85], [D2, A2, E3], 0.17, 600)
note(T[80], 293.7, 0.12)
note(T[82], 440, 0.14)
chord(T[85] - 1, T[101], [A2, E3, C3 * 2], 0.15, 800)
melody(T[85], T[100], [440, 523.3, 659.3, 493.9], 0.06, seed=5)
wind(T[90], T[96], 0.06)
hit(T[96], 0.22)
chord(T[101] - 1, T[113], [D2, F2, A2, E3], 0.16, 650)
melody(T[102], T[112], [293.7, 349.2, 440], 0.07, seed=6)
wind(T[107], T[117], 0.035, 600)
for k in range(int((T[117] - T[111]) / 0.9)):        # walking pulse
    note(T[111] + k * 0.9, D3 if k % 4 else A3, 0.05, (-1) ** k * 0.3, 4.0)
chord(T[113] - 0.5, T[125], [F2, C3, A3, 329.6], 0.17, 900)
melody(T[117], T[133], [698.5, 587.3, 523.3, 440], 0.07, seed=8)
chord(T[125] - 1, T[133], [D2, A2, F3], 0.17, 650)
surf(T[132] - 0.5, T[133] - 0.3, 0.07)
city(T[133] - 0.8, T[139] - 0.2, 0.045)
chord(T[139] - 1, total, [D3, F3 * 1.06, A3, 293.7], 0.13, 1100)
for at, f in ((T[138], 440), (T[140], 370), (T[142], 440), (T[142] + 3.4, 587.3), (T[143], 554.4), (T[146], 440), (T[146] + 2.4, 370), (T[146] + 4.8, 293.7)):
    note(at, f, 0.13, 0.0, 0.7)

# silences before the revelations
for a, b in ((T[6] + 1.4, T[7] - 0.3), (T[54] - 0.9, T[54]), (T[74] - 0.6, T[74])):
    i, j = int(a * SR), int(b * SR)
    ramp = np.ones(N)
    ramp[i:j] = 0.04
    k = int(0.12 * SR)
    seg = slice(i - k, j + k)
    ramp[seg] = np.convolve(ramp[seg], np.ones(k) / k, "same")
    ramp[i - k:i - k // 2], ramp[j + k // 2:j + k] = 1, 1
    music *= ramp[:, None]
    amb *= ramp[:, None]

voice = np.zeros((N, 2))
place(voice, sf.read(ROOT / "cache" / "narration.wav")[0], 0.0, 0.75)
duck = np.ones(N)
for s in timing["sentences"]:
    duck[int(max(s["start"] - 0.15, 0) * SR):int(min(s["end"] + 0.25, total) * SR)] = 0.55
k = int(0.25 * SR)
duck = uniform_filter1d(duck, k)
mix = (reverb(music, rng) + amb) * duck[:, None] * 0.75 + reverb(voice, rng, 1.2, 0.07)
mix *= env(N, 0.3, 2.0)[:, None]
mix = np.tanh(mix / max(np.abs(mix).max(), 1e-9) * 1.4) * 0.85
sf.write(ROOT / "cache" / "film-audio.wav", mix.astype("f4"), SR, subtype="PCM_24")
print("audio written", round(len(mix) / SR, 1), "s")
