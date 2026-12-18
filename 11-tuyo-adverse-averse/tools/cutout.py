"""Avatarı lacivert zeminden ayırır (kenarlardan taşma dolgusu) ve ağız karelerini (Part 8: m0-m3) şeffaf PNG yapar."""
import os
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P8 = os.path.join(ROOT, "..", "10-part8-kelime-kaydir-yds", "assets", "avatar")
from PIL import ImageDraw
im = Image.open(os.path.join(P8, "src.png")).convert("RGB")
ff = im.copy()
for x, y in [(60, 60), (512, 30), (964, 60), (30, 512), (994, 512), (40, 990), (990, 990), (512, 60), (200, 400), (850, 400)]:
    if sum(abs(a - b) for a, b in zip(ff.getpixel((x, y)), (21, 37, 74))) < 60:
        ImageDraw.floodfill(ff, (x, y), (255, 0, 255), thresh=14)
f = np.asarray(ff).astype(int)
mask = (f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)
mask |= np.asarray(Image.open(os.path.join(P8, "src.png")).convert("RGBA"))[..., 3] < 128  # yuvarlak köşe dışı
alpha = Image.fromarray(((~mask) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
alpha = alpha.resize((800, 800), Image.LANCZOS)
for k in range(4):
    im = Image.open(os.path.join(P8, f"m{k}.jpg")).convert("RGB").resize((800, 800))
    im.putalpha(alpha); im.save(os.path.join(ROOT, "assets", "avatar", f"m{k}.png"), optimize=True)
print("ok")
