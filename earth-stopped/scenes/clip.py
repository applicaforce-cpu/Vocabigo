"""Scene: a path-traced Blender shot (see blender_city.py), retimed with motion interpolation.

params: shot, t0, t1 (seconds inside the source shot mapped onto this scene), push (slow zoom).
"""
import subprocess
import numpy as np
from PIL import Image
from engine.core import ROOT

FPS = 60
SRC_FPS = {"morning": 12, "storm": 12, "surge": 12, "settlement": 10, "ruins": 10}


class Scene:
    direct = True                      # already tone-mapped: the renderer only adds grain and vignette

    def __init__(self, r):
        self.r = r

    def prepare(self, shot):
        out = ROOT / "cache" / "clips" / shot
        if not (out / "done").exists():
            out.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(SRC_FPS[shot]),
                            "-i", str(ROOT / "renders" / "frames" / shot / "%04d.png"),
                            "-vf", f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
                                   "scale=1920:1080:flags=lanczos,unsharp=5:5:0.45",
                            "-q:v", "2", str(out / "%05d.jpg")], check=True)
            (out / "done").touch()
        return out, len(list(out.glob("*.jpg")))

    def frame(self, t, p, dur):
        out, n = self.prepare(p["shot"])
        u = min(max(t / dur, 0), 1)
        ts = p.get("t0", 0) + (p.get("t1", n / FPS) - p.get("t0", 0)) * u
        k = min(max(int(round(ts * FPS)), 0), n - 1)
        im = Image.open(out / f"{k + 1:05d}.jpg")
        push = p.get("push", 0.02) * u
        if push > 0:
            w, h = im.size
            dx, dy = w * push / 2, h * push / 2
            im = im.resize((self.r.w, self.r.h), Image.BICUBIC, box=(dx, dy, w - dx, h - dy))
        elif im.size != (self.r.w, self.r.h):
            im = im.resize((self.r.w, self.r.h), Image.LANCZOS)
        return np.array(im)
