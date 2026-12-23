"""Kontrol döngüsü: bitmiş videonun sesini whisper ile yazıya döker, senaryo sözcükleriyle karşılaştırır;
süre, çözünürlük ve ses seviyesini denetler.  Kullanım: python3 engine/verify.py <video.mp4> ..."""
import glob, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda s: re.findall(r"[a-z]+", s.lower().replace("'", "").replace("’", ""))
for mp4 in sys.argv[1:]:
    d = os.path.dirname(os.path.abspath(mp4))
    exp = []
    for f in glob.glob(f"{d}/assets/vo/*.align.json"):
        if os.path.basename(f).split(".")[0] not in ("echo", "ea", "eb"):
            exp += norm(" ".join(w["text"] for w in json.load(open(f))["words"]))
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    heard = set(norm(" ".join(s.text for s in model.transcribe(a, language="en", condition_on_previous_text=False)[0])))
    miss = sorted(set(exp) - heard)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", mp4], capture_output=True, text=True).stdout)
    lufs = re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg", "-i", mp4, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]
    w = info["streams"][0]
    print(f"{os.path.basename(mp4)}: {float(info['format']['duration']):.1f}s {w['width']}x{w['height']} {lufs} LUFS, sözcük eşleşmesi %{100 * (1 - len(miss) / len(set(exp))):.0f}, duyulmayan: {miss}")
