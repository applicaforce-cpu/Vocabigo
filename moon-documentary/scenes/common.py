"""Ortak araclar: kirpma (germe yok), kamera, akis animasyonu, parcacik, renk, yazi."""
import json
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 1920, 1080, 30
XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def load(name, crop_xy=(0, 0)):
    """refs/name.jpg -> 16:9 kirpilip 1920x1080'e olceklenir. (goruntu, derinlik, donusturucu)"""
    im = cv2.imread(str(ROOT / f"refs/{name}.jpg")).astype(np.float32) / 255
    h, w = im.shape[:2]
    cw, ch = (w, round(w * 9 / 16)) if w / h < 16 / 9 else (round(h * 16 / 9), h)
    x0, y0 = min(crop_xy[0], w - cw), min(crop_xy[1], h - ch)
    k = W / cw
    def fit(a):
        return cv2.resize(a[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LANCZOS4)
    img = np.clip(fit(im), 0, 1)
    dp = ROOT / f"assets/{name}.depth.png"
    dep = fit(cv2.imread(str(dp), 0).astype(np.float32) / 255) if dp.exists() else None
    pt = lambda x, y: ((x - x0) * k, (y - y0) * k)   # orijinal piksel -> kare pikseli
    return img, dep, pt, k


def poly(points, pt, blur=3.0):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.array([pt(*p) for p in points], np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m


def remap(a, mx, my, border=cv2.BORDER_REFLECT_101, interp=cv2.INTER_LINEAR):
    return cv2.remap(a, mx.astype(np.float32), my.astype(np.float32), interp, borderMode=border)


def mix(a, b, m):
    if np.ndim(m) == 2 and a.ndim == 3:
        m = m[..., None]
    return a + (b - a) * m


def noise(seed, cell, shape=(H, W), octaves=1):
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros(shape, np.float32), 1.0, 0.0
    for o in range(octaves):
        c = max(1.0, cell / 2 ** o)
        small = rng.random((int(shape[0] / c) + 3, int(shape[1] / c) + 3)).astype(np.float32)
        big = cv2.resize(small, (int(small.shape[1] * c), int(small.shape[0] * c)), interpolation=cv2.INTER_CUBIC)
        out += amp * big[:shape[0], :shape[1]]
        tot += amp
        amp *= 0.55
    return out / tot


def flow(img, fx, fy, t, period, jitter):
    """Iki fazli akis: doku surekli ilerler, basa sarma gorunmez."""
    out = 0
    for off in (0.0, 0.5):
        ph = (t / period + off + jitter) % 1.0
        w = 1 - np.abs(2 * ph - 1)
        out = out + remap(img, XX - fx * (ph - 0.5) * period, YY - fy * (ph - 0.5) * period) * w[..., None]
    return out


def starfield(seed, n, shape=(H, W)):
    rng = np.random.default_rng(seed)
    lum, phase = np.zeros(shape, np.float32), np.zeros(shape, np.float32)
    ys, xs = rng.integers(0, shape[0], n), rng.integers(0, shape[1], n)
    lum[ys, xs] = rng.power(0.22, n)
    phase[ys, xs] = rng.random(n) * 6.28
    lum = cv2.GaussianBlur(lum, (0, 0), 0.7) * 2.6
    return lum, cv2.dilate(phase, np.ones((5, 5)))


def fill_outside(img, mask, sigma=14):
    """Akis animasyonu kiyi disindaki piksel cekmesin: maske disini komsu su rengiyle doldur."""
    m = (mask > 0.6).astype(np.float32)
    num = cv2.GaussianBlur(img * m[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(m, (0, 0), sigma)[..., None]
    return mix(np.where(den > 1e-3, num / np.maximum(den, 1e-3), img), img, mask).astype(np.float32)


class Spray:
    """Balistik su damlalari."""
    def __init__(self, seed, sources, dur, n=900, scale=1.0):
        rng = np.random.default_rng(seed)
        self.p = []
        for (x, y, t0, power) in sources:
            for _ in range(n):
                a = rng.normal(-1.57, 0.55)
                v = power * rng.uniform(0.25, 1.0)
                self.p.append((x + rng.normal(0, 28 * scale), y + rng.normal(0, 7), np.cos(a) * v, np.sin(a) * v,
                               t0 + rng.uniform(0, 0.55), rng.uniform(0.6, 1.5), rng.uniform(0.25, 1.0)))
        self.p = np.array(self.p, np.float32)

    def layer(self, t):
        x, y, vx, vy, t0, life, a = self.p.T
        age = t - t0
        on = (age > 0) & (age < life)
        age, x, y, vx, vy, life, a = age[on], x[on], y[on], vx[on], vy[on], life[on], a[on]
        out = np.zeros((H, W), np.float32)
        for s in (0.0, 0.012, 0.024):      # kisa hareket bulanikligi
            g = age - s
            px = (x + vx * g).astype(int)
            py = (y + vy * g + 520 * g * g).astype(int)
            ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
            np.add.at(out, (py[ok], px[ok]), a[ok] * (1 - age[ok] / life[ok]) * 0.55)
        return np.clip(cv2.GaussianBlur(out, (0, 0), 1.1) * 2.0 + cv2.GaussianBlur(out, (0, 0), 9) * 1.6, 0, 1)


_VIG = 1 - 0.30 * smooth(0.45, 1.25, np.hypot((XX - W / 2) / (W / 2), (YY - H / 2) / (H / 2)))


def finish(c, i):
    """Tum sahnelerde ayni renk egrisi, vinyet ve ince gren."""
    c = np.clip(c, 0, 1)
    c = c * c * (3 - 2 * c) * 0.22 + c * 0.78
    c = c * np.array([1.015, 1.0, 0.99], np.float32)     # BGR
    c = c * _VIG[..., None]
    g = np.random.default_rng(i).standard_normal((H // 2, W // 2)).astype(np.float32)
    c += cv2.resize(g, (W, H))[..., None] * 0.008
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


def text_layer(lines):
    """lines: [(metin, x, y, punto, opaklik)]"""
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for s, x, y, size, op in lines:
        f = ImageFont.truetype(str(ROOT / "fonts/Inter-Regular.otf"), size)
        d.text((x + 2, y + 2), s, font=f, fill=(0, 0, 0, int(160 * op)))
        d.text((x, y), s, font=f, fill=(235, 238, 245, int(255 * op)))
    a = np.asarray(im, np.float32) / 255
    return np.ascontiguousarray(a[..., [2, 1, 0]]), np.ascontiguousarray(a[..., 3])


def duration(name, default):
    """Sahne suresi seslendirmeye gore (out/timing.json)."""
    f = ROOT / "out/timing.json"
    return json.loads(f.read_text(encoding="utf-8"))[name]["dur"] if f.exists() else default


def word(scene, w, default, nth=1):
    """Kelimenin sahne icindeki baslangic ani (alignment.json)."""
    f = ROOT / "out/alignment.json"
    if f.exists():
        hits = [x["s"] for x in json.loads(f.read_text(encoding="utf-8"))[scene] if x["w"] == w]
        if len(hits) >= nth:
            return hits[nth - 1]
    return default


def raw(name):
    return cv2.imread(str(ROOT / f"refs/{name}.jpg")).astype(np.float32) / 255
