"""Filme altyazi gomer. Kullanim: python subtitles.py [tr|en] -> out/film_v1_altyazili_<dil>.mp4"""
import json, re, subprocess, sys
from pathlib import Path
from script import SCENES

R = Path(__file__).parent
O = R / "out"
lang = sys.argv[1] if len(sys.argv) > 1 else "tr"
T = json.loads((O / "timing.json").read_text())

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,DejaVu Sans,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,360,360,72,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def sec(s):
    h, m, x = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def stamp(x):
    cs = int(round(x * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


texts = {l[lang]: name for name, v in T.items() for l in v["lines"]}
rows = []
for block in (O / f"film_v1.{lang}.srt").read_text().strip().split("\n\n"):
    _, times, text = block.split("\n", 2)
    a, b = (sec(x) for x in times.split(" --> "))
    ml = mr = mv = 0                                  # 0 = stil varsayilani
    if a < 6.0:                                       # acilis basligi ekrandayken yukari al
        mv = 200
    if texts[text] == "coast":                        # sag alttaki gelgit grafiginden kac
        ml, mr = 90, 830
    rows.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},D,,{ml},{mr},{mv},,{text}")
(O / f"film_v1.{lang}.ass").write_text(HEAD + "\n".join(rows) + "\n")
out = O / f"film_v1_altyazili_{lang}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(O / "film_v1.mp4"), "-vf", f"ass={O / f'film_v1.{lang}.ass'}",
                "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                "-movflags", "+faststart", str(out)], check=True)
print(out.name)
