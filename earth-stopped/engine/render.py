"""Timeline renderer.

  python -m engine.render film.json                 render changed shots, assemble with audio, QC
  python -m engine.render film.json --stills 5,22   preview frames into cache/
  python -m engine.render film.json --only s01,s05  render just these shot clips

Each shot is cached as its own clip and re-rendered only when its settings or code change.
Finished videos are versioned and never overwritten.
"""
import argparse, hashlib, importlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine.core import ROOT, Renderer, Text, ease
from engine import burn, qc


def transition(cfg, i):
    return cfg["scenes"][i].get("transition", "cut") if 0 < i < len(cfg["scenes"]) else "cut"


_grade = {}


def grade_direct(img, t, fade, flash):
    """Vignette, fine grain, fade and flash for shots that arrive already tone-mapped."""
    h, w = img.shape[:2]
    if "v" not in _grade:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot(xx / w - 0.5, (yy / h - 0.5) * 0.85)
        _grade["v"] = (1 - 0.35 * np.clip((d - 0.35) / 0.6, 0, 1) ** 1.5)[..., None]
        rng = np.random.default_rng(1)
        _grade["n"] = [rng.normal(0, 2.2, (h, w, 1)).astype(np.float32) for _ in range(5)]
    a = img.astype(np.float32) * _grade["v"] + _grade["n"][int(t * 30) % 5]
    if flash > 0:
        a += np.array([255, 220, 175], np.float32) * flash
    return np.clip(a * fade, 0, 255).astype(np.uint8)


def draw_tag(img, tag, t):
    a = ease(t, tag["in"], tag["in"] + 0.4) * (1 - ease(t, tag["out"] - 0.4, tag["out"]))
    if a <= 0:
        return
    font = _grade.setdefault("font", ImageFont.truetype(str(ROOT / "assets/fonts/Inter-SemiBold.otf"), 19))
    key = "tag" + tag["text"]
    if key not in _grade:
        width = int(font.getlength(tag["text"]) + 2.2 * len(tag["text"])) + 60
        im = Image.new("RGBA", (width, 38), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, width - 1, 37], 6, fill=(3, 6, 14, 165))
        d.rectangle([14, 15, 21, 22], fill=(*tag["color"], 255))
        x = 34
        for ch in tag["text"]:
            d.text((x, 7), ch, font=font, fill=(*tag["color"], 255))
            x += font.getlength(ch) + 2.2
        _grade[key] = np.asarray(im, np.float32)
    layer = _grade[key]
    h, w = layer.shape[:2]
    roi = img[44:44 + h, img.shape[1] - 56 - w:img.shape[1] - 56]
    al = layer[..., 3:4] / 255 * a
    roi[:] = (roi * (1 - al) + layer[..., :3] * al).astype(np.uint8)


def frame(cfg, r, objs, text, i, n):
    sc = cfg["scenes"][i]
    t = n / cfg["fps"]
    if sc["type"] not in objs:
        objs[sc["type"]] = importlib.import_module(f"scenes.{sc['type']}").Scene(r)
    obj = objs[sc["type"]]
    t0 = sc.get("t0", sc["start"])              # a shot cut in two keeps one timeline for its keyframes
    local, dur = t - t0, sc.get("t1", sc["end"]) - t0
    direct = getattr(obj, "direct", False)
    if direct:
        img, flash = obj.frame(local, sc["params"], dur), 0.0
    else:
        flash = obj.render(local, sc["params"], dur)
    fade, rush = 1.0, 0.0
    if "fade_in" in sc:
        fade *= ease(t, sc["start"], sc["start"] + sc["fade_in"])
    if "fade_out" in sc:
        fade *= 1 - ease(t, sc["end"] - sc["fade_out"], sc["end"] - 0.05)
    for kind, at, side in ((transition(cfg, i), sc["start"], "in"), (transition(cfg, i + 1), sc["end"], "out")):
        if kind == "rush":
            k = 1 - ease(t, at, at + 0.7) if side == "in" else ease(t, at - 0.8, at - 0.03)
            rush = max(rush, k)
            flash += 0.20 * (1 - ease(t, at, at + 0.6) if side == "in" else ease(t, at - 0.35, at))
        elif kind == "dip":
            fade *= ease(t, at, at + 0.45) if side == "in" else 1 - ease(t, at - 0.45, at)
    img = grade_direct(img, t, fade, flash) if direct else r.post(t, fade, flash, rush)
    for tag in cfg["tags"]:
        draw_tag(img, tag, t)
    for tl in cfg["titles"]:
        text.draw(img, tl["text"], tl["pos"], tl["size"], t, tl["in"], tl["out"], weight=tl["weight"],
                  color=tuple(tl["color"]), track=tl["track"], breathe=tl["size"] >= 40)
    return img


