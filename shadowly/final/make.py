"""Yayın sürümleri (en fazla 35 sn): eski videodan seçilen parçalar + yeniden kanca kartı + güncel kapanış.
Kullanım (shadowly/ içinde): python3 final/make.py"""
import json, shutil, subprocess
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def marks(d): return json.load(open(f"{d}/data/timing.json")).get("marks")
cards = json.load(open("loop-cards/data/timing.json"))["scenes"]
def plan():
    d = "01-say-it-out-loud-v4"; yield "01-say-it-out-loud", f"{d}/shadowly-01-say-it-out-loud-v4.mp4", [(0, 26.732)], "zipper"
    d = "02-what-is-shadowing"; m = marks(d); yield "02-what-is-shadowing", f"{d}/shadowly-{d}.mp4", [(0, m["solo"])], "echo"          # tek başına + uygulama bölümü çıktı
    d = "03-nervous-in-meetings-v2"; yield "03-nervous-in-meetings", f"{d}/shadowly-{d}.mp4", [(0, marks(d)["cta"])], "chat"
    d = "04-think-in-english"; yield "04-think-in-english", f"{d}/shadowly-{d}.mp4", [(0, marks(d)["cta"])], "daily"
    d = "05-grammar-mistakes"; m = marks(d); yield d, f"{d}/shadowly-{d}.mp4", [(0, m["r2"] - 0.05), (m["try2"] - 0.05, m["reply"])], "night"   # 2. tur + yanıt çıktı
    d = "06-not-enough-words"; m = marks(d); yield d, f"{d}/shadowly-{d}.mp4", [(0, m["r2"] - 0.05), (m["try2"] - 0.05, m["cta"])], "zipper"
for (name, src, keep, theme), c in zip(plan(), cards):
    cta = f"final/cta-{theme}/cta.mp4"
    parts = [(0, a, b) for a, b in keep] + [(1, c["start"], c["end"]), (2, 0.15, dur(cta))]
    f = "".join(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30[v{n}];[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=44100[a{n}];" for n, (i, a, b) in enumerate(parts))
    f += "".join(f"[v{n}][a{n}]" for n in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", "loop-cards/cards.mp4", "-i", cta, "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"final/shadowly-final-{name}.mp4"], check=True)
shutil.copy("07-app-tour-v3/shadowly-07-app-tour-v3.mp4", "final/shadowly-final-07-app-tour.mp4")
shutil.copy("08-ielts-v3/shadowly-08-ielts-v3.mp4", "final/shadowly-final-08-ielts.mp4")
shutil.copy("09-ielts-surprise-v2/shadowly-09-ielts-surprise-v2.mp4", "final/shadowly-final-09-ielts-surprise.mp4")
shutil.copy("10-why-shadowing-v2/shadowly-10-why-shadowing-v2.mp4", "final/shadowly-final-10-why-shadowing.mp4")
shutil.copy("11-how-to-shadow-v2/shadowly-11-how-to-shadow-v2.mp4", "final/shadowly-final-11-how-to-shadow.mp4")
shutil.copy("12-minutes-a-day-v2/shadowly-12-minutes-a-day-v2.mp4", "final/shadowly-final-12-minutes-a-day.mp4")
shutil.copy("13-what-first/shadowly-13-what-first.mp4", "final/shadowly-final-13-what-first.mp4")
shutil.copy("01-say-it-out-loud-v5/shadowly-01-say-it-out-loud-v5.mp4", "final/shadowly-final-01-say-it-out-loud.mp4")   # güvenli alan + yetişkin tonu revizyonu
shutil.copy("02-what-is-shadowing-v2/shadowly-02-what-is-shadowing-v2.mp4", "final/shadowly-final-02-what-is-shadowing.mp4")   # güvenli alan + yetişkin tonu revizyonu
shutil.copy("03-nervous-in-meetings-v3/shadowly-03-nervous-in-meetings-v3.mp4", "final/shadowly-final-03-nervous-in-meetings.mp4")   # güvenli alan + yetişkin tonu revizyonu
shutil.copy("04-think-in-english-v2/shadowly-04-think-in-english-v2.mp4", "final/shadowly-final-04-think-in-english.mp4")   # güvenli alan + yetişkin tonu revizyonu
shutil.copy("14-textbook-english/shadowly-14-textbook-english.mp4", "final/shadowly-final-14-textbook-english.mp4")
shutil.copy("15-froze-in-meeting/shadowly-15-froze-in-meeting.mp4", "final/shadowly-final-15-froze-in-meeting.mp4")
shutil.copy("17-running-late/shadowly-17-running-late.mp4", "final/shadowly-final-17-running-late.mp4")
shutil.copy("18-lost-mid-chat/shadowly-18-lost-mid-chat.mp4", "final/shadowly-final-18-lost-mid-chat.mp4")
shutil.copy("19-drill-01/shadowly-19-drill-01.mp4", "final/shadowly-final-19-drill-01.mp4")
shutil.copy("20-drill-02/shadowly-20-drill-02.mp4", "final/shadowly-final-20-drill-02.mp4")
exec(open("final/unify.py").read())
shutil.copy("21-too-slow/shadowly-21-too-slow.mp4", "final/shadowly-final-21-too-slow.mp4")
shutil.copy("22-small-words/shadowly-22-small-words.mp4", "final/shadowly-final-22-small-words.mp4")
