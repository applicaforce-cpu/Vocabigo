"""Renders the three quality-test shots of the 3D version.

  python v3/render.py --stills            one sheet of stills per shot (renders/v3/still_*.png)
  python v3/render.py ocean earth vanish  full 1920x1080 30 fps clips (renders/v3/<shot>.mp4)

Needs OpenGL 4.1; on Linux servers EGL (libegl1, libgl1-mesa-dri). Set W/H env vars for drafts.
"""
import importlib, os, subprocess, sys, time
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import ROOT, Renderer, Text, ease  # noqa: E402

FPS = 30
OUT = ROOT / "renders" / "v3"
# eye x,y,z and target x,y,z through the shot (Earth radius 1, Moon at (3.05, 0.55, -1.25))
EARTH_CAM = [[0.0, -0.5, 0.30, 4.7, 0.95, 0.10, 0.0], [0.5, 0.30, 0.50, 4.30, 1.10, 0.14, 0.0],
             [1.0, 1.25, 0.70, 3.80, 1.30, 0.20, 0.0]]
VANISH_CAM = [[0.0, 0.95, 0.40, 5.3, 1.05, 0.12, 0.0], [1.0, 0.60, 0.50, 4.5, 0.90, 0.12, 0.0]]

# shot: list of parts (scene module, seconds, params); parts are joined with a short dip through black
SHOTS = {
    "ocean": [("ocean", 8.0, {})],
    "earth": [("space", 8.0, {"cam": EARTH_CAM, "sun": (-0.82, 0.18, 0.42), "spin": 0.55})],
    "vanish": [("space", 5.0, {"cam": VANISH_CAM, "gone_at": 1.6, "sun": (-0.98, 0.12, 0.04), "spin": 0.55}),
               ("ocean", 8.0, {"gone_at": 2.0, "eye0": (0.9, 4.0, 6.0), "eye1": (0.2, 3.4, 1.0),
                               "look0": (0.8, 5.0, 46.0), "look1": (0.3, 6.0, 42.0)})],
}
LABELS = {"ocean": "MOON SHOWN LARGER THAN LIFE", "space": "SIZES TO SCALE · DISTANCE COMPRESSED · MOONLIGHT EXAGGERATED"}


def frame(r, objs, text, parts, i, t):
    name, dur, p = parts[i]
    if name not in objs:
        objs[name] = importlib.import_module(name).Scene(r)
    objs[name].render(t, p, dur)
    fade = 1.0
    if i > 0:
        fade *= ease(t, 0.0, 0.45)
    if i < len(parts) - 1:
        fade *= 1 - ease(t, dur - 0.45, dur - 0.03)
    img = r.post(t, fade)
    lw = text.layer(LABELS[name], 17, "Inter-SemiBold", (150, 156, 170), 2.0)[0].shape[1]
    text.draw(img, LABELS[name], (30 + lw // 2, 1040), 17, t, 0.3, p["gone_at"] if name == "ocean" and "gone_at" in p else dur - 0.1,
              weight="Inter-SemiBold",
              color=(150, 156, 170), track=2.0, breathe=False)
    if name == "space" and "gone_at" in p:          # the light still on its way to Earth
        g = p["gone_at"]
        k = min(max(t - g, 0.0), 1.28)
        text.draw(img, f"LAST MOONLIGHT IN TRANSIT  {k:0.1f} s", (960, 960), 30, t, g + 0.02, g + 2.3,
                  weight="Inter-SemiBold", track=4.0, breathe=False)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    W, H = int(os.environ.get("W", 1920)), int(os.environ.get("H", 1080))
    args = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SHOTS)
    r, objs, text = Renderer(W, H), {}, Text()
    for name in args:
        parts = SHOTS[name]
        if "--stills" in sys.argv:
            for i, (scene, dur, p) in enumerate(parts):
                times = [1.0, 6.0] if "gone_at" not in p else [p["gone_at"] - 0.2, p["gone_at"] + 0.6, dur - 0.6]
                for t in times:
                    t0 = time.time()
                    Image.fromarray(frame(r, objs, text, parts, i, t)).save(OUT / f"still_{name}{i}_{t:.1f}.png")
                    print(name, scene, t, f"{time.time() - t0:.2f}s", flush=True)
            continue
        out = OUT / f"{name}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                               "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
                              stdin=subprocess.PIPE)
        t0, done = time.time(), 0
        for i, (scene, dur, p) in enumerate(parts):
            for n in range(round(dur * FPS)):
                ff.stdin.write(frame(r, objs, text, parts, i, n / FPS).tobytes())
                done += 1
                if done % 30 == 0:
                    print(f"[{name}] {done} frames, {(time.time() - t0) / done:.2f}s/frame", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg failed")
        print("done", out, f"{(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