def cache_key(cfg, i):
    sc = cfg["scenes"][i]
    span = lambda items: [x for x in items if x["in"] < sc["end"] and x["out"] > sc["start"]]
    h = hashlib.sha1(json.dumps([cfg["width"], cfg["height"], cfg["fps"], sc, transition(cfg, i), transition(cfg, i + 1),
                                 span(cfg["titles"]), span(cfg["tags"])], sort_keys=True).encode())
    deps = [ROOT / "scenes" / f"{sc['type']}.py", ROOT / "engine" / "core.py"]
    if sc["type"] in ("map", "globe"):
        deps.append(ROOT / "scenes" / "globe.py")
    for f in deps:
        h.update(f.read_bytes())
    if sc["type"] == "photo":
        h.update((ROOT / sc["params"]["image"]).read_bytes())
    if sc["type"] == "clip":
        h.update(str((ROOT / "renders/frames" / sc["params"]["shot"] / "0000.png").stat().st_mtime_ns).encode())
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
    ap.add_argument("--only")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    W, H, fps = cfg["width"], cfg["height"], cfg["fps"]
    cache = ROOT / "cache"
    cache.mkdir(exist_ok=True)
    r, objs, text = None, {}, Text()

    if a.stills:
        r = Renderer(W, H)
        for s in a.stills.split(","):
            t = float(s)
            i = next(k for k, x in enumerate(cfg["scenes"]) if x["start"] <= t < x["end"])
            Image.fromarray(frame(cfg, r, objs, text, i, round(t * fps))).save(cache / f"still_{s}.png")
            vf = f"setpts=PTS+{t}/TB," + burn.build(cfg)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cache / f"still_{s}.png"), "-vf", vf,
                            "-frames:v", "1", "-q:v", "2", str(cache / f"still_{s}.jpg")], check=True)
            print(s, cfg["scenes"][i]["id"], cfg["scenes"][i]["type"])
        return

    clips, t0 = [], time.time()
    only = set(a.only.split(",")) if a.only else None
    for i, sc in enumerate(cfg["scenes"]):
        if only and sc["id"] not in only:
            continue
        clip = cache / f"{sc['id']}-{cache_key(cfg, i)}.mp4"
        clips.append(clip)
        if clip.exists():
            continue
        r = r or Renderer(W, H)
        part = clip.with_suffix(".part.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "16", "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
        for n in range(round(sc["start"] * fps), round(sc["end"] * fps)):
            ff.stdin.write(frame(cfg, r, objs, text, i, n).tobytes())
        ff.stdin.close()
        if ff.wait():
            sys.exit(f"ffmpeg failed for {sc['id']}")
        part.rename(clip)
        print(f"[{sc['id']} {sc['type']}] {i + 1}/{len(cfg['scenes'])}  {(time.time() - t0) / 60:.1f} min", flush=True)
    if only:
        return

    lst = cache / "film-list.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    (ROOT / "renders").mkdir(exist_ok=True)
    out = next_version(ROOT / "renders", "earth-stopped")
    subprocess.run(["ffmpeg", "-n", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(cache / "film-audio.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac",
                    "-b:a", "256k", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                    "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    "-shortest", "-vf", burn.build(cfg), str(out)], check=True)
    print("done", out)
    qc.report(out, cfg)


if __name__ == "__main__":
    main()
