"""The whole film in 3D: one entry per narrated scene, timed by out/timing.json and out/alignment.json.

  python v3/film.py --sheet [names]   contact sheet of five stills per scene (renders/v3/sheet.jpg)
  python v3/film.py [names]           clips renders/v3/scenes/<name>.mp4 (existing ones are kept; --force redoes)

Frames are computed at 2560x1440 and scaled down to 1920x1080 to keep waves and ridges from shimmering.
"""
import importlib, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import ROOT, Renderer, Text, ease  # noqa: E402
from common3d import track  # noqa: E402
import overlays  # noqa: E402

FPS = 30
W, H = 1920, 1080
SS = (int(os.environ.get("RW", 2560)), int(os.environ.get("RH", 1440)))
OUT = ROOT / "renders" / "v3"
TIMING = json.loads((ROOT / "out/timing.json").read_text(encoding="utf-8"))
ALIGN = json.loads((ROOT / "out/alignment.json").read_text(encoding="utf-8"))
ORDER = ["hook", "astronaut", "space", "moon_ocean", "milkyway", "coast", "storm", "turtles", "aurora", "tilt"]


def dur(name):
    return round(TIMING[name]["dur"] * FPS) / FPS


def word(scene, w):
    return next(x["s"] for x in ALIGN[scene] if x["w"] == w)


HOOK_CUT = 1.45                     # the sea, the Moon goes out, then the lunar surface
LUNAR0 = dur("hook") - HOOK_CUT     # the walk continues seamlessly from hook into astronaut
L_END = LUNAR0 + dur("astronaut")
LUNAR = {"cam": [[0.0, 0.55, 0.75, 2.6, 0.0, 1.15, 9.0], [LUNAR0, 0.25, 1.60, 2.9, 0.0, 2.05, 9.0],
                 [LUNAR0 + 4.2, -0.40, 1.85, 3.7, 0.0, 2.35, 9.0], [L_END, 0.05, 2.30, 5.2, 0.15, 3.70, 11.0]],
         "dissolve": (LUNAR0 + word("astronaut", "now") + 0.55, LUNAR0 + word("astronaut", "away") + 0.45)}

GONE = word("space", "gone") - 0.1
OUT_AT = word("moon_ocean", "out") - 0.15
BUT = word("space", "but")

# scene: list of (module, start in scene, params, local time offset)
SCENES = {
    "hook": [("ocean", 0.0, {"gone_at": 0.75, "eye0": (0.2, 2.8, 2.0), "eye1": (0.3, 3.0, 4.0)}, 0.0),
             ("lunar", HOOK_CUT, LUNAR, 0.0)],
    "astronaut": [("lunar", 0.0, LUNAR, LUNAR0)],
    "space": [("space", 0.0, {"gone_at": GONE, "light_at": 99.0, "sun": (-0.98, 0.12, 0.04), "spin": 0.55,
                              "cam": [[0.0, 0.95, 0.40, 5.4, 1.05, 0.12, 0.0], [BUT / dur("space"), 0.65, 0.50, 4.6, 0.85, 0.12, 0.0],
                                      [1.0, 0.05, 0.40, 3.05, 0.20, 0.10, 0.0]]}, 0.0)],
    "moon_ocean": [("ocean", 0.0, {"gone_at": OUT_AT, "eye0": (0.0, 2.5, 0.0), "eye1": (0.6, 3.6, 9.0),
                                   "look0": (0.2, 3.6, 40.0), "look1": (0.8, 7.4, 46.0)}, 0.0)],
    "milkyway": [("mountains", 0.0, {"adapt": (0.0, 4.5), "cam": [[0.0, 0, 3.0, 0, 0, 20, 100], [dur("milkyway"), 1.5, 5.0, 20, 0, 34, 100]]}, 0.0)],
    "coast": [("coast", 0.0, {"cam": [[0.0, -17, 31, -20, 4, 0, 34], [7.0, -11, 21, 2, 7, 0, 46],
                                      [dur("coast"), -7, 10.5, 27, 6, 0, 60]]}, 0.0)],
    "storm": [("ocean", 0.0, {"storm": 1.0, "bolts": [2.35, word("storm", "weakens") + 2.3], "eye0": (0.0, 4.2, 0.0),
                              "eye1": (-0.8, 3.5, 7.0), "look0": (0.2, 4.3, 40.0), "look1": (-0.4, 3.9, 47.0)}, 0.0)],
    "turtles": [("turtles", 0.0, {"lamps": (word("turtles", "danger") - 0.3, word("turtles", "danger") + 1.0),
                                  "cam": [[0.0, 0.06, 0.30, -0.48, 0.0, 0.06, 0.9], [5.0, 0.0, 0.44, -0.72, 0.02, 0.08, 1.5],
                                          [word("turtles", "danger") - 0.4, -0.12, 0.55, -0.90, 0.25, 0.10, 1.8],
                                          [dur("turtles"), -0.55, 0.72, -1.05, 1.55, 0.28, 1.9]]}, 0.0)],
    "aurora": [("mountains", 0.0, {"aurora": 1.0, "cam": [[0.0, 0, 4.0, 0, 0, 27, 100], [word("aurora", "earths"), 0.5, 5.0, 16, 0, 33, 100],
                                                          [dur("aurora"), 0.6, 6.0, 20, 0, 78, 100]]}, 0.0)],
    "tilt": [("space", 0.0, {"gone_at": -20.0, "light_at": -10.0, "sun": (-0.72, 0.22, 0.62), "spin": 0.2,
                             "cam": [[0.0, -0.25, 0.35, 5.7, 0.0, 0.0, 0.0], [1.0, 0.25, 0.25, 4.9, 0.0, 0.0, 0.0]]}, 0.0)],
}


