"""Fill the scene cache with several workers; engine.render then only joins the clips.

python -m tools.prerender projects/<p>/film.json [--only 0-4,21-28] [--workers 3]
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
from engine.core import Renderer, Text
from engine import render as R


def pick(spec, n):
    if not spec:
        return list(range(n))
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def work(cfg, cache, ids):
    W, H, fps = cfg["width"], cfg["height"], cfg["fps"]
    r, objs, text = None, {}, Text()
    for i in ids:
        sc = cfg["scenes"][i]
        clip = cache / f"{sc['id']}-{R.cache_key(cfg, i)}.mp4"
        lock = clip.with_suffix(".lock")
        if clip.exists():
            continue
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            continue
        r = r or Renderer(W, H)
        part, t0 = clip.with_suffix(".part.mp4"), time.time()
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                               "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
        first, last = round(sc["start"] * fps), round(sc["end"] * fps)
        try:
            for n in range(first, last):
                ff.stdin.write(R.frame(cfg, r, objs, text, i, n).tobytes())
            ff.stdin.close()
            if ff.wait():
                raise RuntimeError("ffmpeg failed")
            part.rename(clip)
            print(f"[{sc['id']}] {sc['type']} {last - first} frames, {(time.time() - t0) / (last - first):.2f} s/frame", flush=True)
        except Exception as e:
            print(f"[{sc['id']}] FAILED: {e!r}", flush=True)
        finally:
            lock.unlink(missing_ok=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("--only"); ap.add_argument("--workers", type=int, default=3); ap.add_argument("--child", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    cache = Path(a.config).resolve().parent / "cache"
    ids = pick(a.only, len(cfg["scenes"]))
    if a.child:
        work(cfg, cache, ids)
    else:
        for lock in cache.glob("*.lock"):
            lock.unlink()
        ps = [subprocess.Popen([sys.executable, "-m", "tools.prerender", a.config, "--child", "--only", ",".join(map(str, ids))]) for _ in range(a.workers)]
        sys.exit(max(p.wait() for p in ps))
