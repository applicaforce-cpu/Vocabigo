# Kullanıcının verdiği dalga görsellerini dikey (1080x1920) konuşma arka planına çevirir.
from PIL import Image, ImageFilter
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
for name in ("gold", "coral"):
    im = Image.open(f"{here}/src-{name}.jpg").convert("RGB")
    w, h = im.size
    im = im.resize((int(w * 1100 / h), 1100), Image.LANCZOS)
    x = (im.width - 1080) // 2
    im = im.crop((x, 0, x + 1080, 1100))
    top, bot = im.resize((1, 1), box=(0, 0, 1080, 12)).getpixel((0, 0)), im.resize((1, 1), box=(0, 1088, 1080, 1100)).getpixel((0, 0))
    out = Image.new("RGB", (1080, 1920), top)
    out.paste(Image.new("RGB", (1080, 960), bot), (0, 960))
    mask = Image.new("L", (1080, 1100), 0)
    mask.paste(255, (0, 160, 1080, 940))
    mask = mask.filter(ImageFilter.GaussianBlur(60))
    out.paste(im, (0, 410), mask)
    out.save(f"{here}/{name}.jpg", quality=92)
