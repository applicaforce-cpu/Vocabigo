"""Automatic quality-control report for a finished video."""
import json, re, subprocess
from pathlib import Path


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def report(video, cfg):
    video = Path(video)
    info = json.loads(run("ffprobe", "-v", "error", "-of", "json", "-show_streams", "-show_format", str(video)).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    log = run("ffmpeg", "-nostats", "-i", str(video), "-vf", "freezedetect=n=0.001:d=0.5,blackdetect=d=0.5",
              "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    freezes = re.findall(r"freeze_start: ([\d.]+)", log)
    blacks = re.findall(r"black_start:([\d.]+)", log)
    dur = float(info["format"]["duration"])
    checks = [
        ("Çözünürlük", f"{v['width']}x{v['height']}", (v["width"], v["height"]) == (cfg["width"], cfg["height"])),
        ("Süre", f"{dur:.2f} sn", abs(dur - cfg["duration"]) < 0.2),
        ("Ses seviyesi", f"{lufs} LUFS", abs(lufs + 14) <= 1.2),
        ("Donuk görüntü", ", ".join(freezes) or "yok", not freezes),
        ("Uzun siyah kare", ", ".join(blacks) or "yok", not blacks),
    ]
    md = f"# Kalite raporu: {video.name}\n\n| Kontrol | Sonuç | Durum |\n|---|---|---|\n" + "".join(
        f"| {n} | {val} | {'geçti' if ok else 'İNCELE'} |\n" for n, val, ok in checks)
    video.with_suffix(".qc.md").write_text(md)
    print(md)
