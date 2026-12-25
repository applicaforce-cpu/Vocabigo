# Kapanış kartına kapanış cümlesi: seslendirme (final/tail/tail.wav) + yazı (final/tail/tail.png). Süre uzamaz.
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGBA", (1080, 140), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
font = ImageFont.truetype("19-drill-01/assets/fonts/pjs-latin.woff2", 46)
try: font.set_variation_by_name("Bold")
except Exception: pass
for y, line, color in ((35, "Practice again and again.", "#ffffff"), (100, "You will surprise yourself!", "#fb9d1a")):
    d.text((540, y), line, font=font, fill=color, anchor="mm")
img.save("final/tail/tail.png")
for folder in json.load(open("final/videos.json")):
    name = folder.rsplit("-v", 1)[0] if folder.rsplit("-v", 1)[-1].isdigit() else folder
    out = f"final/shadowly-final-{name}.mp4"
    at = json.load(open(f"{folder}/data/timing.json"))["cta"]
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", "final/tail/tail.png", "-i", "final/tail/tail.wav", "-filter_complex",
        f"[0:v][1:v]overlay=0:1480:enable='gte(t,{at + 0.3})'[v];"
        f"[2:a]loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,adelay={int((at + 0.3) * 1000)}:all=1[s];"
        "[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
