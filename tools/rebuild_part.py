"""Bir oyun bölümünü (oyun-partN) yeni bir oynanış kaydından yeniden derler.

Adımlar: kayıt karelerini gameplay.mp4'e çevirir, olay/satır zamanlarını kopyalar,
kapanış kartı için bulanık son kareyi üretir, ses karışımını ve altyazıları yeniden üretir,
index.html'deki tüm süreleri yeni uzunluğa göre günceller.

Kullanım: python3 tools/rebuild_part.py <oyun-partN klasörü> <kayıt klasörü (frames.json, events.json, place.json, f/)>
"""
import json
import math
import os
import re
import subprocess
import sys

part, rec = map(os.path.abspath, sys.argv[1:3])
run = lambda *a: subprocess.run(a, check=True, stdin=subprocess.DEVNULL)

# 1) kareler -> 30 fps 1080x1920 video (her kare kendi süresi kadar gösterilir)
fr = json.load(open(os.path.join(rec, "frames.json")))
end = json.load(open(os.path.join(rec, "events.json")))[-1][0]
fr = [t for t in fr if t < end]  # bitişten sonraki kareleri at (son satır kısaltıldıysa)
lst = os.path.join(rec, "list.txt")
with open(lst, "w") as f:
    for i, t in enumerate(fr):
        nt = fr[i + 1] if i + 1 < len(fr) else end
        f.write(f"file '{rec}/f/{i:05d}.jpg'\nduration {max(nt - t, 0.001):.4f}\n")
    f.write(f"file '{rec}/f/{len(fr) - 1:05d}.jpg'\n")
gp = os.path.join(part, "assets", "gameplay.mp4")
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
    "fps=30,scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
    "-g", "30", "-movflags", "+faststart", gp)

# 2) zaman verisi
for n in ("events.json", "place.json"):
    run("cp", os.path.join(rec, n), os.path.join(part, "data", n))

# 3) kapanış kartı arka planı
run("ffmpeg", "-v", "error", "-y", "-sseof", "-0.15", "-i", gp, "-frames:v", "1", "-update", "1",
    "-vf", "boxblur=22:2,eq=brightness=-0.06", "-q:v", "3", os.path.join(part, "assets", "endcard", "lastframe_blur.jpg"))

# 4) ses ve altyazı
run(sys.executable, os.path.join(part, "tools", "make_mix.py"))
run(sys.executable, os.path.join(part, "tools", "make_captions.py"))

# 5) süreleri güncelle: oynanış uzunluğu T (ses karışımının uzunluğundan), kapanış kartı T..T+3.2
mix_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         os.path.join(part, "assets", "audio", "mix.wav")]))
T = math.floor(mix_dur * 10) / 10
idx = os.path.join(part, "index.html")
s = open(idx).read()
O = float(re.search(r'<video id="game"[^>]*data-duration="([\d.]+)"', s).group(1))
if abs(O - T) > 1e-6:
    pairs = [(f'data-duration="{O:g}"', f'data-duration="{T:g}"'),
             (f'data-duration="{round(O + 3.2, 1):g}"', f'data-duration="{round(T + 3.2, 1):g}"'),
             (f'data-start="{O:g}" data-duration="3.2"', f'data-start="{T:g}" data-duration="3.2"'),
             (f'data-start="{O + 0.25:.2f}"', f'data-start="{T + 0.25:.2f}"'),
             (f", {O:g});", f", {T:g});"), (f", {O + 0.2:.2f});", f", {T + 0.2:.2f});"),
             (f", {O + 0.55:.2f});", f", {T + 0.55:.2f});"), (f", {O + 0.7:.2f});", f", {T + 0.7:.2f});")]
    for a, b in pairs:
        if a not in s:
            sys.exit(f"index.html içinde bulunamadı: {a}")
        s = s.replace(a, b)
    open(idx, "w").write(s)
print(f"ok: oynanış {O:g} -> {T:g} sn, toplam {round(T + 3.2, 1):g} sn")
