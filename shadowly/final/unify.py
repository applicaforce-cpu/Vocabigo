"""Kapanışlar: 5 tema, tek marka ailesi (lacivert + turuncu). Bitmiş yayın videosunun yalnız kapanış GÖRÜNTÜSÜNÜ değiştirir (ses aynı).
final/make.py sonunda çalışır.  Kullanım (shadowly/ içinde): python3 final/unify.py"""
import json, os, re, subprocess
W1, T2 = "Speak without thinking.", "Speak naturally."
MF, PD, SF = "More practice.<br>More fluency.", "Practice daily.<br>Speak fluently.", "Speak fluently."
WRONG = "Stop studying<br>the wrong way.<br>Try shadowing."
# yayın adı: (zaman bilgisinin klasörü, tema, slogan)
V = {
 "01-say-it-out-loud": ("01-say-it-out-loud-v5", "zipper", W1), "02-what-is-shadowing": ("02-what-is-shadowing-v2", "echo", T2),
 "03-nervous-in-meetings": ("03-nervous-in-meetings-v3", "chat", MF), "04-think-in-english": ("04-think-in-english-v2", "daily", PD),
 "05-grammar-mistakes": ("05-grammar-mistakes-v2", "night", SF), "06-not-enough-words": ("06-not-enough-words-v2", "zipper", W1),
 "07-app-tour": ("07-app-tour-v3", "echo", T2), "08-ielts": ("08-ielts-v3", "chat", MF), "09-ielts-surprise": ("09-ielts-surprise-v2", "daily", PD),
 "10-why-shadowing": ("10-why-shadowing-v2", "night", WRONG), "11-how-to-shadow": ("11-how-to-shadow-v2", "night", SF),
 "12-minutes-a-day": ("12-minutes-a-day-v2", "echo", T2), "13-what-first": ("13-what-first", "night", SF),
 "14-textbook-english": ("14-textbook-english", "zipper", T2), "15-froze-in-meeting": ("15-froze-in-meeting", "echo", "Speak with confidence."),
 "17-running-late": ("17-running-late", "chat", PD), "18-lost-mid-chat": ("18-lost-mid-chat", "daily", W1),
 "19-drill-01": ("19-drill-01", "night", MF), "20-drill-02": ("20-drill-02", "zipper", W1),
}
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
env = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DISABLE_TELEMETRY": "1"}
cards = {}
for name, (src, theme, slogan) in V.items():
    key = theme + "-" + re.sub(r"[^a-z]+", "-", slogan.lower().replace("<br>", " ")).strip("-")
    card = f"final/cards/{key}/card.mp4"
    if key not in cards:
        d = os.path.dirname(card); os.makedirs(d, exist_ok=True)
        json.dump({"cta": theme, "slogan": slogan, "colors": {"dark": "#0d1730", "light": "#fff", "ink": "#0d1730", "accent": "#ff9f1c"},
                   "music": {"bpm": 96, "chords": [[262, 330, 392]], "arp": [0, 1, 2, 1, 0, 1, 2, 1]}, "lines": {}, "scenes": []}, open(f"{d}/script.json", "w"))
        subprocess.run(["python3", "engine/build.py", d], check=True, stdout=subprocess.DEVNULL)
        subprocess.run("npx --yes hyperframes@0.10.2 render -o card.mp4", shell=True, cwd=d, env=env, check=True, capture_output=True)
        cards[key] = card
    out = f"final/shadowly-final-{name}.mp4"
    if src:
        t = json.load(open(f"{src}/data/timing.json")); at = t["cta"] if "cta" in t else t["marks"]["cta"]
    else:
        at = dur(out) - (dur(f"final/cta-{theme}/cta.mp4") - 0.15)
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", card, "-filter_complex",
                    f"[1:v]trim=start=0.15,setpts=PTS-STARTPTS+{at}/TB[c];[0:v][c]overlay=enable='gte(t,{at})':eof_action=repeat[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out); print(name, theme, round(at, 2), round(dur(out), 1))
