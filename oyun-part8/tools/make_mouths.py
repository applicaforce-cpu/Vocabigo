"""Avatar için ağız durumları: m0 kapalı gülümseme, m1-m2 yarı açık, m3 orijinal (tam açık).
Ağız seslendirme şiddetine göre bu karelerden biriyle değiştirilir (dudak senkronu)."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "avatar")
src = Image.open(os.path.join(D, "src.png")).convert("RGBA")
SKIN, LIP, DARK, TEETH = (254, 185, 149, 255), (205, 112, 92, 255), (105, 32, 44, 255), (255, 255, 255, 255)
S = 4; X0, X1, Y0 = 478, 592, 446
def curve(depth, n=40, off=0):
    return [((X0 + (X1 - X0) * i / n) * S, (Y0 + off + depth * math.sin(math.pi * i / n)) * S) for i in range(n + 1)]
def mouth(h):
    big = Image.new("RGBA", (1024 * S, 1024 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.ellipse([464 * S, 428 * S, 606 * S, 494 * S], fill=SKIN)  # orijinal ağzı ört
    if h == 0:
        d.line(curve(9), fill=LIP, width=6 * S, joint="curve")
    else:
        up, lo = curve(5), curve(5 + h)
        d.polygon(up + lo[::-1], fill=DARK)
        d.polygon(up + curve(5 + min(h * 0.45, 11))[::-1], fill=TEETH)
        d.line(lo, fill=LIP, width=4 * S, joint="curve")
    m = big.resize((1024, 1024), Image.LANCZOS)
    mask = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(mask).ellipse([462, 426, 608, 496], fill=255)
    out = src.copy(); out.paste(m, (0, 0), Image.composite(m.getchannel("A"), Image.new("L", (1024, 1024), 0), mask.filter(ImageFilter.GaussianBlur(1))))
    return out
for i, h in enumerate([0, 12, 22]):
    mouth(h).convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(D, f"m{i}.jpg"), quality=92)
src.convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(D, "m3.jpg"), quality=92)
print("ok")
