# Kapanış kartına kapanış cümlesi: seslendirme (final/tail/tail.wav) + yazı (final/tail/tail.png). Süre uzamaz.
import json, os, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGBA", (1080, 140), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
font = ImageFont.truetype("19-drill-01/assets/fonts/pjs-latin.woff2", 46)
try: font.set_variation_by_name("Bold")
except Exception: pass
d.text((540, 35), "Practice again and again.", font=font, fill="#ffffff", anchor="mm")
img.save("final/tail/tail.png")
for folder in json.load(open("final/videos.json")):
    name = folder.rsplit("-v", 1)[0] if folder.rsplit("-v", 1)[-1].isdigit() else folder
    out = f"final/shadowly-final-{name}.mp4"
    at = json.load(open(f"{folder}/data/timing.json"))["cta"]
    with wave.open(f"{folder}/assets/vo/cta.wav") as w: slogan = w.getnframes() / w.getframerate()
    start = at + 0.15 + slogan + 0.05   # kartın slogan sesi bittikten sonra
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
    cut, length = "atrim=end=1.56,atempo=0.9", 1.74   # tail.wav'ın ilk cümlesi: "Practice again and again."
    end = min(35.0, max(dur, start + length + 0.15))
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", "final/tail/tail.png", "-i", "final/tail/tail.wav", "-filter_complex",
        f"[0:v]tpad=stop_mode=clone:stop_duration={max(0, end - dur):.3f}[x];[x][1:v]overlay=0:1480:enable='gte(t,{at + 0.3})'[v];"
        f"[2:a]{cut},loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,adelay={int(start * 1000)}:all=1[s];"
        f"[0:a]apad=whole_dur={end:.3f}[m];[m][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]",
        "-map", "[v]", "-map", "[a]", "-t", f"{end:.3f}", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
