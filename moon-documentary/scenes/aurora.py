"""Kutup isigi: asagi tilt, dalgalanan isik perdeleri, yansimanin ayni ritimle degismesi."""
from common import *

DUR = duration("aurora", 8)
S = 1.875                                             # 1024 -> 1920 (kare foto)


class Scene:
    def __init__(self):
        self.img = np.clip(cv2.resize(raw("08_aurora"), (1920, 1920), interpolation=cv2.INTER_LANCZOS4), 0, 1)
        def pm(p, blur=2):
            m = np.zeros((1920, 1920), np.float32)
            cv2.fillPoly(m, [(np.array(p) * S).astype(np.int32)], 1.0, cv2.LINE_AA)
            return cv2.GaussianBlur(m, (0, 0), blur)
        self.sky = pm([(0, 0), (1024, 0), (1024, 406), (1000, 403), (950, 428), (860, 423), (770, 466), (690, 440), (620, 428),
                       (570, 428), (522, 358), (500, 355), (380, 462), (330, 518), (300, 512), (200, 522), (150, 512),
                       (110, 517), (40, 475), (0, 498)])
        water = pm([(0, 592), (1024, 592), (1024, 700), (885, 772), (900, 800), (660, 815), (620, 840), (500, 850),
                    (420, 900), (300, 910), (230, 892), (120, 960), (90, 1024), (0, 1024)], 4)
        self.water = water
        self.lit = smooth(0.04, 0.3, self.img[..., 1] - self.img[..., 2] * 0.55) * self.sky
        sh = (1920, 1920)
        self.rays = noise(91, 46, (1, 3840), 2)[0]       # dikey isin seritleri
        self.n1 = noise(92, 260, sh, 3)
        self.s1, self.p1 = starfield(93, 2400, sh)

    def frame(self, t):
        u = smooth(-0.3, DUR + 0.3, t)
        z = 1.03 + 0.05 * u
        mx = 960 + (XX - 960) / z
        my = 80 + 620 * u + (YY) / z
        g = lambda a, x=mx, y=my: remap(a, x, y)
        sky, water, n1 = g(self.sky), g(self.water), g(self.n1)
        # perdeler: yavas yatay dalga
        wx = np.sin(my / 130 + mx / 340 - t * 1.25 + n1 * 5) * 9 * sky
        wy = np.sin(mx / 190 + t * 0.9 + n1 * 6) * 7 * sky
        # yansima ve buz: su dalgalanmasi
        rip = np.sin((my - 1100) / 7.5 - t * 3.1 + n1 * 11)
        wx = wx + (rip * 2.6 + np.sin(mx / 190 - t * 1.25 + n1 * 5) * 7) * water
        wy = wy + rip * 1.4 * water
        c = g(self.img, mx + wx, my + wy)

        def shimmer(x):
            a = self.rays[((x + t * 46).astype(np.int32)) % 3840]
            b = self.rays[((x * 1.7 - t * 31).astype(np.int32)) % 3840]
            return (a + b) * 0.5 - 0.5
        lit = g(self.lit, mx + wx, my + wy)
        k = shimmer(mx + my * 0.28 + wx * 2) * 0.6 + 0.10 * np.sin(mx / 250 - t * 1.6)
        c = c * (1 + (k * lit)[..., None])
        mirror = shimmer(mx + (2230 - my) * 0.28) * 0.35
        c = c * (1 + (mirror * water * smooth(0.08, 0.3, c[..., 1]))[..., None])
        tw = g(self.s1) * (0.3 + 0.3 * np.sin(t * 2.4 + g(self.p1))) * sky * (1 - lit)
        return c + tw[..., None]
