"""Kullanim: python render.py <sahne...>            -> out/<sahne>.mp4
           python render.py --stills <sahne> 1,4   -> out/<sahne>_<t>.jpg"""
import sys, time, subprocess, importlib
from multiprocessing import Pool
from pathlib import Path
import cv2

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scenes"))
import common

# (baslik, alt not) - film Ingilizce
R_ = "Artist's reconstruction"
META = {"astronaut": ("WHAT IF THE MOON DISAPPEARED TOMORROW?", R_),
        "space": ("", "Thought experiment · not to scale"),
        "moon_ocean": ("", R_), "milkyway": ("", R_), "coast": ("", R_), "storm": ("", R_),
        "turtles": ("", R_), "aurora": ("", R_),
        "tilt": ("", "Schematic · angle and speed exaggerated")}
S = {}


def init(name):
    cv2.setNumThreads(1)
    mod = importlib.import_module(name)
    S["m"], S["s"] = mod, mod.Scene()
    a, b = META[name]
    S["txt"] = common.text_layer([(b, 64, 1020, 22, 0.6)])
    S["title"] = common.text_layer([(a, (common.W - 1180) // 2, 930, 50, 1.0)]) if a else None


def one(i):
    t = i / common.FPS
    c = common.np.clip(S["s"].frame(t), 0, 1)
    rgb, al = S["txt"]
    c = common.mix(c, rgb, al)
    if S["title"]:
        rgb, al = S["title"]
        k = float(common.smooth(0.8, 1.8, t) * common.smooth(6.0, 5.0, t))
        c = c * (1 - 0.62 * k * common.np.exp(-((common.YY - 958) / 85) ** 2))[..., None]     # yazi arkasi
        c = common.mix(c, rgb, al * k)
    return common.finish(c, i).tobytes()


if __name__ == "__main__":
    out = ROOT / "out"; out.mkdir(exist_ok=True)
    if sys.argv[1] == "--stills":
        name = sys.argv[2]; init(name)
        for t in sys.argv[3].split(","):
            fr = common.np.frombuffer(one(int(float(t) * common.FPS)), common.np.uint8).reshape(common.H, common.W, 3)
            cv2.imwrite(str(out / f"{name}_{t}.jpg"), fr)
        sys.exit()
    for name in sys.argv[1:]:
        t0 = time.time()
        n = int(importlib.import_module(name).DUR * common.FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080",
                               "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                               "-pix_fmt", "yuv420p", str(out / f"{name}.mp4")], stdin=subprocess.PIPE)
        with Pool(4, init, (name,)) as pool:
            for fr in pool.imap(one, range(n), chunksize=2):
                ff.stdin.write(fr)
        ff.stdin.close(); ff.wait()
        print(f"{name}: {n} kare, {time.time() - t0:.0f} sn")
