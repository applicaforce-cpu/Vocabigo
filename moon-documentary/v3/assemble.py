"""3B filmin kurgusu: sahneleri birlestirir, sesi karistirir, altyaziyi gomer.
python v3/assemble.py  -> renders/v3/moon_3d.mp4 + moon_3d_subtitled_en.mp4 + .en/.tr.srt"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from script import SCENES

O, SR = R / "renders" / "v3", 48000
T = json.loads((R / "out/timing.json").read_text(encoding="utf-8"))
AL = json.loads((R / "out/alignment.json").read_text(encoding="utf-8"))
preview = False
names = [s[0] for s in SCENES]
tag = "moon_3d"
durs = [round(T[n]["dur"] * 30) / 30 for n in names]
starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
total = float(sum(durs))
N = int(total * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(5)


def at(scene, w):
    return starts[names.index(scene)] + next(x["s"] for x in AL[scene] if x["w"] == w)


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def window(a, b, fade=1.0):
    return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)


def place(mix, sig, when, gain):
    i = max(int(when * SR), 0)
    n = min(len(sig), len(mix) - i)
    if n > 0:
        mix[i:i + n] += sig[:n] * gain


voice = np.zeros(N)
for n, s0 in zip(names, starts):
    for l in T[n]["lines"]:
        a, _ = sf.read(R / "out/vo" / l["file"])
        place(voice, a, s0 + l["start"], 1.0)
ti = np.arange(int(1.4 * SR)) / SR                    # referanstaki hafif oda yankisi
ir = sosfilt(butter(2, 5000, "low", fs=SR, output="sos"), rng.standard_normal(len(ti))) * np.exp(-ti * 2.8)
from scipy.signal import fftconvolve
voice = voice + 0.08 * fftconvolve(voice, ir / np.sqrt((ir ** 2).sum()))[:N]

# ambiyans yatagi: koyu alcak akor + sahneye gore dalga / ruzgar
bed = sum(np.sin(2 * np.pi * f * t + p) * (0.7 + 0.3 * np.sin(2 * np.pi * r * t + p))
          for f, p, r in ((49, 0, .07), (73.4, 1, .05), (98, 2, .09), (146.8, 3, .04))) * 0.035 * window(0, total, 1.5)
white = rng.standard_normal(N)
waves, wind = band(white, 120, 1500), band(white, 250, 800)
for n, s0, d in zip(names, starts, durs):
    level = {"moon_ocean": 0.11, "coast": 0.09, "storm": 0.19, "turtles": 0.08}.get(n)
    if level:
        bed += waves * (0.45 + 0.55 * np.sin(2 * np.pi * t / 4.3 + s0) ** 4) * level * window(s0, s0 + d, 0.8)
    if n in ("milkyway", "aurora", "storm"):
        bed += wind * (0.6 + 0.4 * np.sin(2 * np.pi * t / 6.1)) * 0.06 * window(s0, s0 + d, 1.2)

sfx = np.zeros(N)
s_hook = starts[names.index("hook")]
place(bed, waves[:int(1.45 * SR)] * window(0, 1.45, 0.25)[:int(1.45 * SR)], s_hook, 0.10)
s_st, d_st = starts[names.index("storm")], durs[names.index("storm")]
bed += band(white, 1800, 7000) * 0.022 * window(s_st, s_st + d_st, 0.6)            # yagmur
for i, at_ in enumerate((2.35, next(x["s"] for x in AL["storm"] if x["w"] == "weakens") + 2.3)):
    tt = np.arange(int(2.6 * SR)) / SR
    roll = band(rng.standard_normal(len(tt)), 35, 220) * np.exp(-tt * 1.5) * np.clip(tt / 0.08, 0, 1) * (1 + 0.6 * np.sin(2 * np.pi * 3.1 * tt))
    place(sfx, roll / np.abs(roll).max(), s_st + at_ + 0.45, 0.16 if i else 0.2)
# Ay sonerken: cok kisik sub-bass dususu (once yatak susar)
drop_t = np.arange(int(2.0 * SR)) / SR
drop = np.sin(2 * np.pi * (30 * drop_t + 40 * (1 - np.exp(-drop_t * 2.2)) / 2.2)) * np.exp(-drop_t * 1.7) * np.clip(drop_t / .02, 0, 1)
hits = [0.75, at("space", "gone"), at("moon_ocean", "out")]
for h in hits:
    place(sfx, drop, h, 0.33)
    bed *= 1 - 0.8 * np.clip((t - h + 0.05) * 20, 0, 1) * np.clip((h + 1.8 - t) / 1.2, 0, 1)
# sahne kirilmalarinda zor duyulan doku gecisi
sw_t = np.arange(int(0.9 * SR)) / SR
swish = band(rng.standard_normal(len(sw_t)), 400, 2600) * np.sin(np.pi * sw_t / 0.9) ** 3
for b in list(starts[2:]) + [1.45]:
    place(sfx, swish, b - 0.45, 0.035)

sf.write(O / f"{tag}_voice.wav", voice, SR, subtype="FLOAT")
sf.write(O / f"{tag}_bed.wav", np.stack([bed, sfx], 1), SR, subtype="FLOAT")
graph = ("[0]highpass=f=75,acompressor=threshold=-18dB:ratio=2.2:attack=12:release=180:makeup=1.5,asplit[v][key];"
         "[1]pan=mono|c0=c0[bed0];[1]pan=mono|c0=c1[fx];"
         "[bed0][key]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=600[bed];"
         "[v][bed][fx]amix=inputs=3:normalize=0[m]")
base = ["ffmpeg", "-hide_banner", "-y", "-i", str(O / f"{tag}_voice.wav"), "-i", str(O / f"{tag}_bed.wav"), "-filter_complex"]
norm = "loudnorm=I=-14:TP=-1.3:LRA=11"
p = subprocess.run(base + [graph + f";[m]{norm}:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
m = json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])
norm += (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
         f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(base + [graph + f";[m]{norm},aresample=48000[o]", "-map", "[o]", str(O / f"{tag}_norm.wav")], check=True, capture_output=True)
# tepe siniri yuzunden -14'un altinda kalirsa: kalan farki yumusak sinirlayiciyla kapat
q = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(O / f"{tag}_norm.wav"), "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
gain = -14.0 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", q.stderr)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(O / f"{tag}_norm.wav"), "-af",
                f"volume={gain + 0.6:.2f}dB,aresample=192000,alimiter=limit=0.81:attack=5:release=60:level=false,aresample=48000",
                str(O / f"{tag}_mix.wav")], check=True)

lst = O / f"{tag}_list.txt"
lst.write_text("".join(f"file 'scenes/{n}.mp4'\n" for n in names), encoding="utf-8")
video = O / f"{tag}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(O / f"{tag}_mix.wav"),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(video)], check=True)


def stamp(x, ass=False):
    cs = int(round(x * 1000))
    h, m_, s, ms = cs // 3600000, cs // 60000 % 60, cs // 1000 % 60, cs % 1000
    return f"{h}:{m_:02}:{s:02}.{ms // 10:02}" if ass else f"{h:02}:{m_:02}:{s:02},{ms:03}"


cues = [(n, s0 + l["start"], s0 + l["end"], l) for n, s0 in zip(names, starts) for l in T[n]["lines"]]
for lang in ("en", "tr"):
    (O / f"{tag}.{lang}.srt").write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{l[lang]}\n" for i, (_, a, b, l) in enumerate(cues, 1)), encoding="utf-8")
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Inter SemiBold,46,&H00F2F4F6,&H00FFFFFF,&H60100C08,&HA0000000,0,0,0,0,100,100,0.4,0,1,1.6,1.6,2,340,340,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
rows = [f"Dialogue: 0,{stamp(a, True)},{stamp(b + 0.1, True)},D,,0,0,0,,{{\\fad(120,100)}}{l['en']}" for _, a, b, l in cues]
(O / f"{tag}.ass").write_text(head + "\n".join(rows) + "\n", encoding="utf-8")
out = O / f"{tag}_subtitled_en.mp4"
# goreli yollarla calistir: Windows'ta ass filtresi surucu harfindeki ':' ile bozulmasin
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video.name, "-vf", f"ass={tag}.ass:fontsdir=../../fonts", "-c:v", "libx264",
                "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out.name],
               cwd=O, check=True)
print(out.name, round(total, 1), "sn")
