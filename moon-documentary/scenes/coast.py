"""Havadan kiyi: dron kaydirmasi, kiyiya yuruyen dalgalar, kopuk akisi, sematik gelgit grafigi."""
from common import *

DUR = duration("coast", 12)
S = 2.4                                               # 800 px -> 1920 px (germe yok, kare foto)


class Scene:
    def __init__(self):
        big = cv2.resize(raw("03_coast_aerial"), (1920, 1920), interpolation=cv2.INTER_LANCZOS4)
        self.img = np.clip(big, 0, 1)
        m = np.zeros((1920, 1920), np.float32)
        p = [(385, 0), (800, 0), (800, 800), (170, 800), (205, 690), (228, 640), (248, 600), (262, 560), (300, 500),
             (298, 420), (280, 385), (205, 362), (135, 395), (130, 345), (195, 275), (268, 200), (192, 172), (232, 98), (305, 55)]
        cv2.fillPoly(m, [(np.array(p) * S).astype(np.int32)], 1.0)
        gray = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY)
        blue = smooth(0.03, 0.12, self.img[..., 0] - self.img[..., 2])
        water = m * np.maximum(blue, smooth(0.50, 0.66, gray))
        self.water = cv2.GaussianBlur(water, (0, 0), 3)
        self.foam = cv2.GaussianBlur(smooth(0.45, 0.8, gray) * m, (0, 0), 4)
        num = cv2.GaussianBlur(self.img * (self.water > 0.6)[..., None], (0, 0), 12)
        den = cv2.GaussianBlur((self.water > 0.6).astype(np.float32), (0, 0), 12)[..., None]
        self.src = mix(np.where(den > 1e-3, num / np.maximum(den, 1e-3), self.img), self.img, self.water).astype(np.float32)
        sh = (1920, 1920)
        self.n1, self.n2 = noise(71, 90, sh, 3), noise(72, 90, sh, 3)
        self.jit = noise(73, 220, sh)
        Y, X = np.mgrid[0:1920, 0:1920].astype(np.float32)
        self.X, self.Y = X, Y

    def frame(self, t):
        u = smooth(-1.0, DUR + 1.0, t)
        z = 1.04 + 0.07 * u
        ang = np.radians((u - 0.5) * 2.4)
        dx, dy = (XX - W / 2) / z, (YY - H / 2) / z
        mx = W / 2 + np.cos(ang) * dx - np.sin(ang) * dy
        my = 640 + 640 * u + np.sin(ang) * dx + np.cos(ang) * dy
        g = lambda a: remap(a, mx, my)

        water, foam = g(self.water), g(self.foam)
        n1, n2, jit = g(self.n1), g(self.n2), g(self.jit)
        # kiyiya (sola) yuruyen kabarma
        ph = (mx * 0.93 + my * 0.22) / 34 + t * 2.4 + n1 * 7
        sw = np.sin(ph)
        ox = (g(np.roll(self.n1, int(t * 60), 1)) - 0.5) * 34 * foam + sw * (3.5 + 6 * foam)
        oy = (g(np.roll(self.n2, int(t * 48), 0)) - 0.5) * 34 * foam
        ax, ay = mx + ox * water, my + oy * water
        a = remap(self.src, ax, ay)
        # kopuk kiyiya akar, iki fazli
        acc = 0
        for off in (0.0, 0.5):
            p = (t / 2.2 + off + jit) % 1.0
            w = 1 - np.abs(2 * p - 1)
            acc = acc + remap(self.src, ax + 62 * (p - 0.5), ay + (n2 - 0.5) * 30 * (p - 0.5)) * w[..., None]
        a = mix(a, acc, np.clip(foam * 1.3, 0, 0.9))
        a *= 1 + (0.10 * np.cos(ph) * water)[..., None]
        c = mix(g(self.img), a, water)
        # bulut golgesi ve gunes piriltisi
        shade = smooth(0.45, 0.75, g(np.roll(self.jit, int(t * 70), 1)))
        c *= (1 - 0.14 * shade)[..., None]
        return self.panel(c, t)

    def panel(self, c, t):
        a = smooth(3.0, 3.8, t)
        if a <= 0:
            return c
        x0, y0, pw, ph = 1140, 700, 720, 290
        box = c[y0:y0 + ph, x0:x0 + pw]
        lay = ((box * 0.28 + np.array([0.09, 0.05, 0.025], np.float32) * 0.72) * 255).clip(0, 255).astype(np.uint8)
        xs = np.linspace(30, pw - 30, 300)
        ph_ = xs / 52 - t * 1.6
        for amp, col, th in ((66.0, (216, 183, 140), 2), (66.0 * 0.46, (76, 178, 255), 4)):
            pts = np.stack([xs, 165 - np.sin(ph_) * amp], 1).astype(np.int32)
            n = max(2, int(300 * smooth(3.3, 5.0, t)))
            cv2.polylines(lay, [pts[:n]], False, col, th, cv2.LINE_AA)
        cv2.putText(lay, "TIDE HEIGHT (schematic)", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (242, 237, 229), 1, cv2.LINE_AA)
        cv2.putText(lay, "today (average)", (30, 268), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (216, 183, 140), 1, cv2.LINE_AA)
        cv2.putText(lay, "Sun only", (470, 268), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (76, 178, 255), 2, cv2.LINE_AA)
        c[y0:y0 + ph, x0:x0 + pw] = mix(box, lay.astype(np.float32) / 255, float(a))
        return c
