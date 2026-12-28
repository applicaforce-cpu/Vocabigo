"""The world as a field of light: globe <-> flat map, with data layers on top."""
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from engine import africa
from engine.core import ROOT, ease
from engine.stage import Stage, camera, keys

AMBER = np.array((1.0, 0.56, 0.18))
BLUE = np.array((0.22, 0.50, 1.0))
TEAL = np.array((0.15, 0.85, 0.80))
RED = np.array((1.0, 0.14, 0.06))
CITY = dict(shanghai=(121.5, 31.2), singapore=(103.8, 1.3), colombo=(79.8, 6.9), suez=(32.5, 30), rotterdam=(4.5, 51.9),
            lagos=(3.4, 6.5), munich=(11.6, 48.1), mumbai=(72.9, 19), delhi=(77.2, 28.6), dhaka=(90.4, 23.8),
            london=(-0.1, 51.5), paris=(2.35, 48.9), newyork=(-74, 40.7), mexico=(-99, 19.4), saopaulo=(-46.6, -23.5),
            losangeles=(-118, 34), tokyo=(139.7, 35.7), manila=(121, 14.6), cairo=(31.2, 30), dubai=(55.3, 25.2),
            istanbul=(29, 41), jakarta=(106.8, -6.2), kinshasa=(15.3, -4.3), nairobi=(36.8, -1.3), bogota=(-74, 4.7),
            moscow=(37.6, 55.7), beijing=(116.4, 39.9), sydney=(151, -33.9), johannesburg=(28, -26.2))
SEA = [[(121.5, 31.2), (120, 22), (110, 10), (103.8, 1.3), (95, 6), (80, 5.5), (60, 12), (44, 12), (38, 20), (32.5, 30),
        (25, 34), (10, 37.5), (-6, 36), (-10, 43), (-4, 49), (4.5, 51.9)],
       [(121.5, 31.2), (140, 34), (170, 42), (190, 45), (220, 40), (242, 34)],
       [(4.5, 51.9), (-10, 49), (-40, 45), (-74, 40.7)],
       [(103.8, 1.3), (90, -5), (60, -25), (30, -37), (18, -36), (0, -10), (-18, 15), (-12, 36), (4.5, 51.9)],
       [(-74, 40.7), (-75, 25), (-80, 9), (-90, 5), (-110, 20), (-118, 34)],
       [(-46.6, -23.5), (-35, -8), (-25, 15), (-10, 43)],
       [(121.5, 31.2), (130, 15), (145, -10), (151, -33.9)]]
MIGRATION = [("lagos", "munich"), ("dhaka", "london"), ("mexico", "newyork"), ("manila", "losangeles"), ("cairo", "paris"),
             ("delhi", "london"), ("kinshasa", "paris"), ("bogota", "newyork"), ("jakarta", "sydney"), ("nairobi", "dubai"),
             ("mumbai", "dubai"), ("munich", "lagos"), ("dhaka", "tokyo"), ("saopaulo", "losangeles")]
TAX = [(a, b) for a in ("newyork", "london", "munich", "tokyo", "paris") for b in ("lagos", "dhaka", "kinshasa", "nairobi")
       ][::2]
R = 9.0


def sphere(lon, lat, radius=R, lon0=20.0):
    lo, la = np.radians(np.asarray(lon) - lon0), np.radians(np.asarray(lat))
    return np.stack([np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)], -1) * radius


def flat(lon, lat):
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    return np.stack([lon / 180 * 18, lat / 90 * 9, np.zeros_like(lon)], -1)


def world(lon, lat, m, lift=0.0):
    """m = 0 globe .. 1 flat map; lift raises above the surface."""
    m = np.asarray(m, float)[..., None] if np.ndim(m) else m
    s = sphere(lon, lat, R + np.asarray(lift)[..., None] if np.ndim(lift) else R + lift)
    f = flat(lon, lat)
    f[..., 2] += lift
    return s * (1 - m) + f * m


