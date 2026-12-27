"""Aysiz ufuk -> 3B Dunya: eksen egikliginin sematik salinimi (aci ve hiz abartili)."""
from common import *
import space

DUR = duration("tilt", 14)
CUT = word("tilt", "how", 4.6) - 0.3


class Scene:
    def __init__(self):
        img, _, pt, k = load("06_moon_orbit")
        self.img = img
        x0, x1 = int(pt(395, 0)[0]), int(pt(845, 0)[0])
        y1 = int(pt(0, 480)[1])
        w = ((np.arange(x1 - x0) / (x1 - x0))[None, :, None]).astype(np.float32)
        left = cv2.GaussianBlur(img[:y1, x0 - 30:x0].mean(1, keepdims=True), (1, 31), 0)
        right = cv2.GaussianBlur(img[:y1, x1:x1 + 30].mean(1, keepdims=True), (1, 31), 0)
        fill = img.copy()
        fill[:y1, x0:x1] = left * (1 - w) + right * w
        m = np.zeros((H, W), np.float32)
        m[:y1 - 30, x0 + 30:x1 - 30] = 1
        self.clean = mix(img, fill, cv2.GaussianBlur(m, (0, 0), 18)).astype(np.float32)
        self.s1, self.p1 = starfield(95, 2200)
        self.hz = pt(0, 525)[1]
        self.sp = space.Scene()

    def horizon(self, t):
        u = t / (CUT + 1)
        c = mix(self.img, self.clean, smooth(0.8, 2.8, t))
        c = c + (self.s1 * 0.4 * (0.6 + 0.4 * np.sin(t * 2.3 + self.p1)) * smooth(self.hz, self.hz - 260, YY))[..., None]
        sun = np.exp(-(((XX - W * 0.515) / (160 + 90 * u)) ** 2 + ((YY - self.hz - 12) / 36) ** 2))
        c += sun[..., None] * np.array([0.30, 0.55, 0.85], np.float32) * (0.5 * u)
        z = 1.02 + 0.13 * u
        return remap(c, W / 2 + (XX - W / 2) / z, self.hz + (YY - self.hz) / z - 14 * u)

    def globe(self, t):
        s = self.sp
        v = t - CUT
        # agir, tek yonlu kayma: geri donen sarkac yok; belirsizlik yayi yavasca acilir
        tilt = np.radians(23.4 + 11 * smooth(0.3, DUR - CUT + 1.5, v))
        dist = 5.2 - 0.7 * smooth(0, DUR - CUT, v)
        tf = np.tan(np.radians(34) / 2)
        px = ((XX + 0.5) / W * 2 - 1) * tf * W / H
        py = (1 - (YY + 0.5) / H * 2) * tf
        rd = np.stack([px, py, -np.ones_like(px)], 2)
        rd /= np.linalg.norm(rd, axis=2, keepdims=True)
        ro = np.array([0.0, 0.0, dist])
        c = (s.s1 * (0.7 + 0.3 * np.sin(t * 2 + s.p1)))[..., None] + np.array([0.02, 0.01, 0.006], np.float32)
        hit, th, n, closest, b = s.sphere(ro, rd, np.zeros(3), 1.0)
        ca, sa = np.float32(np.cos(tilt)), np.float32(np.sin(tilt))
        obj = np.stack([ca * n[..., 0] - sa * n[..., 1], sa * n[..., 0] + ca * n[..., 1], n[..., 2]], 2)
        sun = space.norm(np.array([-0.42, 0.2, 0.88])).astype(np.float32)
        sd = n @ sun
        spin = -0.12 + t * 0.022
        dm = s.sample(s.day, obj, spin)
        cl = s.sample(s.clouds, obj, spin + t * 0.006)[..., None]
        lt = s.sample(s.lights, obj, spin)
        day = smooth(-0.12, 0.3, sd)[..., None]
        e = mix(dm * np.array([0.11, 0.08, 0.06], np.float32) + np.maximum(lt - 0.08, 0) * np.array([0.25, 0.62, 1.0], np.float32),
                dm * (np.maximum(sd, 0) * 1.25)[..., None], day)
        e = mix(e, np.array([0.95, 0.96, 0.97], np.float32) * (np.maximum(sd, 0) + 0.025)[..., None], cl * 0.7)
        atm = np.array([1.0, 0.55, 0.22], np.float32)
        ndv = np.clip(-(rd * n).sum(2), 0, 1)
        e += atm * ((1 - ndv) ** 2.6 * (0.1 + 0.8 * smooth(-0.3, 0.5, sd)))[..., None]
        c += atm * (np.exp(-np.maximum(closest - 1, 0) / 0.035) * (b < 0) * (~hit) * 0.4)[..., None]
        c = mix(c, e, (np.clip((1 - closest) * 500, 0, 1) * (b < 0)).astype(np.float32)).astype(np.float32)

        rpx = H / 2 / (tf * np.sqrt(dist * dist - 1))
        spread = np.radians(2 + 13 * smooth(word("tilt", "early", 6.5) - CUT, DUR - CUT, v))
        fan = np.zeros((H, W), np.float32)
        for sign in (1, -1):
            a_mid = np.degrees(tilt) - 90 if sign > 0 else np.degrees(tilt) + 90
            for rr in (1.12, 1.22, 1.32):
                cv2.ellipse(fan, (W // 2, H // 2), (int(rpx * rr), int(rpx * rr)), 0, a_mid - np.degrees(spread),
                            a_mid + np.degrees(spread), 1.0 - (rr - 1.12) * 2, 1, cv2.LINE_AA)
        c += fan[..., None] * np.array([0.30, 0.55, 0.85], np.float32)
        for ang, col, th_, dash in ((np.radians(23.4), (0.75, 0.75, 0.75), 2, True), (tilt, (0.35, 0.72, 1.0), 4, False)):
            d = np.array([np.sin(ang), -np.cos(ang)])
            for sign in (1, -1):
                a0 = np.array([W / 2, H / 2]) + d * sign * rpx * 1.02
                for j in range(12):
                    if dash and j % 2:
                        continue
                    p = a0 + d * sign * rpx * 0.36 * j / 12
                    q = a0 + d * sign * rpx * 0.36 * (j + 1) / 12
                    cv2.line(c, tuple(p.astype(int).tolist()), tuple(q.astype(int).tolist()), col, th_, cv2.LINE_AA)
        return c

    def frame(self, t):
        a = smooth(CUT - 0.5, CUT + 0.5, t)
        if a <= 0:
            return self.horizon(t)
        if a >= 1:
            return self.globe(t)
        return mix(self.horizon(t), self.globe(t), float(a))
