"""Anlatim + kisik muzik (ducking), iki gecisli loudnorm, video ile birlestirme."""
import json, re, shutil, subprocess
from textlib import EP, ROOT, TAG

A = json.loads((ROOT / "config/brand_style.json").read_text(encoding="utf-8"))["audio"]
ffmpeg = shutil.which("ffmpeg")
run = lambda *a: subprocess.run([ffmpeg, "-hide_banner", "-y", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stderr
ren = EP / "renders"
narr = EP / f"audio/{TAG}/narration.wav"
dur = json.loads((EP / f"audio/{TAG}/alignment.json").read_text(encoding="utf-8"))["duration"]
src = json.loads((EP / "02_sources.json").read_text(encoding="utf-8"))
music = next((EP / a["file"] for a in src["assets"] if a["id"] == "music"), None)
name = "ep001_final" if TAG == "full" else "mini_pilot"
mix = ren / "mix.wav"
if music:
    run("-i", narr, "-stream_loop", "-1", "-i", music, "-filter_complex",
        f"[0:a]aresample=48000,asplit[v][sc];[1:a]aresample=48000,loudnorm=I=-30:TP=-6,afade=t=in:d=2,afade=t=out:st={dur-3}:d=3[m];"
        "[m][sc]sidechaincompress=threshold=0.04:ratio=5:release=400[md];[v][md]amix=inputs=2:duration=first:normalize=0",
        "-ac", "2", "-ar", "48000", "-t", dur, mix)
else:
    run("-i", narr, "-ac", "2", "-ar", "48000", mix)
target = f"I={A['lufs']}:TP={A['true_peak_db'] - 0.6}:LRA=11"
m = json.loads(re.findall(r"\{[^{}]+\}", run("-i", mix, "-af", f"loudnorm={target}:print_format=json", "-f", "null", "-"))[-1])
norm = (f"loudnorm={target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
run("-i", ren / "mini_video.mp4", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", norm, "-c:a", "aac", "-b:a", "192k",
    "-ar", "48000", "-movflags", "+faststart", "-shortest", ren / f"{name}.mp4")
shutil.copy(EP / f"audio/{TAG}/narration.srt", ren / f"{name}.srt")
print("tamam", ren / f"{name}.mp4")
