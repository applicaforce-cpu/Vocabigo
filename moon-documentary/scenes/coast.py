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
        self.legend = text_layer([("TIDE RANGE", 560, 846, 28, 0.9), ("today, average", 1330, 846, 28, 0.9),
                                  ("Sun only", 1710, 846, 28, 1.0)])
        for x, col in ((1290, (214, 190, 160)), (1674, (110, 178, 240))):
            cv2.line(self.legend[0], (x, 866), (x + 26, 866), tuple(v / 255 for v in col), 2, cv2.LINE_AA)
            cv2.line(self.legend[1], (x, 866), (x + 26, 866), 1.0, 2, cv2.LINE_AA)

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
        return c

    def overlay(self, c, t):
        """Alt kenarda koyu degrade bant icine gomulu ince cizgili gelgit grafigi (sanal kameradan sonra)."""
        t0 = word("coast", "sun", 2.5)
        a = float(smooth(t0, t0 + 0.9, t))
        if a <= 0:
            return c
        band = smooth(760, 940, YY) * 0.86 * a
        c = c * (1 - band)[..., None] + (band[..., None] * np.array([0.055, 0.030, 0.016], np.float32))
        lay = np.zeros((H, W, 3), np.uint8)
        xs = np.linspace(560, 1840, 500)
        ph = xs / 76 - t * 1.35
        base = 952
        grid = np.zeros((H, W), np.uint8)
        for y in (base - 62, base, base + 62):
            cv2.line(grid, (560, y), (1840, y), 60, 1, cv2.LINE_AA)
        n = max(2, int(500 * smooth(t0 + 0.2, t0 + 2.2, t)))
        cols = ((214, 190, 160), (110, 178, 240))     # BGR: bugun, yalniz Gunes
        for amp, col, th in ((62.0, cols[0], 2), (62.0 * 0.46, cols[1], 3)):
            pts = np.stack([xs, base - np.sin(ph) * amp], 1).astype(np.int32)
            cv2.polylines(lay, [pts[:n]], False, col, th, cv2.LINE_AA)
        c = c + grid[..., None].astype(np.float32) / 255 * a * 0.6
        l = lay.astype(np.float32) / 255
        c = mix(c, l, np.clip(l.max(2) * 1.6, 0, 1) * a)
        rgb, al = self.legend
        return mix(c, rgb, al * a)
