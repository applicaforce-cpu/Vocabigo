"""One hundred units of the world's wealth, shared as the World Inequality Report 2026 describes."""
import numpy as np
from engine.core import ease
from engine.stage import Stage, camera, keys

SHARES = [(-9.0, 10, 75, (1.0, 0.60, 0.16)), (0.0, 40, 23, (0.55, 0.62, 0.85)), (9.0, 50, 2, (0.15, 0.85, 0.78))]


class Scene:
    def __init__(self, r):
        self.stage = Stage(r)
        self.aspect = r.w / r.h
        rng = np.random.default_rng(8)
        per = 130
        cube = rng.uniform(-0.5, 0.5, (100, per, 3))
        face = rng.integers(0, 3, (100, per))
        np.put_along_axis(cube, face[..., None], np.sign(np.take_along_axis(cube, face[..., None], 2)) * 0.5, 2)
        self.cube = cube * 0.62
        i = np.arange(100)                                      # the single central pile
        self.pile = np.column_stack([(i % 5 - 2) * 0.7, (i // 25) * 0.7 + 0.35, (i // 5 % 5 - 2) * 0.7])
        dest, col = [], []
        for x, _, units, c in SHARES:
            for k in range(units):
                dest.append((x + (k % 3 - 1) * 0.7, (k // 9) * 0.7 + 0.35, (k // 3 % 3 - 1) * 0.7))
                col.append(c)
        self.dest, self.col = np.array(dest), np.array(col)
        self.delay = rng.random(100)
        people = []
        for x, n, _, c in SHARES:                               # 100 people: 10, 40, 50
            for k in range(n):
                cols = 5 if n == 10 else 10
                people.append((x + (k % cols - (cols - 1) / 2) * 0.55, 0.12, 2.4 + (k // cols) * 0.6, *c))
        self.people = np.array(people)

    def render(self, t, p, dur):
        u = t / dur
        a, b = p.get("split_at", [0.2, 0.6])
        k = np.clip((u - a) / (b - a) * 1.7 - self.delay * 0.7, 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        centre = self.pile * (1 - k) + self.dest * k
        centre[:, 1] += np.sin(np.pi * k[:, 0]) * (3 + 3 * self.delay)
        ex, ey, ez, ty = keys(p.get("cam", [[0, -13, 9, 17, 2.5], [0.6, 1, 7, 21, 3], [1, 8, 5, 17, 3]]), u)
        cam = camera((ex, ey, ez), (0, ty, 0), 46, self.aspect)
        self.stage.begin(t, glow=(0.035, 0.020, 0.010), horizon=0.4)
        gold = np.array((1.0, 0.68, 0.28))
        col = gold * (1 - k) + self.col * k
        pts = (centre[:, None, :] + self.cube).reshape(-1, 3)
        rgba = np.column_stack([np.repeat(col, self.cube.shape[1], 0), np.full(len(pts), 0.55)])
        self.stage.points(cam, pts, rgba, 0.075)
        self.stage.points(cam, pts[::3] * (1, -1, 1), rgba[::3] * (1, 1, 1, 0.14), 0.12)
        show = ease(u, 0.02, 0.2)
        pp = self.people
        bob = np.sin(t * 2 + np.arange(100)) * 0.03
        head = pp[:, :3] + np.column_stack([np.zeros(100), bob + 0.28, np.zeros(100)])
        self.stage.lines(cam, pp[:, :3], head, np.column_stack([pp[:, 3:], np.full(100, 0.9 * show)]), 7.0)
        self.stage.points(cam, head + (0, 0.14, 0), np.column_stack([pp[:, 3:], np.full(100, show)]), 0.2)
        g = np.arange(-24, 25, 3.0)
        z = np.zeros(len(g))
        self.stage.lines(cam, np.column_stack([g, z, z - 14]), np.column_stack([g, z, z + 14]), (0.12, 0.22, 0.55, 0.18), 1.2)
        return 0.0
