"""Manim sahneleri; sure alignment.json'dan gelir."""
import json, os, shutil, subprocess, sys
from textlib import EP, ROOT, TAG

a = json.loads((EP / f"audio/{TAG}/alignment.json").read_text(encoding="utf-8"))
s = next(x for x in a["scenes"] if x["id"] == "s02_4")
out = EP / "renders/public"; out.mkdir(parents=True, exist_ok=True)
media = EP / "renders/manim"
subprocess.run([sys.executable, "-m", "manim", "-qh", "--fps", "30", "--media_dir", str(media), str(ROOT / "templates/manim/timebar.py"), "TimeBar"],
               env={**os.environ, "SCENE_SECONDS": str(s["end"] - s["start"])}, check=True)
shutil.copy(next(media.rglob("TimeBar.mp4")), out / "timebar.mp4")
