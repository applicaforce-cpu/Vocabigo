"""python tools/thumbnails.py -> renders/thumbnails/{A,B,C}.jpg (1280x720)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, ".")
from engine.core import Renderer
from scenes.globe import Scene

r = Renderer(1280, 720)
s = Scene(r)
SPECS = {
    "A": ({"lon": 15, "lat": 14, "dist": 3.0, "tx": 0.34, "sun_lon": -35, "wind": 1.0}, ["IT", "STOPPED."]),
    "B": ({"lon": -30, "lat": 34, "dist": 2.95, "tx": 0.36, "sun_lon": -55, "flood": 1.0}, ["WHERE IS", "THE SEA?"]),
    "C": ({"lon": 0, "lat": 5, "dist": 3.0, "tx": 0.36, "sun_lon": 105}, ["1 DAY =", "1 YEAR"]),
}
font = ImageFont.truetype("assets/fonts/InterDisplay-Bold.otf", 132)
for name, (p, text) in SPECS.items():
    s.render(2.0, p, 4.0)
    im = Image.fromarray(r.post(2.0))
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    for i, line in enumerate(text):
        d.text((62, 215 + i * 145), line, font=font, fill=255)
    im.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    for i, line in enumerate(text):
        d.text((62, 215 + i * 145), line, font=font, fill=(255, 255, 255) if i == 0 else (255, 180, 70))
    im.save(f"renders/thumbnails/{name}.jpg", quality=93)
