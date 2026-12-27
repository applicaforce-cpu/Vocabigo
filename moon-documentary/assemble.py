"""Sahne videolari + seslendirme + kodla uretilen ortam sesi -> out/film_v1.mp4 ve altyazilar."""
import json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
from script import SCENES

R = Path(__file__).parent
O = R / "out"
T = json.loads((O / "timing.json").read_text())
X, SR = 0.8, 48000                                    # gecis suresi

names = [s[0] for s in SCENES]
durs = [int(T[n]["dur"] * 30) / 30 for n in names]
starts = [sum(durs[:i]) - i * X for i in range(len(names))]
total = starts[-1] + durs[-1]
N = int(total * SR)
rng = np.random.default_rng(5)
t = np.arange(N) / SR


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def window(a, b, fade=1.0):
    return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)


voice = np.zeros(N)
for n, s0 in zip(names, starts):
    for l in T[n]["lines"]:
        a, sr = sf.read(O / "vo" / l["file"])
        a = resample_poly(a, SR, sr)
        i = int((s0 + l["start"]) * SR)
        voice[i:i + len(a)] += a[:N - i]

# ortam: alcak akor + dalga sesi (yalnizca deniz sahnelerinde)
pad = sum(np.sin(2 * np.pi * f * t + p) * (0.7 + 0.3 * np.sin(2 * np.pi * r * t + p))
          for f, p, r in ((55, 0, .07), (82.4, 1, .05), (110.3, 2, .09), (164.6, 3, .04))) * 0.016
gone = starts[names.index("space")] + 2.0             # Ay yok olurken kisa sessizlik
pad *= window(0, total, 2.5) * (1 - np.clip((t - gone) * 12, 0, 1) * np.clip((gone + 2.2 - t) / 1.4, 0, 1))
noise = band(rng.standard_normal(N), 120, 1400)
sea = np.zeros(N)
for n, level in (("moon_ocean", 0.07), ("coast", 0.05), ("storm", 0.10), ("turtles", 0.045)):
    i = names.index(n)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / 4.3 + i) ** 3
    sea += noise * swell * level * window(starts[i], starts[i] + durs[i])
bed = pad + sea
env = np.convolve(np.abs(voice), np.ones(SR // 5) / (SR // 5), "same")
# referanstaki hafif oda yankisi (1,4 sn, %10)
ti = np.arange(int(1.4 * SR)) / SR
ir = sosfilt(butter(2, 5000, "low", fs=SR, output="sos"), rng.standard_normal(len(ti))) * np.exp(-ti * 2.8)
wet = fftconvolve(voice, ir / np.sqrt((ir ** 2).sum()))[:N]
mix = (voice + wet * 0.10) * 0.82 + bed * (1 - 0.45 * np.clip(env * 20, 0, 1))
sf.write(O / "mix.wav", np.clip(mix, -1, 1), SR)


def stamp(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


for lang in ("en", "tr"):
    cues = [(s0 + l["start"], s0 + l["end"], l[lang]) for n, s0 in zip(names, starts) for l in T[n]["lines"]]
    (O / f"film_v1.{lang}.srt").write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n" for i, (a, b, s) in enumerate(cues, 1)))

cmd = ["ffmpeg", "-v", "error", "-y"]
for n in names:
    cmd += ["-i", str(O / f"{n}.mp4")]
cmd += ["-i", str(O / "mix.wav")]
fc = [f"[{i}]settb=AVTB,fps=30[s{i}]" for i in range(len(names))]
last = "s0"
for i in range(1, len(names)):
    kind = "fade" if names[i] in ("moon_ocean", "milkyway") else "fadeblack"
    fc.append(f"[{last}][s{i}]xfade=transition={kind}:duration={X}:offset={starts[i]:.4f}[x{i}]")
    last = f"x{i}"
fc.append(f"[{last}]fade=t=in:d=0.6,fade=t=out:st={total - 1.2:.3f}:d=1.2[v]")
fc.append(f"[{len(names)}]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "21", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(O / "film_v1.mp4")]
subprocess.run(cmd, check=True)
print("film_v1.mp4", round(total, 1), "sn")
