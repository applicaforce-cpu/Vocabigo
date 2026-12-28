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


DEFAULTS = {"lon": 0, "lat": 15, "dist": 3.2, "fov": 34, "tx": 0, "ty": 0, "roll": 0, "spin": 0, "cloud": 0, "sun_lon": -40,
            "sun_lat": 12, "flood": 0, "bulge": 0, "wind": 0, "flow": 0, "bands": 0, "path": 0, "path_draw": 1, "moon": 0,
            "moon_lon": 60, "green": 0, "westcoast": 0, "heat": 0, "refcircle": 0, "calm": 0, "zoom": 1.0, "tilt": 30,
            "panx": 0, "pany": 0, "day": 0.1, "pan": 0}
ANGLES = ("lon", "spin", "cloud", "sun_lon")
GLIDE, MIX = 2.4, 0.9          # seconds: camera flight between two views of the same thing / cross-dissolve


def value(params, key, u):
    from scenes.globe import val
    return val(params, key, u, DEFAULTS[key])


def progress(sc, t):
    t0 = sc.get("t0", sc["start"])
    return min(max((t - t0) / (sc.get("t1", sc["end"]) - t0), 0.0), 1.0)


def joins(cfg, i):
    """How shot i arrives: "glide" (one continuous camera), "mix" (dissolve) or None (first shot)."""
    if not 0 < i < len(cfg["scenes"]):
        return None
    a, b = cfg["scenes"][i - 1], cfg["scenes"][i]
    if a["type"] != b["type"]:
        return "mix"
    at, pa, pb = b["start"], a["params"], b["params"]
    diff = lambda k: abs((value(pb, k, progress(b, at)) - value(pa, k, progress(a, at)) + 180) % 360 - 180)
    if a["type"] == "globe":
        return "glide" if diff("lon") <= 85 and diff("sun_lon") <= 70 else "mix"
    if a["type"] == "map":
        return "glide"
    if a["type"] == "photo":
        return "glide" if pa["image"] == pb["image"] else "mix"
    return "mix"


def glide_params(cfg, i, t):
    a, b = cfg["scenes"][i - 1], cfg["scenes"][i]
    k = ease(t, b["start"], b["start"] + GLIDE)
    pa, pb = a["params"], b["params"]
    out = dict(pb)
    if b["type"] == "photo":
        for key, d in (("zoom", 1.07), ("push", 0.10), ("pan", 0.045)):
            out[key] = pa.get(key, d) * (1 - k) + pb.get(key, d) * k
        ca, cb = pa.get("centre", (0, 0)), pb.get("centre", (0, 0))
        out["centre"] = (ca[0] * (1 - k) + cb[0] * k, ca[1] * (1 - k) + cb[1] * k)
        return out
    for key in DEFAULTS:
        if key in pa or key in pb:
            x, y = value(pa, key, progress(a, t)), value(pb, key, progress(b, t))
            if key in ANGLES:
                y = x + (y - x + 180) % 360 - 180
            out[key] = x * (1 - k) + y * k
    return out


def shot_image(cfg, r, objs, i, t):
    """One shot's own picture at film time t (no captions)."""
    sc = cfg["scenes"][i]
    if sc["type"] not in objs:
        objs[sc["type"]] = importlib.import_module(f"scenes.{sc['type']}").Scene(r)
    obj = objs[sc["type"]]
    t0 = sc.get("t0", sc["start"])              # a shot cut in two keeps one timeline for its keyframes
    local, dur = t - t0, sc.get("t1", sc["end"]) - t0
    params = sc["params"]
    if joins(cfg, i) == "glide" and sc["start"] <= t < sc["start"] + GLIDE:
        params = glide_params(cfg, i, t)
    direct = getattr(obj, "direct", False)
    img, flash = (obj.frame(local, params, dur), 0.0) if direct else (None, obj.render(local, params, dur))
    fade = 1.0
    if "fade_in" in sc:
        fade *= ease(t, sc["start"], sc["start"] + sc["fade_in"])
    if "fade_out" in sc:
        fade *= 1 - ease(t, sc["end"] - sc["fade_out"], sc["end"] - 0.05)
    return grade_direct(img, t, fade, flash) if direct else r.post(t, fade, flash, 0.0)


def frame(cfg, r, objs, text, i, n):
    t = n / cfg["fps"]
    img = None
    for edge, other in ((i, i - 1), (i + 1, i + 1)):           # incoming edge, outgoing edge
        if joins(cfg, edge) == "mix" and abs(t - cfg["scenes"][edge]["start"]) < MIX / 2:
            a, b = shot_image(cfg, r, objs, edge - 1, t), shot_image(cfg, r, objs, edge, t)
            k = ease(t, cfg["scenes"][edge]["start"] - MIX / 2, cfg["scenes"][edge]["start"] + MIX / 2)
            img = (a.astype(np.float32) * (1 - k) + b.astype(np.float32) * k + 0.5).astype(np.uint8)
            break
    if img is None:
        img = shot_image(cfg, r, objs, i, t)
    for tag in cfg["tags"]:
        draw_tag(img, tag, t)
    for tl in cfg["titles"]:
        text.draw(img, tl["text"], tl["pos"], tl["size"], t, tl["in"], tl["out"], weight=tl["weight"],
                  color=tuple(tl["color"]), track=tl["track"], breathe=tl["size"] >= 40)
    return img


def cache_key(cfg, i):
    sc = cfg["scenes"][i]
    span = lambda items: [x for x in items if x["in"] < sc["end"] and x["out"] > sc["start"]]
    near = cfg["scenes"][max(i - 1, 0):i + 2]          # dissolves and glides use the neighbouring shots too
    h = hashlib.sha1(json.dumps([cfg["width"], cfg["height"], cfg["fps"], sc, near, span(cfg["titles"]), span(cfg["tags"])],
                                sort_keys=True).encode())
    deps = {ROOT / "engine" / "core.py", ROOT / "scenes" / "globe.py"} | {ROOT / "scenes" / f"{x['type']}.py" for x in near}
    for f in sorted(deps):
        h.update(f.read_bytes())
    for x in near:
        if x["type"] == "photo":
            h.update((ROOT / x["params"]["image"]).read_bytes())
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
    ap.add_argument("--sample", help="a-b,c-d seconds: a short preview video with sound")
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

    if a.sample:
        r = Renderer(W, H)
        vf = burn.build(cfg)
        parts = []
        for k, span in enumerate(a.sample.split(",")):
            x, y = map(float, span.split("-"))
            out = cache / f"sample{k}.mp4"
            parts.append(out)
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(fps), "-i", "-", "-ss", str(x), "-t", str(y - x), "-i", str(cache / "film-audio.wav"),
                                   "-vf", f"setpts=PTS+{x}/TB,{vf},setpts=PTS-STARTPTS,scale=1280:720", "-c:v", "libx264",
                                   "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                                   "-shortest", str(out)], stdin=subprocess.PIPE)
            for n in range(round(x * fps), round(y * fps)):
                t = n / fps
                i = next(j for j, s in enumerate(cfg["scenes"]) if s["start"] <= t < s["end"])
                ff.stdin.write(frame(cfg, r, objs, text, i, n).tobytes())
            ff.stdin.close()
            ff.wait()
        lst = cache / "sample-list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(cache / "sample.mp4")], check=True)
        print("sample", cache / "sample.mp4")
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