class Scene:
    def __init__(self, r):
        self.stage = Stage(r)
        self.aspect = r.w / r.h
        W, H = 2048, 1024
        admin = json.loads((ROOT / "assets/geo/admin.json").read_text())
        ids = Image.new("I", (W, H), 0)
        d = ImageDraw.Draw(ids)
        for i, c in enumerate(admin, 1):
            for ring in c["rings"]:
                d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in ring], fill=i)
        ids = np.array(ids)
        rng = np.random.default_rng(5)
        lat = np.arange(-56, 80, 0.62)
        lon = np.concatenate([np.arange(-180, 180, 0.62 / max(np.cos(np.radians(a)), 0.2)) for a in lat])
        lat = np.concatenate([np.full(len(np.arange(-180, 180, 0.62 / max(np.cos(np.radians(a)), 0.2))), a) for a in lat])
        k = ids[((90 - lat) / 180 * H).astype(int), ((lon + 180) / 360 * W).astype(int).clip(0, W - 1)]
        self.lon, self.lat, self.cid = lon[k > 0], lat[k > 0], k[k > 0]
        n = len(self.lon)
        self.rand = rng.random(n)
        hues = rng.random((len(admin) + 1, 3))
        palette = np.array([(1.0, 0.45, 0.2), (0.25, 0.6, 1.0), (0.2, 0.85, 0.65), (0.75, 0.45, 1.0), (1.0, 0.75, 0.3), (0.95, 0.35, 0.5)])
        self.country_col = palette[(hues[:, 0] * len(palette)).astype(int)][self.cid]
        names = [c["name"] for c in admin]
        cont = np.array([""] + [c["continent"] for c in admin])[self.cid]
        self.is_india = self.cid == names.index("India") + 1
        self.is_china = self.cid == names.index("China") + 1
        self.is_africa = cont == "Africa"
        nations, ids_a = africa.load()
        num = ids_a[((90 - self.lat) / 180 * H).astype(int), ((self.lon + 180) / 360 * W).astype(int).clip(0, W - 1)]
        self.af_num, self.n_af = num, len(nations)
        self.af_col = np.array([(0, 0, 0)] + [c["col"] for c in nations], float)[num]
        a, b, col, order = [], [], [], []
        for i, c in enumerate(nations):
            for ring in c["rings"]:
                v = flat(*np.array(ring + ring[:1], float).T)
                v[:, 2] = 0.24
                a.append(v[:-1]); b.append(v[1:])
                order.append(np.full(len(ring), i))
        self.af_a, self.af_b, self.af_order = np.concatenate(a), np.concatenate(b), np.concatenate(order)
        land = ndimage.binary_closing(ids_a > 0, iterations=2)          # the continent's outer edge only
        yy, xx = np.nonzero(land & ~ndimage.binary_erosion(land))
        lo, la = (xx + 0.5) / W * 360 - 180, 90 - (yy + 0.5) / H * 180
        self.rim = flat(lo, la)
        self.rim[:, 2] = 0.3
        self.rim_at = (np.arctan2(la - 2, lo - 18) / (2 * np.pi)) % 1
        c = np.load(ROOT / "assets/geo/cities.npz")["c"]
        self.cities = c[c[:, 2] > 60000]

    def arc(self, a, b, m, height=1.4, n=80):
        a, b = np.array(a, float), np.array(b, float)
        if b[0] - a[0] > 180:
            b[0] -= 360
        s = np.linspace(0, 1, n)
        lon = a[0] + (b[0] - a[0]) * s
        lat = a[1] + (b[1] - a[1]) * s
        span = np.hypot(*(b - a)) / 180
        return world(lon, lat, m, lift=np.sin(np.pi * s) * height * (0.35 + span))

    def flows(self, cam, t, u, m, routes, color, reveal, width=1.8, speed=0.28, height=1.4):
        heads, A, B, C = [], [], [], []
        for k, (a, b) in enumerate(routes):
            p = self.arc(a, b, m, height)
            n = int(len(p) * min(max(reveal * (1 + len(routes) * 0.06) - k * 0.06, 0), 1))
            if n < 2:
                continue
            A.append(p[:n - 1]); B.append(p[1:n])
            C.append(np.tile((*color, 0.55), (n - 1, 1)))
            for j in range(3):
                h = (t * speed + k * 0.137 + j / 3) % 1
                i = int(h * (len(p) - 1))
                for tail in range(6):
                    if 0 <= i - tail * 2 < n:
                        heads.append((*p[i - tail * 2], *color, 1.6 * (1 - tail / 6), 0.17 - tail * 0.018))
        if A:
            self.stage.lines(cam, np.concatenate(A), np.concatenate(B), np.concatenate(C), width)
        if heads:
            h = np.array(heads)
            self.stage.points(cam, h[:, :3], h[:, 3:7], h[:, 7])

    def render(self, t, p, dur):
        u = t / dur
        mode = p.get("mode", "cities")
        m0, m1 = p.get("morph", [1, 1])
        a, b = p.get("morph_at", [0.1, 0.55])
        stagger = np.clip((u - a) / max(b - a, 1e-3) * 1.5 - self.rand * 0.5, 0, 1)
        stagger = stagger * stagger * (3 - 2 * stagger)
        m = m0 + (m1 - m0) * stagger
        mm = m0 + (m1 - m0) * ease(u, a, b)
        ex, ey, ez, tx, ty = keys(p.get("cam", [[0, -4, -8, 27, 0, 0], [1, 3, -6, 23, 0, 0.5]]), u)
        cam = camera((ex, ey, ez), (tx, ty, 0), 42, self.aspect)
        self.stage.begin(t, glow=(0.030, 0.015, 0.012) if mode != "drought" else (0.05, 0.008, 0.004))

        pos = world(self.lon, self.lat, m)
        front = np.ones(len(pos))
        eye = np.array((ex, ey, ez))
        normal = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-6)
        facing = np.einsum("ij,ij->i", normal, eye - pos)
        front = np.where(np.broadcast_to(m, front.shape) < 0.5, np.clip(facing / 4 + 0.15, 0.04, 1), 1.0)
        col = np.tile(AMBER, (len(pos), 1))
        alpha = 0.40 + 0.12 * np.sin(t * 1.7 + self.rand * 40)
        size = np.full(len(pos), 0.115)
        if mode == "unify":
            k = np.clip(ease(u, *p.get("unify_at", [0.35, 0.8])) * 1.6 - (self.lon + 180) / 360 * 0.6, 0, 1)[:, None]
            col = self.country_col * (1 - k) + AMBER * k
            alpha = alpha + 0.35 * np.sin(np.pi * k[:, 0])
        elif mode == "seats":
            col = np.tile((0.30, 0.36, 0.55), (len(pos), 1))
            for mask, c, at in ((self.is_india, AMBER, p.get("india_at", 0.08)), (self.is_china, RED * 0.8 + 0.1, p.get("china_at", 0.62))):
                k = 1.0 if at < 0 else ease(u, at, at + 0.1)
                col[mask] = col[mask] * (1 - k) + np.array(c) * k
                alpha = np.where(mask, alpha + 0.45 * k, alpha)
                if m0 == m1 == 1:
                    pos[mask, 2] += 0.55 * k
            if "africa_at" in p:                      # country after country
                a0, a1 = p["africa_at"]
                when = a0 + (a1 - a0) * np.arange(self.n_af + 1) / self.n_af
                k = np.clip((u - when[self.af_num]) / 0.07, 0, 1) * (self.af_num > 0)
                col = col * (1 - k[:, None]) + self.af_col * k[:, None]
                alpha = alpha + 0.40 * k
                pos[:, 2] += 0.16 * k
        elif mode in ("cities", "routes", "migration", "tax", "drought", "capital"):
            col = np.tile((0.36, 0.52, 0.95), (len(pos), 1))
            alpha = alpha * 1.15
        if mode == "drought":
            d = np.hypot((self.lon - 45) * 0.8, self.lat - 12)
            k = np.clip(1 - d / (8 + 26 * ease(u, 0.08, 0.6)), 0, 1)[:, None]
            col = col * (1 - np.minimum(k * 2, 1)) + RED * np.minimum(k * 2, 1)
            alpha = alpha + 0.5 * k[:, 0]
        rgba = np.column_stack([col, alpha * front])
        self.stage.points(cam, pos, rgba, size)

        if mode == "seats" and "africa_at" in p:
            a0, a1 = p["africa_at"]
            shown = np.clip((u - (a0 + (a1 - a0) * self.af_order / self.n_af)) / 0.07, 0, 1)
            on = shown > 0
            if on.any():
                self.stage.lines(cam, self.af_a[on], self.af_b[on],
                                 np.column_stack([np.tile((0.95, 1.0, 0.95), (on.sum(), 1)), 0.55 * shown[on]]), 1.6)
            g0, g1 = p.get("union_at", [0.55, 0.75])
            sweep = ease(u, g0, g1) * 1.05
            edge = self.rim_at < sweep                 # one gold frame: many countries, one total
            if edge.any():
                self.stage.points(cam, self.rim[edge], (1.0, 0.74, 0.30, 0.95), 0.085)
        c = self.cities
        cm = mm
        if mode in ("cities", "seats", "capital", "migration"):
            cp = world(c[:, 0], c[:, 1], cm, lift=0.05)
            big = np.sqrt(c[:, 2] / c[:, 2].max())
            show = ease(u, 0.02, 0.5)
            a_ = np.clip(show * 1.4 - np.argsort(np.argsort(-c[:, 2])) / len(c) * 0.4, 0, 1)
            vis = 1.0 if cm > 0.5 else np.clip(np.einsum("ij,ij->i", cp, eye - cp) / 40, 0, 1)
            strength = {"cities": 1.0, "seats": 0.25, "capital": 0.5, "migration": 0.45}[mode]
            self.stage.points(cam, cp, np.column_stack([np.tile((1.0, 0.72, 0.40), (len(c), 1)), a_ * vis * strength]),
                              0.07 + 0.55 * big)
            if mode == "cities" and cm > 0.9:
                top = c[np.argsort(-c[:, 2])[:70]]
                base = world(top[:, 0], top[:, 1], 1.0)
                tip = base.copy()
                tip[:, 2] += np.sqrt(top[:, 2] / top[:, 2].max()) * 3.6 * ease(u, 0.25, 0.75)
                self.stage.lines(cam, base, tip, (*AMBER, 0.75), 4.0)
                self.stage.points(cam, tip, (1.0, 0.85, 0.6, 1.0), 0.22)
        reveal = ease(u, *p.get("flow_at", [0.12, 0.75]))
        if mode == "routes":
            legs = [(line[i], line[i + 1]) for line in SEA for i in range(len(line) - 1)]
            self.flows(cam, t, u, cm, legs, TEAL, reveal, 2.2, 0.55, 0.05)
        if mode == "migration":
            self.flows(cam, t, u, cm, [(CITY[x], CITY[y]) for x, y in MIGRATION], BLUE, reveal, 1.7, 0.22, 1.6)
        if mode == "tax":
            self.flows(cam, t, u, cm, [(CITY[x], CITY[y]) for x, y in TAX], AMBER, reveal, 1.7, 0.25, 1.8)
        if mode == "drought":
            self.flows(cam, t, u, cm, [((45, 12), (29, 41))], RED, ease(u, 0.3, 0.5), 2.4, 0.35, 2.2)
            self.flows(cam, t, u, cm, [((29, 41), (45, 12))], BLUE, ease(u, 0.55, 0.7) * (1 - ease(u, 0.8, 0.9)), 2.0, 0.35, 1.0)
        if mode == "capital":
            hubs = [CITY[x] for x in ("tokyo", "newyork", "saopaulo", "johannesburg", "delhi", "london", "sydney", "beijing", "lagos", "mexico", "moscow", "jakarta")]
            self.flows(cam, t, u, cm, [(h, CITY["istanbul"]) for h in hubs], AMBER, reveal, 2.0, 0.3, 1.9)
            cp = world(*[np.array([v]) for v in CITY["istanbul"]], cm, lift=0.1)
            pulse = (t * 0.6) % 1
            self.stage.points(cam, np.repeat(cp, 2, 0), np.array([(1, 0.8, 0.45, 1.5), (1, 0.6, 0.2, (1 - pulse) * 0.5)]),
                              np.array([0.7, 0.5 + 4 * pulse]), maxsize=260)
        return 0.0
