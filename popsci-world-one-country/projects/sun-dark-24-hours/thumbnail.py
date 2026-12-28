"""Thumbnail 1280x720: the dark Sun over a city without daylight."""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine.core import ROOT, Renderer
from scenes.sun import Scene as Sun
from scenes.footage import Scene as Footage

HERE = Path(__file__).parent
r = Renderer(1920, 1080)
s, f = Sun(r), Footage(r)
f.render(1.0, dict(clip="7101175", start=5.0, light=0.0, dim=1.35, push=[1.0, 1.0]), 10)
city = np.asarray(Image.fromarray(r.post(1.0)), float)
s.render(5.2, dict(cam=[[0, 0.175, 0.64, 0.285, 0], [1, 0.175, 0.64, 0.285, 0]], view="white", spot_at=[0, 6.5], glare=2.0), 10)
sky = np.asarray(Image.fromarray(r.post(1.0)), float)
sky *= np.clip((0.47 - np.linspace(0, 1, 1080)) / 0.03, 0, 1)[:, None, None]
D = 235                                                     # push the skyline down, extend the sky above it
k = np.ones(161) / 161
top = np.stack([np.convolve(np.pad(city[20:34, :, c].mean(0), 80, "edge"), k, "valid") for c in range(3)], 1)[None]
img = np.concatenate([np.repeat(top, D + 20, 0), city[20:1080 - D]], 0)
y = np.linspace(0, 1, 1080)[:, None, None]
img = img * (0.25 + 1.0 * np.clip((y - 0.05) / 0.5, 0, 1)) * np.array([0.95, 1.0, 1.22])
img = 255 - (255 - np.clip(img, 0, 255)) * (255 - np.clip(sky * 1.25, 0, 255)) / 255
im = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).resize((1280, 720), Image.LANCZOS)
d = ImageDraw.Draw(im)
font = next((ROOT / "assets/fonts").glob("*InterDisplay-B*"))
big, small = ImageFont.truetype(str(font), 150), ImageFont.truetype(str(font), 74)
for t, xy, ft, c in (("NO SUN", (56, 64), big, (250, 246, 238)), ("FOR 24 HOURS", (62, 222), small, (255, 171, 72))):
    for o in range(9, 0, -1):
        d.text((xy[0] + o, xy[1] + o), t, font=ft, fill=(0, 0, 0))
    d.text(xy, t, font=ft, fill=c)
im.save(HERE / "thumbnail.jpg", quality=93)
