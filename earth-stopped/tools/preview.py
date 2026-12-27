"""python tools/preview.py name s01 s02 ...  -> renders/previews/name.mp4 (shots with their sound)."""
import glob, json, os, subprocess, sys
from pathlib import Path
name, *ids = sys.argv[1:]
sc = {s["id"]: s for s in json.load(open("film.json"))["scenes"]}
Path("renders/previews").mkdir(parents=True, exist_ok=True)
args = ["ffmpeg", "-y", "-loglevel", "error"]
for i in ids:
    args += ["-i", max(glob.glob(f"cache/{i}-*.mp4"), key=os.path.getmtime)]
for i in ids:
    args += ["-ss", str(sc[i]["start"]), "-t", str(sc[i]["end"] - sc[i]["start"]), "-i", "cache/film-audio.wav"]
n = len(ids)
fl = "".join(f"[{k}:v]" for k in range(n)) + f"concat=n={n}:v=1:a=0[v];" + "".join(f"[{n + k}:a]" for k in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]"
args += ["-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "24", "-c:a", "aac", "-ar", "48000", "-movflags", "+faststart", f"renders/previews/{name}.mp4"]
subprocess.run(args, check=True)
