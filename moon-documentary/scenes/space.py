"""Test 3a - uzaydan bakis: 3B donen Dunya, bagimsiz bulutlar, yorungedeki Ay ve yok olusu. (Olcek temsili.)"""
from common import *

DUR = duration("space", 6.5)
T_GONE = 2.0


def tex(name, alpha=False):
    a = cv2.imread(str(ROOT / "assets" / name), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    if alpha:
        return a[..., 3] if a.ndim == 3 and a.shape[2] == 4 else a[..., 0]
    return a[..., :3]


def norm(v):
    return v / np.linalg.norm(v)


class Scene:
    def __init__(self):
        self.day = tex("earth_atmos_2048.jpg")
        self.lights = tex("earth_lights_2048.png")
        self.clouds = tex("earth_clouds_1024.png", True)
        self.moon = tex("moon_1024.jpg")
        self.s1, self.p1 = starfield(51, 3200)
        self.sun = norm(np.array([-0.80, 0.25, 0.42]))

    def sample(self, t, n, spin):
        lon = np.arctan2(n[..., 0], n[..., 2]) / (2 * np.pi) + 0.5 + spin
        lat = 0.5 - np.arcsin(np.clip(n[..., 1], -1, 1)) / np.pi
        h, w = t.shape[:2]
        return remap(t, ((lon % 1) * (w - 1)).astype(np.float32), (lat * (h - 1)).astype(np.float32), cv2.BORDER_WRAP)

    def sphere(self, ro, rd, c, r):
        oc = (ro - c).astype(np.float32)
        b = rd @ oc
        cc = float(oc @ oc) - r * r
        disc = b * b - cc
        hit = (disc > 0) & (b < 0)
        th = -b - np.sqrt(np.maximum(disc, 0))
        n = (oc + rd * th[..., None]) / r
        closest = np.sqrt(np.maximum(float(oc @ oc) - b * b, 0))
        return hit, th, n, closest, b

    def frame(self, t):
        u = smooth(-0.5, DUR + 0.3, t)
        dive = smooth(T_GONE + 0.7, DUR + 0.6, t)
        ro = np.array([0.55 - 0.5 * u, 0.75 - 0.3 * u, 6.6 - 2.0 * u - 1.6 * dive])
        look = np.array([0.55 * (1 - dive), 0.05, 0])
        f = norm(look - ro)
        r = norm(np.cross(f, [0, 1, 0]))
        up = np.cross(r, f)
        tf = np.tan(np.radians(36) / 2)
        px = ((XX + 0.5) / W * 2 - 1) * tf * W / H
        py = (1 - (YY + 0.5) / H * 2) * tf
        rd = (f.astype(np.float32) + px[..., None] * r.astype(np.float32) + py[..., None] * up.astype(np.float32))
        rd /= np.linalg.norm(rd, axis=2, keepdims=True)
        sun = self.sun.astype(np.float32)

        c = (self.s1 * (0.75 + 0.25 * np.sin(t * 2.1 + self.p1)))[..., None] * np.array([1.0, 0.95, 0.9], np.float32)
        c = c + np.array([0.020, 0.010, 0.006], np.float32)

        hit, th, n, closest, b = self.sphere(ro, rd, np.zeros(3), 1.0)
        spin = 0.20 + t * 0.010
        sd = n @ sun
        day = smooth(-0.12, 0.30, sd)[..., None]
        dm = self.sample(self.day, n, spin)
        lt = self.sample(self.lights, n, spin)
        cl = self.sample(self.clouds, n, spin + t * 0.006)[..., None]
        lit = dm * (np.maximum(sd, 0)[..., None] * 1.25)
        night = dm * np.array([0.11, 0.08, 0.06], np.float32) + np.maximum(lt - 0.08, 0) * np.array([0.25, 0.62, 1.0], np.float32) * 1.4
        e = mix(night, lit, day)
        e = mix(e, np.array([0.95, 0.96, 0.97], np.float32) * (np.maximum(sd, 0) * 1.05 + 0.025)[..., None], cl * 0.75)
        ndv = np.clip(-(rd * n).sum(2), 0, 1)
        atm = np.array([1.0, 0.55, 0.22], np.float32)
        e += atm * ((1 - ndv) ** 2.6 * (0.10 + 0.9 * smooth(-0.3, 0.5, sd)))[..., None]
        halo = np.exp(-np.maximum(closest - 1, 0) / 0.035) * (b < 0) * (~hit)
        nl = norm(np.array([-0.8, 0.3, 0.1])).astype(np.float32)
        c += atm * (halo * (0.20 + 0.45 * smooth(-200, 300, W / 2 - XX)))[..., None]
        cover = np.clip((1.0 - closest) * 500, 0, 1) * (b < 0)
        c = mix(c, e, cover.astype(np.float32))

        # Ay yorungesi (olcek temsili)
        R = 2.15
        ang = 0.62 + t * 0.085
        mp = np.array([R * np.sin(ang), 0.30, R * np.cos(ang)])
        k = np.arange(0, 2 * np.pi, 0.006)
        orb = np.stack([R * np.sin(k), np.full_like(k, 0.30), R * np.cos(k)], 1) - ro
        z = orb @ f
        sx = ((orb @ r) / (z * tf * W / H) + 1) * W / 2
        sy = (1 - (orb @ up) / (z * tf)) * H / 2
        lay = np.zeros((H, W), np.float32)
        dist = np.linalg.norm(orb, axis=1)
        for i in range(len(k)):
            if z[i] <= 0.1 or not (0 <= sx[i] < W and 0 <= sy[i] < H) or (i // 9) % 2:
                continue
            x, y = int(sx[i]), int(sy[i])
            if hit[y, x] and th[y, x] < dist[i]:
                continue
            cv2.circle(lay, (x, y), 1, 1.0, -1, cv2.LINE_AA)
        flash = np.exp(-max(t - T_GONE, 0) * 2.2) * (t >= T_GONE)
        c += (lay * (0.22 + 0.45 * flash) * (1 - 0.6 * dive))[..., None] * np.array([1.0, 0.82, 0.62], np.float32)

        if t < T_GONE + 0.05:
            mhit, mth, mn, mclose, mb = self.sphere(ro, rd, mp, 0.27)
            msd = mn @ self.sun.astype(np.float32)
            m = self.sample(self.moon, mn, 0.0) * (np.maximum(msd, 0) * 1.35 + 0.025)[..., None]
            front = mhit & (~hit | (mth < th))
            a = np.clip((0.27 - mclose) * 500, 0, 1) * front
            c = mix(c, m, a.astype(np.float32))
        if t >= T_GONE:                                # patlama yok, parcacik yok: yalnizca yoklugu isaretle
            v = mp - ro
            z = v @ f
            x = ((v @ r) / (z * tf * W / H) + 1) * W / 2
            y = (1 - (v @ up) / (z * tf)) * H / 2
            rad = 0.27 / (z * tf) * H / 2
            d = np.hypot(XX - x, YY - y)
            ring = np.exp(-((d - rad) / 1.6) ** 2) * (np.sin(np.arctan2(YY - y, XX - x) * 22) > 0)
            c += (ring * 0.55 * smooth(T_GONE + 0.25, T_GONE + 0.8, t) * (1 - dive))[..., None]
        return c.astype(np.float32)
