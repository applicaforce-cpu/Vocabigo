"""Samanyolu: donen gokyuzu, akan bulut denizi, one cikan kayaliklar, ay isigindan aysiz geceye gecis."""
from common import *

DUR = duration("milkyway", 8)


class Scene:
    def __init__(self):
        img, _, pt, k = load("05_milkyway_peaks")
        self.img = img
        sky = poly([(0, 0), (1528, 0), (1528, 543), (1200, 546), (900, 548), (700, 553), (600, 552), (565, 538), (525, 522),
                    (500, 545), (420, 518), (370, 493), (342, 478), (300, 476), (262, 520), (220, 528), (170, 548),
                    (140, 570), (60, 522), (0, 506)], pt, 1.5)
        front = poly([(0, 588), (250, 598), (300, 690), (348, 722), (470, 610), (512, 528), (545, 521), (572, 545),
                      (625, 625), (705, 695), (800, 765), (862, 778), (950, 752), (1008, 734), (1075, 756), (1135, 756),
                      (1200, 734), (1295, 730), (1350, 772), (1340, 800), (1290, 860), (0, 860)], pt, 1.5)
        land = poly([(0, 500), (140, 570), (300, 478), (500, 545), (600, 562), (700, 578), (800, 610), (900, 645),
                     (1010, 678), (900, 690), (700, 672), (500, 700), (350, 722), (0, 700)], pt, 3)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        self.sky, self.front = sky, front
        self.cloud = np.clip((1 - sky) * (1 - front) * (1 - land) * cv2.GaussianBlur(smooth(0.2, 0.34, gray), (0, 0), 3), 0, 1)
        self.csrc = fill_outside(img, self.cloud, 16)
        self.hz = pt(0, 548)[1]
        self.jit = noise(61, 190)
        self.s1, self.p1 = starfield(62, 2200)
        self.s2, self.p2 = starfield(63, 130)
        lum = gray[..., None]
        sat = img - lum
        self.night = np.clip((lum * 0.55 + sat * 0.35) * np.array([1.12, 0.93, 0.80], np.float32), 0, 1)

    def frame(self, t):
        u = smooth(-0.8, DUR + 0.8, t)
        dark = smooth(1.2, 4.2, t)
        M = cv2.getRotationMatrix2D((250, -500), (u - 0.5) * 3.2, 1.07)
        move = lambda a: cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        sky = move(mix(self.img, mix(self.night, self.img, 0.45), dark))
        for s, p, g, sp in ((self.s1, self.p1, 0.25 + 0.45 * dark, 2.6), (self.s2, self.p2, 0.7, 1.9)):
            sky = sky + move(s * g * (0.6 + 0.4 * np.sin(t * sp + p)))[..., None]

        near = np.clip((YY - self.hz) / (H - self.hz), 0, 1)
        clouds = flow(self.csrc, -(10 + 55 * near), (self.jit - 0.5) * 10, t, 4.0, self.jit)
        clouds *= 1 + (0.09 * (noise_roll(self.jit, t * 40) - 0.5))[..., None]
        land = mix(self.img, clouds, self.cloud)
        land = mix(land, self.night * 0.85, dark * 0.8)

        z = 1.02 + 0.025 * u
        sm = remap(self.sky, W / 2 + (XX - W / 2) / z, self.hz + (YY - self.hz) / z)
        g = remap(land, W / 2 + (XX - W / 2) / z, self.hz + (YY - self.hz) / z)
        c = mix(g, sky, sm)

        zf = 1.03 + 0.12 * u                          # on plandaki kayaliklar daha hizli buyur
        mx = W * 0.4 + (XX - W * 0.4) / zf + (u - 0.5) * 30
        my = H + (YY - H) / zf
        rock = mix(self.img, self.night * 0.6, dark)
        return mix(c, remap(rock, mx, my), remap(self.front, mx, my))


def noise_roll(n, off):
    return np.roll(n, int(off), 1)
