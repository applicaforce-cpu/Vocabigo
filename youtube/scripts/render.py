"""Montaj: sahne klipleri (onbellekli), muzik, altyazi, kapak, aciklama.
Kullanim: render.py <slug>"""
import csv, datetime, shutil, sys
from common import *

p, s = project(sys.argv[1])
t = load(p / "timings.json", None) or sys.exit("once subtitles.py")
sel = load(p / "selection.json", None) or sys.exit("once pick.py")
log = p / "build.log"; clips = p / "clips"; clips.mkdir(exist_ok=True)
REM = ROOT / "remotion"
if not (REM / "node_modules").exists(): run(["npm", "ci", "--prefix", REM], log)
shell = next(Path("/opt/pw-browsers").glob("chromium_headless_shell-*/*/headless_shell"), None) or \
        next(Path("/opt/pw-browsers").glob("chromium_headless_shell-*/*/chrome-headless-shell"), None)

def remotion(kind, comp, out, props, extra=()):
    cmd = ["npx", "--prefix", REM, "remotion", kind, REM / "src/index.jsx", comp, out, f"--props={json.dumps(props)}",
           f"--public-dir={p / 'img'}", "--log=error", *extra]
    if shell: cmd.append(f"--browser-executable={shell}")
    run(cmd, log)

GRADE = "eq=contrast=1.06:saturation=1.08,colorbalance=rs=-0.03:bs=0.04:rh=0.04:bh=-0.03"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", "-an"]
files, frame = [], 0
for n, (x, tm) in enumerate(zip(s["scenes"], t["scenes"])):
    end = round(tm["end"] * FPS); frames = end - frame; frame = end   # kare hatasi birikmez
    if x.get("card"):
        props = {**x["card"], "frames": frames}
        f = clips / f"c{key(props)}.mp4"
        if not f.exists():
            raw = clips / "card_raw.mp4"
            remotion("render", "Card", raw, props, ["--codec=h264", "--muted"])
            run(["ffmpeg", "-y", "-i", raw, *ENC, f], log)
    else:
        src = p / "img" / sel[str(x["id"])]["file"]
        move = n % 4
        f = clips / f"p{key(src.name, frames, move, GRADE)}.mp4"
        if not f.exists():
            u = f"on/{frames}"
            z = {0: f"1+0.12*{u}", 1: f"1.12-0.12*{u}", 2: "1.12", 3: "1.12"}[move]
            xx = {2: f"(iw-iw/zoom)*{u}", 3: f"(iw-iw/zoom)*(1-{u})"}.get(move, "iw/2-(iw/zoom/2)")
            vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30,eq=brightness=-0.25[bg];"
                  f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
                  f"scale={W*2}:{H*2},zoompan=z='{z}':x='{xx}':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},{GRADE},setsar=1")
            run(["ffmpeg", "-y", "-i", src, "-filter_complex", vf, "-frames:v", str(frames), *ENC, f], log)
    files.append(f)
(clips / "list.txt").write_text("".join(f"file '{f.resolve()}'\n" for f in files))
video = clips / "video.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", clips / "list.txt", "-c", "copy", video], log)

slug = sys.argv[1]
s_date = load(p / "state.json", {}).get("date") or datetime.date.today().isoformat()
save(p / "state.json", {"date": s_date})
out = ROOT / "output" / f"{s_date}-{slug}"; out.mkdir(parents=True, exist_ok=True)
total = t["scenes"][-1]["end"]
narr = p / "audio/narration.wav"
music = load(ROOT / "music/music.json", [])
track = music[int(key(slug), 16) % len(music)] if music else None
inputs = ["-i", video, "-i", narr]
if track:
    inputs += ["-stream_loop", "-1", "-i", ROOT / "music" / track["file"]]
    af = (f"[1:a]apad,asplit[v][sc];[2:a]loudnorm=I=-30:TP=-6,afade=t=in:d=2,afade=t=out:st={total-3}:d=3[m];"
          "[m][sc]sidechaincompress=threshold=0.05:ratio=4[md];[v][md]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5[a]")
else:
    af = "[1:a]apad,loudnorm=I=-15:TP=-1.5[a]"
srt = str(p / "subtitles.srt").replace(":", r"\:")
vf = f"[0:v]subtitles='{srt}':force_style='FontName=DejaVu Sans,FontSize=16,BorderStyle=3,OutlineColour=&H80000000,Outline=2,Shadow=0,MarginV=24'[vo]"
final = out / "video.mp4"
run(["ffmpeg", "-y", *inputs, "-filter_complex", vf + ";" + af, "-map", "[vo]", "-map", "[a]", *[a for a in ENC if a != "-an"],
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", final], log)
shutil.copy(p / "subtitles.srt", out / "subtitles.srt")

th = s.get("thumbnail", {})
pic = sel.get(str(th.get("scene")), next(iter(sel.values())))
remotion("still", "Thumb", out / "thumbnail.jpg", {"text": th.get("text", s["title"]), "image": pic["file"]},
         ["--image-format=jpeg", "--scale=0.6667"])

rows = [{"scene": k, **{c: v[c] for c in ("source", "owner", "license", "link", "title")}} for k, v in sel.items()]
if track: rows.append({"scene": "music", "source": "Wikimedia Commons", **{c: track[c] for c in ("owner", "license", "link", "title")}})
for dest in (p / "credits.csv", out / "credits.csv"):
    with open(dest, "w", newline="") as fh:
        w = csv.DictWriter(fh, ["scene", "source", "owner", "license", "link", "title"]); w.writeheader(); w.writerows(rows)

meta = p / "meta.md"
chap, seen = [], set()
for x, tm in zip(s["scenes"], t["scenes"]):
    if x.get("section") and x["section"] not in seen:
        seen.add(x["section"]); sec = int(tm["start"]); chap.append(f"{sec//60}:{sec%60:02d} {x['section']}")
att = sorted({f"- {r['title']} — {r['owner']} ({r['license']}) {r['link']}" for r in rows})
(out / "description.txt").write_text((meta.read_text() if meta.exists() else s["title"]) +
    "\n\nCHAPTERS\n" + "\n".join(chap) + "\n\nCREDITS\n" + "\n".join(att) + "\n\nNarration uses a synthetic (AI) voice.\n")
print("video:", final)
