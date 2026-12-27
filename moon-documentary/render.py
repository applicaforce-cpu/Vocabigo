"""Kullanim: python render.py <sahne...>            -> out/<sahne>.mp4
           python render.py --stills <sahne> 1,4   -> out/<sahne>_<t>.jpg"""
import sys, time, subprocess, importlib
from multiprocessing import Pool
from pathlib import Path
import cv2

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scenes"))
import common

# (ekrandaki etiket, temsili canlandirma notu)
META = {"astronaut": ("TEST 1 · 3B kamera ve katmanlı derinlik", "Temsilî canlandırma"),
        "storm": ("TEST 2 · Su, bulut, sis ve ışık", "Temsilî canlandırma · atmosfer planı"),
        "space": ("TEST 3 · Ay yok oluyor", "Temsilî canlandırma · ölçek gerçek değil"),
        "moon_ocean": ("Aynı an, Dünya'dan bakış", "Temsilî canlandırma · Güneş gelgitleri sürer")}
S = {}


def init(name):
    cv2.setNumThreads(1)
    mod = importlib.import_module(name)
    S["m"], S["s"] = mod, mod.Scene()
    a, b = META[name]
    S["txt"] = common.text_layer([(a, 64, 52, 30, 0.85), (b, 64, 1010, 24, 0.7)])


def one(i):
    c = S["s"].frame(i / common.FPS)
    rgb, al = S["txt"]
    c = common.np.clip(c, 0, 1)
    c = common.mix(c, rgb, al)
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
