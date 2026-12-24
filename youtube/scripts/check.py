"""Otomatik kontrol. Kullanim: check.py <slug>"""
import csv, subprocess, sys
from common import *

p, s = project(sys.argv[1])
date = load(p / "state.json", {}).get("date") or sys.exit("once render.py")
out = ROOT / "output" / f"{date}-{sys.argv[1]}"
video = out / "video.mp4"
lo, hi = (45, 90) if s.get("test") else (480, 780)
res = []
def check(name, ok, info=""): res.append((ok, f"{'GECTI' if ok else 'KALDI'}  {name}  {info}"))
d = duration(video)
check("sure", lo <= d <= hi, f"{d/60:.2f} dk")
t = load(p / "timings.json", {})
check("ses-altyazi hizasi", t["match"] >= 0.9, f"%{t['match']*100:.0f} eslesme")
last = re.findall(r"--> (\d+):(\d+):(\d+),(\d+)", (out / "subtitles.srt").read_text())[-1]
end = int(last[0]) * 3600 + int(last[1]) * 60 + int(last[2]) + int(last[3]) / 1000
check("altyazi sonu", abs(end - t["total"]) < 2.5 and end <= d + 0.1, f"{end:.1f}/{d:.1f} sn")
def ff(*a):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), *a, "-f", "null", "-"], capture_output=True, text=True).stderr
black = re.findall(r"black_start:([\d.]+)", ff("-vf", "blackdetect=d=0.2:pix_th=0.05:pic_th=0.98", "-an"))
check("siyah kare", not black, ",".join(black[:5]))
# sessizlik anlatimda aranir (muzik bosluklari gizlemesin)
narr = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p / "audio/narration.wav"), "-af", "silencedetect=n=-45dB:d=2", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = re.findall(r"silence_start: ([\d.]+)", narr)
check("sessiz bosluk", not sil, ",".join(sil[:5]))
rows = list(csv.DictReader(open(out / "credits.csv")))
need = {str(x["id"]) for x in s["scenes"] if not x.get("card")}
bad = [r["scene"] for r in rows if not (r["owner"] and r["link"].startswith("https://") and
       re.match(r"(public domain|pd\b|cc0|cc by \d|pexels license)", r["license"], re.I))]
missing = need - {r["scene"] for r in rows}
check("lisans", not bad and not missing, f"hatali={bad} eksik={sorted(missing)}" if bad or missing else f"{len(rows)} kayit")
check("muzik", any(r["scene"] == "music" for r in rows))
odd = [f"{x['id']}:{x['end']-x['start']:.1f}" for x in t["scenes"] if not 3.5 <= x["end"] - x["start"] <= 8.5]
check("sahne suresi 4-8 sn", not odd, " ".join(odd[:12]))
text = "\n".join(r for _, r in res)
(out / "check.txt").write_text(text + "\n"); print(text)
sys.exit(0 if all(o for o, _ in res) else 1)
