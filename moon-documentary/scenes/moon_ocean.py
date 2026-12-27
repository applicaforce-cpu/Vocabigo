"""Test 3b - Dunya'dan bakis: Ay bir anda soner, yakamoz ve bulut kenarlari kararir, yildizlar belirir."""
from common import *

DUR = duration("moon_ocean", 10)
T_GONE = word("moon_ocean", "out", 5.6) - 0.15


class Scene:
    def __init__(self):
        img, dep, pt, k = load("01_moon_ocean", (0, 58))
        self.img = img
        self.hz = pt(0, 456)[1]
        self.mc = pt(624, 227)
        rx, ry = 147 * k, 140 * k
        rr = np.hypot((XX - self.mc[0]) / rx, (YY - self.mc[1]) / ry)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        cl = [[(0, 0), (262, 0), (282, 55), (312, 150), (262, 215), (325, 285), (335, 330), (390, 300), (440, 355),
               (520, 372), (600, 385), (700, 372), (760, 345), (790, 290), (870, 285), (895, 290), (960, 210),
               (1035, 265), (1085, 210), (1015, 145), (1050, 90), (1070, 0), (1330, 0), (1330, 456), (0, 456)]]
        self.cloud = np.clip(sum(poly(p, pt, 4) for p in cl), 0, 1) * smooth(self.hz + 2, self.hz - 6, YY)
        self.sea = smooth(self.hz - 2, self.hz + 3, YY)
        self.moon_a = (1 - smooth(0.985, 1.012, rr)) * (1 - self.cloud * smooth(self.mc[1] + 90, self.mc[1] + 150, YY))
        self.rocks = poly([(0, 585), (28, 590), (45, 625), (120, 622), (175, 668), (262, 662), (370, 690), (440, 718),
                           (470, 762), (360, 752), (240, 765), (215, 775), (330, 860), (0, 860)], pt, 2)
        for p in ([(372, 860), (382, 810), (425, 797), (520, 830), (580, 860)],
                  [(818, 860), (880, 820), (925, 822), (985, 860)], [(600, 840), (640, 822), (672, 840)]):
            self.rocks = np.maximum(self.rocks, poly(p, pt, 2))

        # Ay'siz gokyuzu: koyu lacivert gecis + Samanyolu + yildizlar
        yy = np.clip(YY / self.hz, 0, 1)[..., None]
        base = mix(np.array([0.140, 0.070, 0.030], np.float32), np.array([0.190, 0.115, 0.062], np.float32), yy)
        band = np.exp(-(((XX - 1270) + (YY - 250) * 0.62) / 190) ** 2)
        mw = band * smooth(0.32, 0.85, noise(21, 130, octaves=5)) * smooth(self.hz, self.hz - 260, YY)
        base = base + mw[..., None] * np.array([0.16, 0.12, 0.10], np.float32)
        self.night_sky = base + (noise(22, 4) - 0.5)[..., None] * 0.015
        self.s1, self.p1 = starfield(31, 2600)
        self.s2, self.p2 = starfield(32, 320)
        self.s3, self.p3 = starfield(33, 2200)
        self.s3 = self.s3 * band

        # mevcut gokyuzundeki Ay'i, halesi ve sicak isigi temiz gokyuzuyle degistir
        near = 1 - smooth(1.02, 1.75, rr)
        side = cv2.GaussianBlur(img, (0, 0), 2)
        tone = mix(np.array([0.16, 0.10, 0.075], np.float32), np.array([0.22, 0.17, 0.11], np.float32), yy)
        self.clean = mix(side, tone + (self.s1 * 0.5)[..., None], np.maximum(near, (rr < 1.08).astype(np.float32)))
        self.glow = np.exp(-np.maximum(rr - 1, 0) / 0.20) * (rr > 0.99)

        # Ay isigi olmayan hali: sicak parlakliklar soner, soguk ve karanlik
        lum = gray[..., None]
        cool = np.array([1.22, 0.92, 0.66], np.float32)
        self.night = np.clip(np.power(lum, 1.1) * cool * 0.46 + np.array([0.036, 0.020, 0.010], np.float32), 0, 1)

        self.foam = cv2.GaussianBlur(smooth(0.30, 0.62, gray), (0, 0), 3) * self.sea * (1 - self.rocks)
        self.wsrc = fill_outside(img, self.sea * (1 - self.rocks), 9)
        self.n1, self.n2 = noise(41, 80, octaves=2), noise(42, 80, octaves=2)
        self.jit = noise(43, 150)
        below = np.maximum(YY - self.hz, 1)
        self.wz = 5200 / (below + 34)                 # su duzlemindeki uzaklik
        self.below = below
        src = []
        for t0 in (0.5, 3.0, 5.6, 8.1, 10.4, 11.6):
            src += [(*pt(215, 545), t0, 430), (*pt(95, 560), t0 + 0.35, 330), (*pt(985, 705), t0 + 1.3, 300),
                    (*pt(1240, 765), t0 + 1.8, 260)]
        self.spray = Spray(44, src, DUR, n=750, scale=k)

    def frame(self, t):
        gone = smooth(T_GONE, T_GONE + 0.12, t)        # Ay'in kendisi: anlik
        dark = smooth(T_GONE, T_GONE + 0.55, t)        # ortam isigi (gozun alismasi icin yumusak)
        stars = smooth(T_GONE + 0.3, T_GONE + 4.0, t)

        sky = mix(self.img, self.clean, gone)
        sky = sky + (self.s1 * (0.10 + 0.10 * np.sin(t * 2.6 + self.p1)) * (1 - gone))[..., None] * (1 - self.moon_a)[..., None]
        sky = mix(sky, self.img, self.moon_a * (1 - gone))
        sky += (self.glow * (1 - gone) * 0.10 * (1 + 0.12 * np.sin(t * 1.7)))[..., None] * np.array([0.25, 0.65, 1.0], np.float32)

        night = self.night_sky.copy()
        for s, p, g, sp in ((self.s1, self.p1, 0.35 + 0.5 * stars, 2.4), (self.s2, self.p2, 0.9, 3.3),
                            (self.s3, self.p3, 0.8 * stars, 1.9)):
            night += (s * g * (0.7 + 0.3 * np.sin(t * sp + p)))[..., None]
        sky = mix(sky, night, dark)

        # bulutlar: ayri katman, yavasca birbirine dogru suruklenir
        side = np.tanh((W / 2 - XX) / 260).astype(np.float32)
        cx_, cy_ = XX - side * (t - 5) * 5.0, YY + 0
        boil = (np.roll(self.n1, int(t * 9), 0) - 0.5) * 9
        ca = remap(self.cloud, cx_, cy_)
        lit = remap(self.img, cx_ + boil, cy_ + boil * 0.6)
        ncl = remap(self.night, cx_ + boil, cy_ + boil * 0.6) * 0.70
        sky = mix(sky, mix(lit, ncl, dark), ca)

        # deniz: ufka dogru kucuIen perspektif dalgalari + kopuk calkantisi
        amp = np.clip(self.below / 520, 0, 1)
        ph = self.wz * 1.9 + t * 3.0 + self.n1 * 3.2
        dy = np.sin(ph) * (0.8 + 5.0 * amp) * (1 - self.rocks)
        dx = np.sin(self.wz * 0.9 - t * 1.7 + XX / 90 + self.n2 * 4) * (0.6 + 2.6 * amp) * (1 - self.rocks)
        sea = flow(self.wsrc, 14 + 18 * amp, 6 + 16 * amp, t, 1.9, self.jit)
        sea = mix(self.img, sea, self.foam * 0.9)
        ox = (np.roll(self.n1, int(t * 46), 1) - 0.5) * 9 * self.foam
        oy = (np.roll(self.n2, -int(t * 34), 0) - 0.5) * 9 * self.foam
        mx, my = XX + dx + ox, np.maximum(YY + dy + oy, self.hz + 2)
        sea = remap(sea, mx, my)
        sea *= 1 + (0.12 * np.cos(ph) * amp)[..., None]
        # yakamoz piriltisi
        bright = smooth(0.45, 0.9, cv2.cvtColor(sea.astype(np.float32), cv2.COLOR_BGR2GRAY))
        glint = bright * np.clip(np.sin(ph * 2.3 + XX / 17 + self.n2 * 9) - 0.45, 0, 1) * 0.55
        sea += glint[..., None] * np.array([0.3, 0.7, 1.0], np.float32)
        nsea = remap(self.night, mx, my)
        # yakamoz ufuktan kiyiya dogru cekilerek soner
        front = smooth(T_GONE, T_GONE + 0.9, t - (YY - self.hz) / H * 0.7)
        sea = mix(sea, nsea, front)

        c = mix(sky, sea, self.sea)
        rock = mix(self.img, self.night * 0.75, dark)
        c = mix(c, rock, self.rocks)
        sp = self.spray.layer(t)
        tint = mix(np.array([0.82, 0.88, 0.95], np.float32), np.array([0.30, 0.22, 0.17], np.float32), dark)
        c = mix(c, np.broadcast_to(tint, c.shape), sp * 0.8)

        # kamera ufka dogru ilerler: yakin su uzaktan daha hizli buyur
        u = smooth(-0.8, DUR + 0.8, t)
        near = np.clip((YY - self.hz) / (H - self.hz), 0, 1) * (1 - self.cloud)
        far_sky = smooth(self.hz, 0, YY) * (1 - self.cloud)
        z = 1.025 + 0.055 * u + 0.11 * u * near - 0.02 * u * far_sky
        z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 12)
        return remap(c, W / 2 + (XX - W / 2) / z, self.hz + (YY - self.hz) / z)
