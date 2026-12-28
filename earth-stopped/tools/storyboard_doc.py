"""Writes docs/storyboard.md from film.json + timing.json."""
import json
from pathlib import Path
f, t = json.loads(Path("film.json").read_text()), json.loads(Path("timing.json").read_text())
WHAT = {"clip": "Blender path-traced shot", "globe": "3D planet", "inertia": "3D inertia demonstration",
        "map": "relief map, ocean model", "photo": "still picture with motion", "orbit": "orbit diagram", "sky": "ground view of the sky"}
mm = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"
rows = ["# Storyboard", "", "| Shot | Time | Picture | Camera / action keys | Narration |", "|---|---|---|---|---|"]
for s in f["scenes"]:
    words = " ".join(x["text"] for x in t["sentences"] if s["start"] <= x["start"] < s["end"])
    p = s["params"]
    what = WHAT[s["type"]] + (f": {p['shot']}" if s["type"] == "clip" else "")
    keys = ", ".join(sorted(k for k, v in p.items() if isinstance(v, list))) or "-"
    rows.append(f"| {s['id']} | {mm(s['start'])}-{mm(s['end'])} | {what} | {keys} | {words} |")
Path("docs/storyboard.md").write_text("\n".join(rows) + "\n")
