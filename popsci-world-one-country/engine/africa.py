"""Africa as many countries: one colour per country (neighbours differ), shared by the map and the chamber."""
import json
import numpy as np
from PIL import Image, ImageDraw
from engine.core import ROOT

SHADES = np.array([(0.10, 0.85, 0.72), (0.45, 0.90, 0.30), (0.10, 0.55, 0.62), (0.70, 1.00, 0.75), (0.05, 0.62, 0.34),
                   (0.30, 0.78, 1.00)])
W, H = 2048, 1024


def load():
    """countries (west to east) with rings, colour and population, plus a W x H raster of their numbers (0 = not Africa)."""
    cs = [c for c in json.loads((ROOT / "assets/geo/admin.json").read_text()) if c["continent"] == "Africa"]
    cs.sort(key=lambda c: np.mean(max(c["rings"], key=len), axis=0)[0])
    im = Image.new("I", (W, H), 0)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cs, 1):
        for ring in c["rings"]:
            d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in ring], fill=i)
    ids = np.array(im)
    near = [set() for _ in range(len(cs) + 1)]
    for dy, dx in ((0, 2), (2, 0), (2, 2), (2, -2)):
        other = np.roll(ids, (dy, dx), (0, 1))
        m = (ids > 0) & (other > 0) & (ids != other)
        for a, b in set(zip(ids[m].tolist(), other[m].tolist())):
            near[a].add(b)
            near[b].add(a)
    pick = {}
    for i in sorted(range(1, len(cs) + 1), key=lambda i: -len(near[i])):
        used = [pick[j] for j in near[i] if j in pick]
        pick[i] = min(range(len(SHADES)), key=lambda k: (used.count(k), (k - i) % len(SHADES)))
    for i, c in enumerate(cs, 1):
        c["col"] = SHADES[pick[i]]
    return cs, ids


def seats(n=186):
    """Colour of each of Africa's n seats, country by country (largest remainder on population)."""
    cs, _ = load()
    share = np.array([c["pop"] for c in cs], float)
    share *= n / share.sum()
    k = np.floor(share).astype(int)
    k[np.argsort(k - share)[: n - k.sum()]] += 1
    return np.concatenate([np.tile(c["col"], (m, 1)) for c, m in zip(cs, k)])
