"""Timeline renderer. Each scene is cached as its own clip, so one scene can be redone alone.

  python -m engine.render config/poc.json                 # everything
  python -m engine.render config/poc.json --scene city    # re-render one scene, reassemble
  python -m engine.render config/poc.json --stills 1,7,16 # quick preview frames
"""
import argparse, json, subprocess, sys, time
from pathlib import Path
from PIL import Image
from engine.core import ROOT, Renderer, Text, ease
from scenes.earth import EarthScene
from scenes.city import CityScene

TYPES = {"earth": EarthScene, "city": CityScene}


def frame(cfg, r, scene_objs, text, sc, n):
    t = n / cfg["fps"]
    if sc["id"] not in scene_objs:
        scene_objs[sc["id"]] = TYPES[sc["type"]](r)
    obj = scene_objs[sc["id"]]
    local = t - sc["start"] if sc["type"] == "city" else t
    flash = obj.render(local)
    fade = 1.0
    if "fade_in" in sc:
        fade *= ease(t, sc["start"], sc["start"] + sc["fade_in"])
    if "fade_out" in sc:
        fade *= 1 - ease(t, sc["end"] - sc["fade_out"], sc["end"] - 0.05)
    if sc["id"] == "city":                      # arrive out of the white-out
        flash = 0.55 * (1 - ease(t, sc["start"], sc["start"] + 0.8))
    cut = cfg["scenes"][1]["start"]
    rush = ease(t, cut - 1.25, cut - 0.05) if t < cut else 1 - ease(t, cut, cut + 0.9)
    img = r.post(t, fade, flash, rush)
    for tl in cfg["titles"]:
        text.draw(img, tl["text"], tl["pos"], tl["size"], t, tl["in"], tl["out"],
                  weight=tl.get("weight", "InterDisplay-Bold"), color=tuple(tl.get("color", (245, 238, 228))),
                  track=tl.get("track", 6))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--scene")
    ap.add_argument("--stills")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    W, H, fps = cfg["width"], cfg["height"], cfg["fps"]
    cache = ROOT / "output" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    r, objs, text = Renderer(W, H), {}, Text()

    if a.stills:
        for s in a.stills.split(","):
            t = float(s)
            sc = next(x for x in cfg["scenes"] if x["start"] <= t < x["end"])
            t0 = time.time()
            Image.fromarray(frame(cfg, r, objs, text, sc, round(t * fps))).save(cache / f"still_{s}.png")
            print(s, f"{time.time() - t0:.2f}s")
        return

    for sc in cfg["scenes"]:
        clip = cache / f"{sc['id']}.mp4"
        if a.scene and a.scene != sc["id"] and clip.exists():
            continue
        first, last = round(sc["start"] * fps), round(sc["end"] * fps)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                               "-crf", "15", "-pix_fmt", "yuv420p", str(clip)], stdin=subprocess.PIPE)
        t0 = time.time()
        for n in range(first, last):
            ff.stdin.write(frame(cfg, r, objs, text, sc, n).tobytes())
            if (n - first) % 30 == 0:
                print(f"[{sc['id']}] {n - first}/{last - first}  {time.time() - t0:.0f}s", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit(f"ffmpeg failed for scene {sc['id']}")

    lst = cache / "list.txt"
    lst.write_text("".join(f"file '{cache / (s['id'] + '.mp4')}'\n" for s in cfg["scenes"]))
    audio = ROOT / "output" / "poc_audio.wav"
    out = ROOT / "output" / "world_one_country_poc.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio.exists():
        cmd += ["-i", str(audio), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "16M", "-bufsize", "32M",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    print("done", out)


if __name__ == "__main__":
    main()