def tilt_angle(t):
    """Schematic history of the axis: steady today, wide swings in early models, narrower in later ones."""
    how, later, q = word("tilt", "how"), word("tilt", "later"), word("tilt", "the")
    wide = ease(t, how, how + 1.0) * (1 - ease(t, later - 0.3, later + 1.2))
    narrow = ease(t, later - 0.3, later + 1.2) * (1 - 0.45 * ease(t, q, q + 2.5))
    return 23.4 + wide * 19.0 * np.sin((t - how) * 2.5) + narrow * 6.0 * np.sin((t - later) * 2.1)


class Film:
    def __init__(self, size=SS):
        self.r = Renderer(*size)
        self.objs = {}
        self.text = Text()

    def frame(self, name, t):
        parts = SCENES[name]
        i = max(k for k, p in enumerate(parts) if t >= p[1] - 1e-9)
        mod, start, params, offset = parts[i]
        if mod not in self.objs:
            self.objs[mod] = importlib.import_module(mod).Scene(self.r)
        end = parts[i + 1][1] if i + 1 < len(parts) else dur(name)
        local = t - start + offset
        if name == "tilt":
            params = dict(params, tilt=tilt_angle(t))
        self.objs[mod].render(local, params, end - start + offset if mod != "space" else end - start)
        d = dur(name)
        fade = 1.0
        if name == "hook":
            fade *= ease(t, 0.0, 0.25)
            fade *= 1 - ease(t, HOOK_CUT - 0.3, HOOK_CUT - 0.01) if i == 0 else ease(t, HOOK_CUT, HOOK_CUT + 0.3)
        elif name != "astronaut":
            fade *= ease(t, 0.0, 0.5)
        if name != "hook":
            fade *= 1 - ease(t, d - (1.2 if name == "tilt" else 0.5), d - 0.02)
        img = self.r.post(local + 0.013 * ORDER.index(name), fade)
        if img.shape[1] != W:
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
        img = np.ascontiguousarray(img)
        overlays.draw(img, self.text, name, t, fade, self, params)
        return img


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")] or ORDER
    (OUT / "scenes").mkdir(parents=True, exist_ok=True)
    if "--sheet" in sys.argv:
        film = Film((1280, 720))
        rows = []
        for name in args:
            row = []
            for f in (0.08, 0.3, 0.52, 0.75, 0.93):
                im = cv2.resize(film.frame(name, round(dur(name) * f * FPS) / FPS), (480, 270), interpolation=cv2.INTER_AREA)
                cv2.putText(im, f"{name} {dur(name) * f:.1f}s", (8, 18), 0, 0.5, (255, 255, 0), 1)
                row.append(im)
            rows.append(np.hstack(row))
            print(name, flush=True)
        Image.fromarray(np.vstack(rows)).save(OUT / "sheet.jpg", quality=92)
        return
    film = None
    for name in args:
        out = OUT / "scenes" / f"{name}.mp4"
        if out.exists() and "--force" not in sys.argv:
            continue
        film = film or Film()
        part = out.with_suffix(".part.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                               "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
        t0, n = time.time(), round(dur(name) * FPS)
        for k in range(n):
            ff.stdin.write(film.frame(name, k / FPS).tobytes())
            if k % 60 == 59:
                print(f"[{name}] {k + 1}/{n}  {(time.time() - t0) / (k + 1):.2f} s/frame", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg failed")
        part.replace(out)
        print("done", name, f"{(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
