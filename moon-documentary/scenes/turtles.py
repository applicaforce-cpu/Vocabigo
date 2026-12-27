"""Kumsal: derinlik parallax, kiyiya vuran dalga, sonen ay yansimasi, sonda yapay isik. Hayvanlar deforme edilmez."""
from common import *

DUR = duration("turtles", 14)


SURVIVE = word("turtles", "survive", 5.8)
DANGER = word("turtles", "danger", 10.4)


class Scene:
    def __init__(self):
        img, dep, pt, k = load("07_turtles")
        self.img, self.pt = img, pt
        self.dep = cv2.GaussianBlur(dep, (0, 0), 9)
        water = poly([(0, 171), (1490, 171), (1490, 186), (1300, 212), (1000, 252), (760, 288), (600, 318), (480, 330),
                      (400, 348), (300, 378), (180, 398), (0, 428)], pt, 4)
        for x, y, rx, ry in ((812, 290, 100, 44), (525, 372, 155, 74), (1200, 300, 165, 66)):
            m = np.zeros((H, W), np.float32)
            cv2.ellipse(m, (int(pt(x, y)[0]), int(pt(x, y)[1])), (int(rx * k), int(ry * k)), 0, 0, 360, 1.0, -1)
            water *= 1 - cv2.GaussianBlur(m, (0, 0), 6)
        self.water = water
        self.hz = pt(0, 170)[1]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        self.wsrc = fill_outside(img, water, 9)
        self.foam = cv2.GaussianBlur(smooth(0.16, 0.45, gray) * water, (0, 0), 3)
        self.jit = noise(81, 140)
        self.n1 = noise(82, 60, octaves=2)
        rx_, ry_ = pt(272, 222)
        self.refl = np.exp(-(((XX - rx_) / 200) ** 2 + ((YY - ry_) / 85) ** 2)) * smooth(self.hz - 2, self.hz + 4, YY)
        gx, gy = pt(235, -10)
        self.moonsky = np.exp(-(((XX - gx) / 520) ** 2 + ((YY - gy) / 260) ** 2)) * (1 - water)
        self.s1, self.p1 = starfield(83, 900)
        self.skym = smooth(self.hz - 4, self.hz - 30, YY)
        rng = np.random.default_rng(84)
        self.lamps = [(pt(x, y), rng.uniform(0, 6.3), rng.uniform(0, 0.8)) for x, y in
                      ((1392, 168), (1420, 163), (1441, 160), (1458, 157), (1476, 154))]

    def frame(self, t):
        gone = smooth(SURVIVE - 0.8, SURVIVE + 0.8, t)
        lamp = smooth(DANGER - 0.2, DANGER + 1.2, t)
        amp = np.clip((YY - self.hz) / 260, 0, 1)
        ph = 5200 / (np.maximum(YY - self.hz, 0) + 36) * 1.5 + t * 2.3 + self.n1 * 2
        sea = flow(self.wsrc, 6 + 10 * amp, 10 + 22 * amp, t, 2.4, self.jit)
        sea = mix(self.img, sea, np.clip(self.foam * 1.4, 0, 0.85))
        surf = np.sin(t * 1.5 + XX / 260) * 9 * amp
        sea = remap(sea, XX + np.sin(ph * 0.7 + XX / 70) * 2.0 * amp, np.maximum(YY + np.sin(ph) * 2.6 * amp + surf, self.hz + 2))
        sea *= 1 + (0.16 * np.cos(ph) * amp)[..., None]
        glint = np.clip(np.sin(ph * 2.6 + XX / 13 + self.n1 * 14) - 0.3, 0, 1) * self.refl * (1 - gone)
        sea += glint[..., None] * np.array([0.55, 0.36, 0.20], np.float32)
        c = mix(self.img, sea, self.water)
        # ay yansimasi ve gokteki ay isigi soner; deniz ufku karadan biraz aydinlik kalir
        c = c * (1 - (0.55 * self.refl * gone)[..., None]) * (1 - (0.45 * self.moonsky * gone)[..., None])
        c = c * (1 - 0.22 * gone * (1 - 0.6 * self.water))[..., None]
        c += (self.s1 * self.skym * (0.25 + 0.5 * gone) * (0.65 + 0.35 * np.sin(t * 2.2 + self.p1)))[..., None]
        if lamp > 0:                                   # kara tarafinda yapay isiklar
            warm = np.array([0.22, 0.55, 1.0], np.float32)
            glow = np.exp(-(((XX - W) / 620) ** 2 + ((YY - 230) / 330) ** 2))
            c = c + (glow * lamp * 0.34)[..., None] * warm
            dots = np.zeros((H, W), np.float32)
            for (x, y), p, d in self.lamps:
                on = smooth(DANGER - 0.2 + d, DANGER + 0.1 + d, t)
                cv2.circle(dots, (int(x), int(y)), 3, float(on * (0.92 + 0.08 * np.sin(t * 7 + p))), -1, cv2.LINE_AA)
            c += (dots + cv2.GaussianBlur(dots, (0, 0), 9) * 6)[..., None] * warm

        u = smooth(-0.8, DUR + 0.8, t)
        # derinlik bukmesi yok: hayvanlarin bicimi aynen kalir, yalniz agir kaydirma
        z = 1.03 + 0.05 * u
        mx = W / 2 + (XX - W / 2) / z + (u - 0.5) * 40
        my = self.hz + 60 + (YY - self.hz - 60) / z
        return remap(c, mx, my)
