"""story-loop 4. adımı (yeniden kanca): kartı, bitmiş videonun kapanışından hemen öncesine ekler.
Eski dosyalar değişmez; yanına -loop sürümü yazılır.  Kullanım (shadowly/ içinde): python3 loop-cards/splice.py"""
import json, subprocess
V = ["01-say-it-out-loud-v4:shadowly-01-v4", "02-what-is-shadowing:shadowly-02-what-is-shadowing", "03-nervous-in-meetings-v2:shadowly-03-v2",
     "04-think-in-english:shadowly-04-think-in-english", "05-grammar-mistakes:shadowly-05-grammar-mistakes", "06-not-enough-words:shadowly-06-not-enough-words"]
import glob, os
cards = json.load(open("loop-cards/data/timing.json"))["scenes"]
for item, c in zip(V, cards):
    d = item.split(":")[0]
    src = [f for f in glob.glob(f"{d}/*.mp4") if "-loop" not in f][0]
    cta = json.load(open(f"{d}/data/timing.json"))
    cta = cta["marks"]["cta"] if "marks" in cta else 26.732   # 01-v4: index.html'deki window.CTA zamanı
    out = src[:-4] + "-loop.mp4"
    s, e = c["start"], c["end"]
    f = (f"[0:v]trim=0:{cta},setpts=PTS-STARTPTS,fps=30[v0];[0:a]atrim=0:{cta},asetpts=PTS-STARTPTS[a0];"
         f"[1:v]trim={s}:{e},setpts=PTS-STARTPTS,fps=30[v1];[1:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a1];"
         f"[0:v]trim={cta},setpts=PTS-STARTPTS,fps=30[v2];[0:a]atrim={cta},asetpts=PTS-STARTPTS[a2];"
         "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", "loop-cards/cards.mp4", "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, "cta", cta)
