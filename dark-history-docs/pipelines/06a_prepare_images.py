"""assets/ai gorsellerini renders/public'e hazirlar: kucuk cag disi ayrintilari kirpar/ortup bulaniklastirir, grain dokusu uretir."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from textlib import EP

pub = EP / "renders/public"; pub.mkdir(parents=True, exist_ok=True)

def soften(im, box, radius=7, feather=18):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle(box, fill=235)
    m = m.filter(ImageFilter.GaussianBlur(feather))
    haze = im.filter(ImageFilter.GaussianBlur(radius))
    haze = Image.blend(haze, Image.new("RGB", im.size, haze.resize((1, 1), Image.BOX, box=box).getpixel((0, 0))), 0.35)
    im.paste(haze, (0, 0), m)

for f in sorted((EP / "assets/ai").glob("g*.jpg")):
    im = Image.open(f).convert("RGB")
    n = f.stem
    if n == "g06_byzantine_enclave":      # ufuktaki modern kule
        patch = im.crop((125, 430, 165, 478)); m = Image.new("L", patch.size, 0)
        ImageDraw.Draw(m).ellipse((4, 2, 36, 46), fill=255); im.paste(patch, (68, 430), m.filter(ImageFilter.GaussianBlur(4)))
    if n == "g08_decayed_city":           # karsi kiyidaki modern siluet
        soften(im, (0, 205, 1150, 282), 6, 14)
    if n == "g09_rumeli":                 # sagdaki modern kulube ve gezinti yolu
        im = im.crop((0, 0, 1840, 1035))
    if n == "g33_suleymaniye":            # modern tekneler
        im = im.crop((0, 0, 1864, 1049)); soften(im, (362, 950, 384, 1049), 9, 6)
    if n == "g18_caravel":                # dumen carki
        soften(im, (893, 718, 945, 778), 9, 5)
    if n == "g21_venice_books":           # cop kutusu, motorlu tekneler
        soften(im, (52, 514, 102, 570), 9, 6); soften(im, (1500, 455, 1999, 505), 8, 8)
    if n == "g28_new_capital":            # modern Galata ve vapur kadraj disi, ufuk sisli
        soften(im, (1200, 215, 1999, 285), 6, 10); im = im.crop((760, 40, 2000, 738))
    if n == "g25_bursa":                  # yamactaki modern binalar
        soften(im, (850, 372, 1290, 440), 6, 12); soften(im, (70, 385, 620, 515), 6, 16)
    if n == "g12_in_the_horn":            # karsi kiyi yogun sis
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle((1225, 40, 2000, 345), fill=228)
        im.paste(Image.blend(im.filter(ImageFilter.GaussianBlur(12)), Image.new("RGB", im.size, (164, 178, 187)), 0.72), (0, 0), m.filter(ImageFilter.GaussianBlur(28)))
    im.resize((2000, 1125), Image.LANCZOS).save(pub / f"{n}.jpg", quality=94)

g = np.random.default_rng(7).normal(128, 34, (1200, 2040)).clip(0, 255).astype("uint8")
Image.fromarray(g).save(pub / "grain.png")
print("hazir", len(list(pub.glob("g*.jpg"))))
