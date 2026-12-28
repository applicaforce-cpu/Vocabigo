"""Twelve thousand points that reorganise themselves: armies, crowds, factions, words."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine.core import ROOT, ease
from engine.stage import Stage, camera, keys

N = 12000
PALETTE = {"amber": (1.0, 0.55, 0.18), "blue": (0.25, 0.55, 1.0), "teal": (0.15, 0.85, 0.78), "red": (1.0, 0.13, 0.05),
           "white": (0.95, 0.92, 0.85), "slate": (0.55, 0.68, 1.00)}


def from_mask(img, rng, width, height, y0):
    ys, xs = np.nonzero(np.array(img) > 127)
    i = rng.choice(len(xs), N)
    W, H = img.size
    x = (xs[i] + rng.random(N) - W / 2) / W * width
    y = y0 + (H / 2 - ys[i] + rng.random(N)) / H * height
    return np.column_stack([x, y, rng.normal(0, 0.08, N)])


def shape(name, rng):
    n = N
    if name == "scatter":
        return rng.uniform((-18, -1, -10), (18, 11, 8), (n, 3))
    if name == "formation":                      # blocks of ranks
        i = np.arange(n)
        block, k = i % 6, i // 6
        bx = (block % 3 - 1) * 9.5
        bz = (block // 3) * -8.0 + 3
        return np.column_stack([bx + (k % 50 - 25) * 0.16, np.zeros(n), bz - (k // 50) * 0.16])
    if name == "crowd":
        r = np.sqrt(rng.random(n))
        a = rng.random(n) * 2 * np.pi
        return np.column_stack([np.cos(a) * r * 16, np.zeros(n), np.sin(a) * r * 9 - 2])
    if name in ("two_sides", "clash"):
        side = np.where(rng.random(n) < 0.5, -1.0, 1.0)
        gap = 7.5 if name == "two_sides" else 1.2
        r = np.sqrt(rng.random(n)) * 5.5
        a = rng.random(n) * 2 * np.pi
        return np.column_stack([side * gap + np.cos(a) * r, rng.random(n) * (0.2 if name == "two_sides" else 2.5),
                                np.sin(a) * r - 2])
    if name == "enclosed":                       # one crowd ringed in
        m = n // 4
        a = rng.random(n) * 2 * np.pi
        r = np.where(np.arange(n) < m, np.sqrt(rng.random(n)) * 3.2, 7.5 + rng.random(n) * 1.3)
        return np.column_stack([np.cos(a) * r, np.zeros(n), np.sin(a) * r - 1])
    if name == "queue":
        s = np.arange(n) / n
        x = -16 + 32 * ((s * 6) % 1)
        row = (s * 6).astype(int)
        return np.column_stack([x + rng.normal(0, 0.06, n), np.zeros(n), -row * 2.2 + 4 + rng.normal(0, 0.12, n)])
    img = Image.new("L", (900, 420), 0)
    d = ImageDraw.Draw(img)
    if name.startswith("text:"):
        text = name[5:]
        size = 330
        font = ImageFont.truetype(str(ROOT / "assets/fonts/InterDisplay-Bold.otf"), size)
        while font.getlength(text) > 860:
            size -= 10
            font = ImageFont.truetype(str(ROOT / "assets/fonts/InterDisplay-Bold.otf"), size)
        d.text((450, 210), text, font=font, fill=255, anchor="mm")
    elif name == "hospital":
        d.rectangle((375, 40, 525, 380), fill=255)
        d.rectangle((280, 135, 620, 285), fill=255)
    elif name == "school":
        d.polygon([(200, 170), (450, 40), (700, 170)], fill=255)
        for x in range(230, 700, 105):
            d.rectangle((x, 190, x + 45, 340), fill=255)
        d.rectangle((200, 350, 700, 390), fill=255)
    elif name == "scales":
        d.rectangle((440, 60, 460, 370), fill=255); d.rectangle((300, 370, 600, 395), fill=255)
        d.rectangle((200, 80, 700, 100), fill=255)
        for cx in (215, 685):
            d.line((cx, 90, cx - 90, 250), fill=255, width=8); d.line((cx, 90, cx + 90, 250), fill=255, width=8)
            d.pieslice((cx - 90, 180, cx + 90, 320), 0, 180, fill=255)
    elif name == "ballot":
        d.rectangle((270, 200, 630, 390), outline=255, width=22)
        d.polygon([(380, 30), (540, 70), (500, 230), (340, 190)], fill=255)
    return from_mask(img, rng, 19.0, 8.9, 4.2)


class Scene:
    def __init__(self, r):
        self.stage = Stage(r)
        self.aspect = r.w / r.h
        rng = np.random.default_rng(9)
        self.delay = rng.random(N)
        self.phase = rng.random(N) * 6.28
        self.cache = {}

    def shape(self, name):
        if name not in self.cache:
            self.cache[name] = shape(name, np.random.default_rng(sum(map(ord, name))))
        return self.cache[name]

    def state(self, step):
        pos = self.shape(step[1])
        col = step[2]
        if col == "split":
            rgb = np.where(pos[:, :1] < 0, PALETTE["blue"], PALETTE["red"])
        elif col == "ring":
            rgb = np.where(np.arange(N)[:, None] < N // 4, PALETTE["amber"], PALETTE["red"])
        else:
            rgb = np.tile(PALETTE[col], (N, 1))
        return pos, rgb

    def render(self, t, p, dur):
        u = t / dur
        steps = p["steps"]                       # [[u, shape, colour], ...]
        i = max(k for k, s in enumerate(steps) if s[0] <= u or k == 0)
        pos, rgb = self.state(steps[i])
        if i + 1 < len(steps):
            span = min(p.get("morph_time", 2.2) / dur, (steps[i + 1][0] - steps[i][0]) * 0.8)
            a = steps[i + 1][0] - span
            k = np.clip((u - a) / span * 1.6 - self.delay * 0.6, 0, 1)
            k = (k * k * (3 - 2 * k))[:, None]
            p2, c2 = self.state(steps[i + 1])
            pos = pos * (1 - k) + p2 * k
            pos[:, 1] += np.sin(np.pi * k[:, 0]) * 1.6 * (self.delay - 0.3)
            rgb = rgb * (1 - k) + c2 * k
        pos = pos + np.column_stack([np.sin(t * 1.3 + self.phase), np.sin(t * 1.7 + self.phase * 2),
                                     np.cos(t * 1.1 + self.phase)]) * p.get("jitter", 0.04)
        ex, ey, ez, ty = keys(p.get("cam", [[0, -6, 8, 19, 2.5], [1, 5, 5.5, 17, 2.5]]), u)
        cam = camera((ex, ey, ez), (0, ty, -1), 46, self.aspect)
        self.stage.begin(t, glow=tuple(p.get("glow", (0.030, 0.016, 0.014))), horizon=0.45)
        # floor grid gives the camera move depth
        g = np.arange(-30, 31, 3.0)
        a_ = np.concatenate([np.column_stack([g, np.full(len(g), -0.05), np.full(len(g), -30.0)]),
                             np.column_stack([np.full(len(g), -30.0), np.full(len(g), -0.05), g])])
        b_ = np.concatenate([np.column_stack([g, np.full(len(g), -0.05), np.full(len(g), 30.0)]),
                             np.column_stack([np.full(len(g), 30.0), np.full(len(g), -0.05), g])])
        self.stage.lines(cam, a_, b_, (0.12, 0.22, 0.55, 0.16), 1.2)
        alpha = 0.55 + 0.25 * np.sin(t * 2.0 + self.phase * 3)
        self.stage.points(cam, pos, np.column_stack([rgb, alpha]), 0.095)
        refl = pos * (1, -1, 1)
        self.stage.points(cam, refl[::2], np.column_stack([rgb, alpha * 0.12 * np.clip(1 - pos[:, 1] / 2.5, 0, 1)])[::2], 0.16)
        return 0.0
