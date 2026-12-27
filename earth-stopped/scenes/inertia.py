"""Scene: inertia, side view. The ground and everything on it travel east together; the ground stops.

params: stop = fraction of the shot at which the ground halts.
"""
import numpy as np
from engine.stage import Stage, camera


class Scene:
    def __init__(self, r):
        self.r, self.stage = r, Stage(r)
        rng = np.random.default_rng(5)
        self.air = np.column_stack([rng.uniform(-30, 30, 2600), rng.uniform(0.2, 9.5, 2600), rng.uniform(-7, 4, 2600)])
        self.items = self.build(rng)

    @staticmethod
    def build(rng):
        def box(x, y, z, w, h, d, n):
            p = rng.uniform(-0.5, 0.5, (n, 3)) * [w, h, d]
            f = rng.integers(0, 3, n)
            p[np.arange(n), f] = np.sign(p[np.arange(n), f]) * np.array([w, h, d])[f] / 2
            return p + [x, y, z]

        def ball(x, y, z, r, n):
            p = rng.standard_normal((n, 3))
            return p / np.linalg.norm(p, axis=1)[:, None] * r + [x, y, z]

        items = []
        for x in (-7.5, 6.0):                                             # two cars
            pts = np.vstack([box(x, 0.75, 0, 3.6, 0.8, 1.6, 700), box(x - 0.3, 1.5, 0, 1.9, 0.7, 1.5, 350),
                             ball(x - 1.2, 0.35, 0.8, 0.36, 90), ball(x + 1.2, 0.35, 0.8, 0.36, 90)])
            items.append((pts, (0.35, 0.75, 1.5), x))
        for x in (-2.6, -0.9, 1.6):                                       # people
            pts = np.vstack([box(x, 1.25, 0.6, 0.55, 1.0, 0.35, 220), ball(x, 2.05, 0.6, 0.24, 90),
                             box(x - 0.15, 0.4, 0.6, 0.18, 0.8, 0.2, 80), box(x + 0.15, 0.4, 0.6, 0.18, 0.8, 0.2, 80)])
            items.append((pts, (1.6, 0.85, 0.35), x))
        for x, y in ((11.0, 0.45), (11.6, 0.45), (11.3, 1.15), (-12, 0.45)):   # loose cargo
            items.append((box(x, y, 0.2, 0.6, 0.6, 0.6, 170), (1.4, 1.2, 0.9), x))
        return items

    def render(self, t, p, dur):
        s, r = self.stage, self.r
        u = min(max(t / dur, 0), 1)
        ts = p.get("stop", 0.5) * dur
        v = 3.2
        ground = v * min(t, ts)                       # where the ground is
        after = max(t - ts, 0.0)
        cx = ground + (v * after * 0.55)              # camera drifts after the objects
        eye = (cx - 6 + 8 * u, 4.2 + 1.2 * np.sin(u * 2.5), 21 - 3.5 * u)
        cam = camera(eye, (cx + 1.0 + 2 * u, 2.6, 0), 40, r.w / r.h)
        s.begin(t, glow=(0.04, 0.02, 0.012) if t < ts else (0.09, 0.028, 0.008), horizon=0.42)
        xs = np.arange(np.floor((cx - ground - 45) / 2) * 2, cx - ground + 45, 2.0) + ground
        a = np.stack([xs, np.zeros_like(xs), np.full_like(xs, 5.0)], 1)
        b = np.stack([xs, np.zeros_like(xs), np.full_like(xs, -9.0)], 1)
        gcol = [0.20, 0.32, 0.65, 0.55] if t < ts else [0.55, 0.18, 0.08, 0.7]
        s.lines(cam, a, b, np.tile(gcol, (len(xs), 1)), 2.0)
        za = np.array([[cx - 45, 0, z] for z in (-9, -5, -1.2, 1.4, 5)], float)
        s.lines(cam, za, za + [90, 0, 0], np.tile(gcol, (5, 1)), 2.0)
        # air: keeps its speed, and is wrapped around the camera so it never runs out
        air = self.air.copy()
        air[:, 0] = (air[:, 0] + v * t - cx + 30) % 60 - 30 + cx
        tail = air - [0.20 + (0.55 if t >= ts else 0.0), 0, 0]
        al = 0.30 + 0.35 * (t >= ts)
        s.lines(cam, tail, air, np.tile([0.45, 0.62, 1.0, al], (len(air), 1)), 2.0)
        s.points(cam, air, np.array([0.55, 0.72, 1.0, al]), 0.05)
        for i, (pts, color, x0) in enumerate(self.items):
            moved = v * t
            q = pts.copy()
            if after > 0:                              # no longer carried: slides on, tumbling upward
                k = np.clip(after * 1.6 - (i % 4) * 0.12, 0, None)
                ang = -min(k * 0.35, 1.3) * (1 + 0.3 * (i % 3))
                c = q.mean(0)
                R = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
                q = (q - c) @ R.T + c
                q[:, 1] += 0.9 * np.sin(min(after * (0.5 + 0.12 * (i % 3)), np.pi / 1.6)) * (1 + (i % 3))
            q[:, 0] += moved
            s.points(cam, q, np.array([*color, 0.85]), 0.085, hard=0.4)
            if after > 0:
                c = q.mean(0)
                s.lines(cam, np.array([c - [min(after * 2.5, 3.5), 0, 0]]), np.array([c]), np.array([[*color, 0.55]]), 4.0)
        return 0.6 * np.exp(-after * 5) if after > 0 else 0.0
