"""Timeline renderer for any documentary project.

  python -m engine.render projects/<slug>/poc.json               # render changed scenes, assemble, QC
  python -m engine.render ... --stills 1,7,16                    # quick preview frames
  python -m engine.render ... --force                            # ignore the scene cache

A scene type `foo` is the module scenes/foo.py exposing `Scene(renderer)` with `render(t) -> flash`
(t = seconds since the scene started). Each scene is cached as its own clip and is rendered again only
when its settings, titles or code change. Finished videos are versioned and never overwritten.
"""
import argparse, hashlib, importlib, json, subprocess, sys, time
from pathlib import Path
from PIL import Image
from engine.core import ROOT, Renderer, Text, ease
from engine import qc, widgets


def load(path):
    cfg = json.loads(Path(path).read_text())
    errors, prev_end = [], 0.0
    for sc in cfg["scenes"]:
        if abs(sc["start"] - prev_end) > 1e-6:
            errors.append(f"scene '{sc['id']}' starts at {sc['start']} but the previous one ends at {prev_end}")
        if not (ROOT / "scenes" / f"{sc['type']}.py").exists():
            errors.append(f"unknown scene type '{sc['type']}'")
        prev_end = sc["end"]
    if abs(prev_end - cfg["duration"]) > 1e-6:
        errors.append(f"scenes end at {prev_end}, duration says {cfg['duration']}")
    for t in cfg["titles"]:
        if not 0 <= t["in"] < t["out"] <= cfg["duration"]:
            errors.append(f"title '{t['text']}' is outside the timeline")
    if errors:
        sys.exit("config errors:\n  " + "\n  ".join(errors))
    return cfg


def transition(cfg, i):
    """Transition INTO scene i (between i-1 and i)."""
    return cfg["scenes"][i].get("transition", "cut") if 0 < i < len(cfg["scenes"]) else "cut"


def frame(cfg, r, objs, text, i, n):
    sc = cfg["scenes"][i]
    t = n / cfg["fps"]
    if sc["type"] not in objs:           # one instance per type: textures and meshes are reused
        objs[sc["type"]] = importlib.import_module(f"scenes.{sc['type']}").Scene(r)
    flash = objs[sc["type"]].render(n / cfg["fps"] - sc["start"], sc.get("params", {}), sc["end"] - sc["start"])
    fade, rush = 1.0, 0.0
    if "fade_in" in sc:
        fade *= ease(t, sc["start"], sc["start"] + sc["fade_in"])
    if "fade_out" in sc:
        fade *= 1 - ease(t, sc["end"] - sc["fade_out"], sc["end"] - 0.05)
    for kind, at, side in ((transition(cfg, i), sc["start"], "in"), (transition(cfg, i + 1), sc["end"], "out")):
        if kind == "rush":                       # speed blur through a warm haze
            k = 1 - ease(t, at, at + 0.9) if side == "in" else ease(t, at - 1.25, at - 0.05)
            rush = max(rush, k)
            flash += 0.28 * (1 - ease(t, at, at + 0.8) if side == "in" else ease(t, at - 0.45, at))
        elif kind == "dip":                      # dip through black
            fade *= ease(t, at, at + 0.5) if side == "in" else 1 - ease(t, at - 0.5, at)
    img = r.post(t, fade, flash, rush)
    for w in cfg.get("overlays", []):
        widgets.draw(text, img, w, t)
    for tl in cfg["titles"]:
        text.draw(img, tl["text"], tl["pos"], tl["size"], t, tl["in"], tl["out"],
                  weight=tl.get("weight", "InterDisplay-Bold"), color=tuple(tl.get("color", (245, 238, 228))),
                  track=tl.get("track", 6))
    return img


def sc_label(cfg, i):
    return f"{cfg['scenes'][i]['id']}({cfg['scenes'][i]['type']})"


def cache_key(cfg, i):
    sc = cfg["scenes"][i]
    h = hashlib.sha1(json.dumps([cfg["width"], cfg["height"], cfg["fps"], sc, transition(cfg, i), transition(cfg, i + 1),
                                 [w for w in cfg.get("overlays", []) if w["in"] < sc["end"] and w["out"] > sc["start"]],
                                 [t for t in cfg["titles"] if t["in"] < sc["end"] and t["out"] > sc["start"]]],
                                sort_keys=True).encode())
    for f in (ROOT / "scenes" / f"{sc['type']}.py", ROOT / "engine" / "core.py", ROOT / "engine" / "render.py",
              ROOT / "engine" / "widgets.py", ROOT / "engine" / "stage.py"):
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def next_version(folder, stem):
    n = 1
    while (folder / f"{stem}-v{n}.mp4").exists():
        n += 1
    return folder / f"{stem}-v{n}.mp4"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--stills")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = load(a.config)
    project = Path(a.config).resolve().parent
    stem = Path(a.config).stem
    W, H, fps = cfg["width"], cfg["height"], cfg["fps"]
    cache = project / "cache"
    cache.mkdir(exist_ok=True)
    r, objs, text = None, {}, Text()

    if a.stills:
        r = Renderer(W, H)
        for s in a.stills.split(","):
            t = float(s)
            i = next(k for k, x in enumerate(cfg["scenes"]) if x["start"] <= t < x["end"])
            t0 = time.time()
            Image.fromarray(frame(cfg, r, objs, text, i, round(t * fps))).save(cache / f"still_{s}.png")
            print(s, sc_label(cfg, i), f"{time.time() - t0:.2f}s")
        return

    clips = []
    total, done, t_start = round(cfg["duration"] * fps), 0, time.time()
    for i, sc in enumerate(cfg["scenes"]):
        clip = cache / f"{sc['id']}-{cache_key(cfg, i)}.mp4"
        clips.append(clip)
        first, last = round(sc["start"] * fps), round(sc["end"] * fps)
        if clip.exists() and not a.force:
            print(f"[{sc['id']}] unchanged, using cache")
            done += last - first
            continue
        r = r or Renderer(W, H)
        part = clip.with_suffix(".part.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "15", "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
        t0 = time.time()
        for n in range(first, last):
            ff.stdin.write(frame(cfg, r, objs, text, i, n).tobytes())
            done += 1
            if (n - first) % 30 == 0:
                rate = (n - first + 1) / max(time.time() - t0, 1e-6)
                print(f"[{sc['id']}] {n - first}/{last - first}  total {100 * done // total}%  "
                      f"~{(total - done) / rate / 60:.0f} min left", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit(f"ffmpeg failed for scene {sc['id']}")
        part.rename(clip)

    lst = cache / f"{stem}-list.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    audio = cache / f"{stem}-audio.wav"
    (project / "videos").mkdir(exist_ok=True)
    out = next_version(project / "videos", stem)
    cmd = ["ffmpeg", "-n", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio.exists():
        cmd += ["-i", str(audio), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "16M", "-bufsize", "32M",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    print("done", out, f"({(time.time() - t_start) / 60:.1f} min)")
    qc.report(out, cfg)


if __name__ == "__main__":
    main()
