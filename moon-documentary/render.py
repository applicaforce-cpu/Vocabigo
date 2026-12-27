"""python render.py <sahne...>   -> renders/scenes/<sahne>.mp4
python render.py --sheet        -> renders/qa_contact_sheet.jpg (her alt cekimden bir kare)"""
import importlib, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scenes"))
sys.path.insert(0, str(ROOT))
import common
from shots import SHOTS, NTH

W, H, FPS = common.W, common.H, common.FPS
SCHEMATIC = {"space", "tilt"}
# (acilis, kapanis) kararma suresi; 0 = duz kesme
FADES = {"hook": (0.0, 0.0), "astronaut": (0.0, 0.25), "space": (0.25, 0.2), "moon_ocean": (0.2, 0.3),
         "tilt": (0.3, 1.2)}
S = {}


def resolve(name):
    """Alt cekimlerin baslangic anlari."""
    out = []
    for i, (at, a, b, note) in enumerate(SHOTS[name]):
        if isinstance(at, str):
            at = common.word(name, at, None, NTH.get((name, at), 1))
            if at is None:
                raise SystemExit(f"{name}: '{SHOTS[name][i][0]}' kelimesi hizalamada yok")
            at = max(0.0, at - 0.08)
        out.append((float(at), a, b, note))
    return out


def camera(c, name, t, dur):
    shots = S["shots"]
    i = max(j for j, s in enumerate(shots) if s[0] <= t + 1e-6)
    t0, a, b, _ = shots[i]
    t1 = shots[i + 1][0] if i + 1 < len(shots) else dur
    u = float(common.smooth(0, 1, (t - t0) / max(t1 - t0, 0.01)) * 0.7 + 0.3 * (t - t0) / max(t1 - t0, 0.01))
    cx, cy, z = (a[k] + (b[k] - a[k]) * u for k in range(3))
    z = max(z, 1.0) * 1.012                           # nefes payi
    cx = min(max(cx, 0.5 / z), 1 - 0.5 / z) * W + np.sin(t * 0.9) * 2.2
    cy = min(max(cy, 0.5 / z), 1 - 0.5 / z) * H + np.sin(t * 0.63 + 1) * 1.8
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def init(name):
    cv2.setNumThreads(1)
    mod = importlib.import_module(name)
    S.update(name=name, mod=mod, s=mod.Scene(), shots=resolve(name))
    S["label"] = common.text_layer([("SCHEMATIC" if name in SCHEMATIC else "REPRESENTATIVE", 56, 1032, 18, 0.45)])
    S["title"] = common.text_layer([("WHAT IF THE MOON", 72, 70, 46, 0.95), ("DISAPPEARED TOMORROW?", 72, 128, 46, 0.95)]) \
        if name == "astronaut" else None


def one(i):
    name, dur = S["name"], S["mod"].DUR
    t = i / FPS
    c = np.clip(S["s"].frame(t), 0, 1).astype(np.float32)
    c = camera(c, name, t, dur)
    if hasattr(S["s"], "overlay"):
        c = S["s"].overlay(c, t)
    c = common.mix(c, *S["label"])
    if S["title"]:
        rgb, al = S["title"]
        c = common.mix(c, rgb, al * float(common.smooth(0.2, 0.9, t) * common.smooth(3.2, 2.5, t)))
    fin, fout = FADES.get(name, (0.3, 0.3))
    k = (common.smooth(0, fin, t) if fin else 1.0) * (common.smooth(dur, dur - fout, t) if fout else 1.0)
    return common.finish(c * float(k), i).tobytes()


def still(t):
    return np.frombuffer(one(int(t * FPS)), np.uint8).reshape(H, W, 3)


def sheet(names):
    tiles = []
    for name in names:
        init(name)
        dur, shots = S["mod"].DUR, S["shots"]
        for j, (t0, _, _, note) in enumerate(shots):
            t1 = shots[j + 1][0] if j + 1 < len(shots) else dur
            tm = t0 + (t1 - t0) * 0.6
            im = cv2.resize(still(tm), (480, 270), interpolation=cv2.INTER_AREA)
            im = cv2.copyMakeBorder(im, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(20, 12, 8))
            cv2.putText(im, f"{name} {j + 1}  {t0:.1f}-{t1:.1f}s", (8, 291), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1, cv2.LINE_AA)
            tiles.append(im)
    cols = 5
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    (ROOT / "renders").mkdir(exist_ok=True)
    cv2.imwrite(str(ROOT / "renders/qa_contact_sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(len(tiles), "kare")


if __name__ == "__main__":
    if sys.argv[1] == "--sheet":
        sheet(sys.argv[2:] or list(SHOTS))
        sys.exit()
    out = ROOT / "renders/scenes"
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        t0 = time.time()
        n = round(importlib.import_module(name).DUR * FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                               "-pix_fmt", "yuv420p", str(out / f"{name}.mp4")], stdin=subprocess.PIPE)
        with Pool(4, init, (name,)) as pool:
            for fr in pool.imap(one, range(n), chunksize=2):
                ff.stdin.write(fr)
        ff.stdin.close()
        ff.wait()
        print(f"{name}: {n} kare, {time.time() - t0:.0f} sn", flush=True)
