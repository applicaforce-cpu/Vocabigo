#!/usr/bin/env python3
"""Uygulamaya gömülü yapboz görsellerini (WebP, 3:4) prosedürel olarak üretir.
Kullanım: python3 tools/make_images.py   (puzzle-app/ klasöründen)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 1600
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'img')

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(top, bot, h=H, w=W):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, float)[None, None, :]; b = np.array(bot, float)[None, None, :]
    return np.repeat(a + (b - a) * t, w, axis=1)

def noise(seed, h=H, w=W, octaves=6, base=4, persist=0.55):
    rs = np.random.RandomState(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = rs.rand(n + 1, int(n * w / h) + 2).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, float) / 255 * amp; tot += amp; amp *= persist
    return out / tot

def to_img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def save(img, cat, i):
    d = os.path.join(OUT, cat); os.makedirs(d, exist_ok=True)
    img = img.convert('RGB')
    img.save(os.path.join(d, f'{i}.webp'), quality=80, method=6)
    img.resize((300, 400), Image.LANCZOS).save(os.path.join(d, f't{i}.webp'), quality=78, method=6)

# ---------------- Manzaralar ----------------
def mountains(draw_layer, base_y, amp, seed, color, rough=0.5):
    rs = random.Random(seed); pts = []; y = base_y
    n = 40
    ph = [rs.uniform(0, 6.28) for _ in range(5)]
    for i in range(n + 1):
        x = W * i / n
        v = sum(math.sin(x / W * (2 + k * 2.3) * 3.14 + ph[k]) / (1 + k * 1.1) for k in range(5))
        pts.append((x, base_y - amp * (0.5 + 0.5 * v / 1.8)))
    draw_layer.polygon(pts + [(W, H), (0, H)], fill=color)

def landscape(i, sky_top, sky_bot, sun, sun_xy, ranges, water, stars=False, sun_r=130):
    a = vgrad(hexc(sky_top), hexc(sky_bot), h=int(H * 0.62))
    pad = np.repeat(vgrad(hexc(sky_bot), hexc(sky_bot), h=H - a.shape[0]), 1, axis=0)
    img = to_img(np.concatenate([a, pad], axis=0))
    if stars:
        d = ImageDraw.Draw(img); rs = random.Random(i)
        for _ in range(260):
            x, y = rs.randint(0, W), rs.randint(0, int(H * .5)); r = rs.choice([1, 1, 2, 3])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
    glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    sx, sy = sun_xy
    for r, k in ((sun_r * 4, .18), (sun_r * 2.4, .3), (sun_r * 1.5, .5)):
        gd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=tuple(int(c * k) for c in hexc(sun)))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.fromarray(np.clip(np.asarray(img, float) + np.asarray(glow, float), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.ellipse([sx - sun_r, sy - sun_r, sx + sun_r, sy + sun_r], fill=hexc(sun))
    for j, (base, amp, col) in enumerate(ranges):
        mountains(d, base, amp, i * 10 + j, hexc(col))
    # su / yansıma
    wy = int(H * 0.72)
    wa = np.asarray(img, float)
    refl = wa[:wy][::-1][:H - wy]
    refl = np.concatenate([refl, np.repeat(refl[-1:], H - wy - refl.shape[0], axis=0)]) if refl.shape[0] < H - wy else refl
    tint = np.array(hexc(water), float)
    wa[wy:] = refl * 0.55 + tint * 0.45
    ripple = noise(i + 7, h=H - wy, w=W, octaves=3, base=24)
    wa[wy:] += (ripple[..., None] - .5) * 40
    img = Image.fromarray(np.clip(wa, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img); rs = random.Random(i + 99)
    for _ in range(70):
        x = rs.randint(0, W); y = rs.randint(wy + 10, H); l = rs.randint(40, 160)
        d.line([x, y, x + l, y], fill=hexc(sun) if rs.random() < .4 else (255, 255, 255), width=2)
    # ön plan ağaç siluetleri
    for k in range(14):
        x = rs.randint(-40, W + 40); h = rs.randint(160, 340); base = H + 20
        d.polygon([(x, base - h), (x - 40 - h // 6, base), (x + 40 + h // 6, base)], fill=hexc(ranges[-1][2]))
    return img

LANDS = [
    ('#ff9a5a', '#ffd9a0', '#fff1c1', (850, 740), [(930, 330, '#c8667a'), (1010, 300, '#8e4a72'), (1110, 280, '#4d2f5c')], '#d98a6a', False),
    ('#0b1d4a', '#2a4f9c', '#f3f0c8', (330, 560), [(1000, 320, '#1d3a73'), (1080, 300, '#122852'), (1150, 260, '#0a1733')], '#173a6e', True),
    ('#5ec0ff', '#d6f1ff', '#fff6b0', (900, 330), [(940, 340, '#6fa8c8'), (1030, 300, '#3f8f6a'), (1120, 250, '#1f5a3e')], '#3f9bbf', False),
    ('#2b1055', '#d9548f', '#ffe08a', (620, 880), [(1020, 280, '#8a2f6e'), (1100, 250, '#4b1a5c'), (1180, 220, '#220b3a')], '#5a2670', True),
]

# ---------------- Uzay ----------------
def nebula(seed, palette, planet=None, ring=False):
    n1 = noise(seed, octaves=7, base=3); n2 = noise(seed + 1, octaves=6, base=4); n3 = noise(seed + 2, octaves=5, base=5)
    cols = [np.array(hexc(c), float) for c in palette]
    img = np.zeros((H, W, 3)); 
    for n, c, p in ((n1, cols[0], 2.2), (n2, cols[1], 2.6), (n3, cols[2], 3.0)):
        m = np.clip((n - .35) * 2.4, 0, 1) ** p
        img += m[..., None] * c[None, None, :]
    img = img * 1.1 + np.array(hexc('#04030c'), float)
    im = to_img(img); d = ImageDraw.Draw(im); rs = random.Random(seed)
    for _ in range(700):
        x, y = rs.randint(0, W), rs.randint(0, H); r = rs.choice([1, 1, 1, 2, 2, 3]); c = rs.choice([(255, 255, 255), (255, 235, 200), (200, 220, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    if planet:
        cx, cy, R, c1, c2 = planet
        pl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
        if ring:
            pd.ellipse([cx - R * 1.9, cy - R * .38, cx + R * 1.9, cy + R * .38], outline=hexc('#e9d9b8'), width=int(R * .12))
        yy, xx = np.mgrid[0:H, 0:W]
        dist = np.hypot(xx - cx, yy - cy) / R
        mask = dist < 1
        lx, ly = (xx - (cx - R * .4)) / R, (yy - (cy - R * .4)) / R
        light = np.clip(1 - np.hypot(lx, ly) / 1.5, 0, 1)
        bands = (np.sin((yy - cy) / R * 9 + noise(seed + 5, octaves=4, base=6) * 5) * .5 + .5)
        base = np.array(hexc(c1), float)[None, None] * (1 - bands[..., None]) + np.array(hexc(c2), float)[None, None] * bands[..., None]
        arr = np.zeros((H, W, 4)); arr[..., :3] = base * (0.25 + 0.95 * light[..., None]); arr[..., 3] = mask * 255
        pim = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
        hd.ellipse([cx - R * 1.12, cy - R * 1.12, cx + R * 1.12, cy + R * 1.12], fill=hexc(c1) + (90,))
        halo = halo.filter(ImageFilter.GaussianBlur(26))
        im = Image.alpha_composite(im.convert('RGBA'), halo)
        im = Image.alpha_composite(im, pim)
        if ring:
            front = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(front)
            fd.arc([cx - R * 1.9, cy - R * .38, cx + R * 1.9, cy + R * .38], 0, 180, fill=hexc('#e9d9b8'), width=int(R * .12))
            im = Image.alpha_composite(im, front)
        im = im.convert('RGB')
    return im

SPACE = [
    (['#ff4fa3', '#6a3cff', '#18d0ff'], (820, 430, 210, '#ffb870', '#c4572d'), False),
    (['#12e6b0', '#2b5cff', '#a23cff'], (330, 1120, 260, '#9fd8ff', '#3b6fd1'), True),
    (['#ff7a2f', '#d8213f', '#4a1b8f'], (880, 1180, 170, '#e8e0d6', '#7a6e66'), False),
    (['#3cff9b', '#00a3ff', '#ff3cf0'], (360, 520, 150, '#ffd27a', '#e0572a'), True),
]

# ---------------- Desenler (kaleydoskop / mandala) ----------------
def mandala(seed, palette, petals=12):
    rs = random.Random(seed); cols = [hexc(c) for c in palette]
    S = 2 * W
    im = Image.new('RGB', (W, H), cols[0]); d = ImageDraw.Draw(im, 'RGBA')
    bg = vgrad(lerp(cols[0], (0, 0, 0), .55), cols[0], h=H); im = to_img(bg); d = ImageDraw.Draw(im, 'RGBA')
    cx, cy = W / 2, H / 2
    for ring_i in range(9, 0, -1):
        R = ring_i * 95
        n = petals + (ring_i % 3) * 4
        col = cols[ring_i % len(cols)]
        for k in range(n):
            a = 2 * math.pi * k / n + ring_i * .21
            px, py = cx + math.cos(a) * R * .72, cy + math.sin(a) * R * .72
            w, h = R * .34, R * .42
            pts = []
            for t in range(0, 360, 12):
                tt = math.radians(t)
                x0, y0 = math.cos(tt) * w, math.sin(tt) * h * (1 + .35 * math.cos(tt))
                pts.append((px + x0 * math.cos(a) - y0 * math.sin(a), py + x0 * math.sin(a) + y0 * math.cos(a)))
            d.polygon(pts, fill=col + (205,), outline=lerp(col, (255, 255, 255), .55))
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=lerp(col, (255, 255, 255), .75) + (255,))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=lerp(col, (255, 255, 255), .5) + (255,), width=3)
    d.ellipse([cx - 55, cy - 55, cx + 55, cy + 55], fill=cols[-1] + (255,), outline=(255, 255, 255, 255), width=5)
    return im

def kaleido(seed, palette):
    rs = random.Random(seed); cols = [hexc(c) for c in palette]
    tri = Image.new('RGB', (W, W), cols[0]); d = ImageDraw.Draw(tri, 'RGBA')
    for _ in range(90):
        x, y = rs.randint(0, W), rs.randint(0, W); r = rs.randint(30, 260); c = rs.choice(cols)
        kind = rs.random()
        if kind < .4: d.ellipse([x - r, y - r, x + r, y + r], fill=c + (170,), outline=(255, 255, 255, 120), width=3)
        elif kind < .75: d.polygon([(x, y - r), (x - r, y + r), (x + r, y + r)], fill=c + (170,), outline=(255, 255, 255, 120))
        else: d.rectangle([x - r, y - r // 2, x + r, y + r // 2], fill=c + (170,), outline=(255, 255, 255, 120))
    tri = tri.filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(tri.crop((0, 0, W // 2, W // 2)))
    q = np.concatenate([np.concatenate([a, a[:, ::-1]], axis=1)], axis=0)
    q = np.concatenate([q, q[::-1]], axis=0)  # W x W
    full = np.concatenate([q, q[::-1], q], axis=0)[:H]
    return Image.fromarray(full)

PATTERNS = [
    ('m', ['#ff5e7e', '#ffb347', '#ffe66d', '#2ec4b6', '#1b1464']),
    ('m', ['#4361ee', '#4cc9f0', '#f72585', '#b5179e', '#10002b']),
    ('k', ['#ff6b6b', '#feca57', '#1dd1a1', '#5f27cd', '#222f3e']),
    ('k', ['#ee5a24', '#009432', '#0652dd', '#9980fa', '#ffffff']),
]

# ---------------- Şehir ----------------
def city(seed, sky_top, sky_bot, sun_col, lit_col, palette):
    rs = random.Random(seed)
    im = to_img(vgrad(hexc(sky_top), hexc(sky_bot))); d = ImageDraw.Draw(im, 'RGBA')
    sx = rs.randint(250, 950); sy = rs.randint(420, 760)
    glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([sx - 300, sy - 300, sx + 300, sy + 300], fill=tuple(int(c * .35) for c in hexc(sun_col)))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    im = Image.fromarray(np.clip(np.asarray(im, float) + np.asarray(glow, float), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([sx - 110, sy - 110, sx + 110, sy + 110], fill=hexc(sun_col))
    for layer in range(3):
        base = H - 80 - layer * 0; col = hexc(palette[layer])
        x = -20
        while x < W:
            w = rs.randint(90, 210); h = rs.randint(260, 760) - layer * 140
            top = H - h - layer * 60
            d.rectangle([x, top, x + w, H], fill=col)
            if rs.random() < .4: d.rectangle([x + w // 2 - 4, top - 60, x + w // 2 + 4, top], fill=col)
            if layer >= 1:
                for wy in range(top + 24, H - 40, 34):
                    for wx in range(x + 14, x + w - 14, 28):
                        if rs.random() < .5: d.rectangle([wx, wy, wx + 12, wy + 18], fill=hexc(lit_col) + (230,))
            x += w + rs.randint(-10, 18)
    # yol
    d.rectangle([0, H - 70, W, H], fill=(18, 14, 30, 255))
    for xx in range(0, W, 120): d.rectangle([xx, H - 38, xx + 60, H - 30], fill=(255, 220, 120, 230))
    return im

CITIES = [
    ('#241a52', '#ff7f6a', '#ffd88a', '#ffe9a8', ['#2d2358', '#3a2c6e', '#1c1540']),
    ('#04112e', '#1d4b8f', '#f1f4ff', '#bde7ff', ['#10285a', '#0c1c42', '#071230']),
    ('#3a0f3f', '#ff5e8a', '#fff1a8', '#ffd1e6', ['#5a1c58', '#41123f', '#260a27']),
    ('#0d3b3a', '#37b5a0', '#fff5c0', '#e8ffc8', ['#14544f', '#0d3b38', '#07241f']),
]

if __name__ == '__main__':
    for i, a in enumerate(LANDS, 1): save(landscape(i, *a), 'manzara', i); print('manzara', i)
    for i, (pal, pl, ring) in enumerate(SPACE, 1): save(nebula(i * 11, pal, pl, ring), 'uzay', i); print('uzay', i)
    for i, (k, pal) in enumerate(PATTERNS, 1): save(mandala(i, pal) if k == 'm' else kaleido(i, pal), 'desen', i); print('desen', i)
    for i, a in enumerate(CITIES, 1): save(city(i * 7, *a), 'sehir', i); print('sehir', i)
