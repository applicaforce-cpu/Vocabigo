"""Video kontrolu (08_qa_check.py bir .mp4 verildiginde bunu calistirir)."""
import json, re, shutil, subprocess
from pathlib import Path
from textlib import EP, TAG

NAMES = ["Rumeli Hisarı", "Çandarlı Halil Pasha", "Giustiniani", "Ali Qushji", "Süleymaniye", "Palaiologina"]

def check(video: Path):
    ff = lambda *a: subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-nostats", "-i", str(video), *a, "-f", "null", "-"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    info = json.loads(subprocess.check_output([shutil.which("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dur = float(info["format"]["duration"])
    rows = []
    add = lambda n, ok, d: rows.append(("GECTI" if ok else "KALDI", n, d))
    add("cozunurluk/fps", (v["width"], v["height"], v["r_frame_rate"]) == (1920, 1080, "30/1"), f"{v['width']}x{v['height']} {v['r_frame_rate']}")
    add("ses ornekleme", a["sample_rate"] == "48000", a["sample_rate"])
    lo, hi = (480, 780) if TAG == "full" else (90, 103)
    add(f"sure {lo}-{hi} sn", lo <= dur <= hi, f"{dur:.1f} sn")
    log = ff("-af", "ebur128=peak=true", "-vn").split("Summary:")[-1]
    lufs, peak = float(re.search(r"I:\s+(-?[\d.]+) LUFS", log)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", log)[1])
    add("ses seviyesi -14±1", -15 <= lufs <= -13, f"{lufs} LUFS")
    add("true peak <= -1.0", peak <= -1.0, f"{peak} dBTP")
    sil = re.findall(r"silence_start: ([\d.]+)", ff("-af", "silencedetect=n=-45dB:d=2.5", "-vn"))
    add("sessizlik >2.5 sn", not sil, ", ".join(sil) or "yok")
    black = re.findall(r"black_start:([\d.]+)", ff("-vf", "blackdetect=d=0.2:pix_th=0.04:pic_th=0.98", "-an"))
    add("siyah kare", not black, ", ".join(black) or "yok")
    assets = json.loads((EP / "02_sources.json").read_text(encoding="utf-8"))["assets"]
    bad = [x["id"] for x in assets if not (x.get("license") and x.get("owner") and x.get("link"))]
    missing = [i for i in ("cannon", "music") if i not in {x["id"] for x in assets}]
    add("lisans kaydi", not bad and not missing, f"eksik: {bad + missing}" if bad or missing else f"{len(assets)} varlik")
    script = (EP / "03_script.md").read_text(encoding="utf-8")
    srt = " ".join(l for l in video.with_suffix(".srt").read_text(encoding="utf-8").split("\n") if l and not l.isdigit() and "-->" not in l)
    said = srt.split()
    narr = " ".join(x["display_text"] for x in json.loads((EP / f"audio/{TAG}/narration_manifest.json").read_text(encoding="utf-8")))
    wrong = [n for n in NAMES if n not in script] + [n for n in NAMES if n in narr and n not in srt]
    add("ozel isim yazimi", not wrong, f"sorunlu: {wrong}" if wrong else f"senaryo ve altyazi ({len(said)} kelime)")
    a_ = json.loads((EP / f"audio/{TAG}/alignment.json").read_text(encoding="utf-8"))
    add("Whisper hizalama >=%90", a_["match"] >= 0.9, f"%{a_['match']*100:.0f}")
    text = "| sonuc | kontrol | deger |\n|---|---|---|\n" + "".join(f"| {r} | {n} | {d} |\n" for r, n, d in rows)
    (EP / f"renders/qa_{TAG}.md").write_text(text, encoding="utf-8")
    print(text)
