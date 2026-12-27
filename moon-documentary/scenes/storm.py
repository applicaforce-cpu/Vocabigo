"""Test 2 - bagimsiz cevre animasyonu: akan su, kabaran dalga, serpinti, suruklenen bulut, sis, yagmur."""
from common import *

DUR = duration("storm", 8)


class Scene:
    def __init__(self):
        img, dep, pt, k = load("04_storm_coast", (0, 72))
        self.img, self.dep = img, cv2.GaussianBlur(dep, (0, 0), 6)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        water = poly([(178, 282), (300, 262), (420, 262), (470, 262), (640, 262), (640, 246), (700, 240), (1000, 240),
                      (1000, 560), (905, 540), (860, 548), (760, 598), (750, 625), (690, 622), (560, 545), (420, 455),
                      (330, 448), (290, 455), (285, 432), (205, 400), (215, 380), (260, 360), (250, 315)], pt, 2)
        self.water = water * cv2.GaussianBlur(smooth(0.13, 0.27, gray), (0, 0), 2)

        self.wsrc = fill_outside(img, self.water)

        sky = poly([(150, 0), (1000, 0), (1000, 238), (735, 236), (620, 232), (590, 190), (520, 165), (470, 200),
                    (430, 205), (400, 160), (330, 90), (220, 40)], pt, 6)
        self.sky = sky * cv2.GaussianBlur(smooth(0.10, 0.22, gray), (0, 0), 5)

        # akis alani: kontrol noktalari (x, y, vx, vy) orijinal piksel, px/sn
        pts = [(230, 300, 34, 46), (300, 360, 20, 34), (330, 420, -46, 14), (450, 345, -52, -8), (560, 370, -60, 6),
               (700, 400, -70, -4), (850, 450, -62, -26), (960, 500, -40, -34), (520, 470, -66, -34), (640, 560, -48, -34),
               (420, 420, -52, -20), (640, 300, -26, 8), (850, 290, -18, 4), (960, 360, -30, 2), (450, 285, -14, 8)]
        sx, sy, ws = 0, 0, 0
        for x, y, vx, vy in pts:
            px, py = pt(x, y)
            w = np.exp(-((XX - px) ** 2 + (YY - py) ** 2) / (2 * 150.0 ** 2)) + 1e-6
            sx, sy, ws = sx + w * vx * k, sy + w * vy * k, ws + w
        self.fx, self.fy = sx / ws, sy / ws
        self.jit = noise(1, 140)
        self.foam = smooth(0.34, 0.75, gray) * self.water
        self.n1, self.n2 = noise(2, 46, octaves=2), noise(3, 46, octaves=2)
        self.mist = noise(5, 260, (H, W * 2), octaves=4)
        self.rain = []
        rng = np.random.default_rng(9)
        for n, ln, a in ((700, 26, 0.12), (260, 46, 0.17)):
            lay = np.zeros((H * 2, W), np.float32)
            for x, y in zip(rng.integers(0, W, n), rng.integers(0, H, n)):
                for yy in (y, y + H):
                    cv2.line(lay, (int(x), int(yy)), (int(x - ln * 0.28), int(yy + ln)), float(a), 1, cv2.LINE_AA)
            self.rain.append(lay)
        src = []
        for t0 in (0.7, 3.4, 6.0):
            src += [(*pt(470, 362), t0, 390), (*pt(268, 385), t0 + 1.2, 260), (*pt(790, 575), t0 + 1.9, 300)]
        self.spray = Spray(11, src, DUR, n=850, scale=k)

    def frame(self, t):
        # su: akis + kiyiya yuruyen kabarma + kopuk calkantisi
        water = flow(self.wsrc, self.fx, self.fy, t, 1.7, self.jit)
        water = mix(self.img, water, 0.92)
        nx = (np.roll(self.n1, int(t * 55), 1) - 0.5) * 18
        ny = (np.roll(self.n2, int(t * 40), 0) - 0.5) * 18
        phase = (XX * 0.55 + YY * 1.0) / 95 + t * 3.1
        amp = 9 * smooth(380, 900, YY) + 2
        swell = np.sin(phase) * amp
        water = remap(water, XX + nx * self.foam, YY + (swell + ny * self.foam) * self.water)
        water *= 1 + (0.11 * np.cos(phase) * self.water)[..., None]
        c = mix(self.img, water, self.water)

        # bulutlar: sola suruklenir, yavasca sekil degistirir
        cfx = -26 - 16 * smooth(300, 0, YY)
        cl = flow(self.img, cfx, (self.jit - 0.5) * 10, t, 5.0, self.jit)
        flash = 0.0
        for t0 in (2.6, 2.78, 6.7):
            flash += np.exp(-max(t - t0, 0) * 11) * (t >= t0)
        c = mix(c, cl, self.sky)
        glow = np.exp(-(((XX - 1500) / 260) ** 2 + ((YY - 130) / 140) ** 2))
        c += (self.sky * glow * flash * 0.34)[..., None] * np.array([1.0, 0.92, 0.85], np.float32)

        # ufukta ve suyun ustunde akan sis
        off = int(t * 62) % W
        m = smooth(0.42, 0.85, self.mist[:, off:off + W])
        band = np.exp(-((YY - 470) / 130) ** 2) * smooth(420, 1100, XX) * 0.62 + np.exp(-((YY - 760) / 150) ** 2) * 0.14
        c = mix(c, np.array([0.46, 0.41, 0.37], np.float32), m * band)

        s = self.spray.layer(t)
        c = mix(c, np.array([0.93, 0.89, 0.83], np.float32), s * 0.85)

        # kamera: derinlige bagli ilerleme ve yana kayma
        u = smooth(-0.6, DUR + 0.6, t)
        d = self.dep - 0.25
        z = 1.06 + 0.035 * u + 0.11 * u * d
        mx = W / 2 + (XX - W / 2) / z + (u - 0.5) * 70 * d + np.sin(t * 1.9) * 1.2
        my = H * 0.45 + (YY - H * 0.45) / z + np.sin(t * 1.4) * 1.6
        c = remap(c, mx, my)

        for lay, v in zip(self.rain, (1250, 1900)):
            o = int(t * v) % H
            r = lay[H - o:2 * H - o]
            c = c + r[..., None] * np.array([0.75, 0.66, 0.58], np.float32) * (0.75 + flash * 0.8)
        return c
