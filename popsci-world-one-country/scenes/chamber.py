"""World parliament: one thousand seats, filled by population share."""
import numpy as np
from engine import africa
from engine.core import ease
from engine.stage import Stage, camera, keys

GROUPS = [(177, (1.0, 0.55, 0.15)), (172, (1.0, 0.22, 0.12)), (186, (0.15, 0.85, 0.75)), (465, (0.30, 0.52, 1.0))]


class Scene:
    def __init__(self, r):
        self.stage = Stage(r)
        self.aspect = r.w / r.h
        rows = 20
        radii = np.linspace(6.0, 17.0, rows)
        counts = np.floor(radii / radii.sum() * 1000).astype(int)
        counts[-1] += 1000 - counts.sum()
        seats = []
        for i, (rad, n) in enumerate(zip(radii, counts)):
            a = np.linspace(-1.92, 1.92, n)
            seats += [(rad * np.sin(x), 0.12 * i ** 1.35 * 0.55, -rad * np.cos(x), x, rad) for x in a]
        s = np.array(seats)
        self.seats = s[np.lexsort((s[:, 4], s[:, 3]))]       # sweep left to right: wedges per bloc
        self.group = np.repeat(np.arange(4), [g[0] for g in GROUPS])
        self.col = np.array([g[1] for g in GROUPS])[self.group]
        self.col[self.group == 2] = africa.seats(186)        # many countries, not one bloc
        self.rand = np.random.default_rng(2).random(1000)

    def render(self, t, p, dur):
        u = t / dur
        ex, ey, ez, ty, tz = keys(p.get("cam", [[0, -14, 14, 12, 0, -8], [1, 6, 10, 9, 0, -9]]), u)
        cam = camera((ex, ey, ez), (0, ty, tz), 48, self.aspect)
        self.stage.begin(t, glow=(0.045, 0.026, 0.012), horizon=0.55)
        lit = np.zeros(1000)
        order = np.arange(1000) / 1000
        for g, at in enumerate(p.get("fill_at", [-1, -1, -1, -1])):
            m = self.group == g
            if at >= 0:
                start = order[m].min()
                lit[m] = np.clip((ease(u, at, at + 0.14) * (order[m].max() - start + 0.02) - (order[m] - start)) * 60, 0, 1)
            elif at == -2:
                lit[m] = 1
        dim = p.get("dim", 0.16)
        col = self.col * lit[:, None] + np.array((0.45, 0.50, 0.66)) * (1 - lit[:, None])
        alpha = dim + (1.15 - dim) * lit
        if p.get("dispute"):                          # two halves flare against each other
            beat = 0.5 + 0.5 * np.sin(t * 2.4)
            half = self.seats[:, 3] < 0
            alpha = alpha * np.where(half, 0.55 + 0.9 * beat, 0.55 + 0.9 * (1 - beat))
        base = self.seats[:, :3]
        rise = lit * 0.35 * np.sin(np.pi * np.clip(lit, 0, 1)) + 0.04 * np.sin(t * 2 + self.rand * 30)
        top = base + np.column_stack([np.zeros(1000), 0.34 + rise, np.zeros(1000)])
        self.stage.lines(cam, base, top, np.column_stack([col, alpha * 0.7]), 5.0)
        self.stage.points(cam, top + (0, 0.16, 0), np.column_stack([col, alpha]), 0.24)
        self.stage.points(cam, base * (1, -1, 1) - (0, 0.4, 0), np.column_stack([col, alpha * 0.10]), 0.6)
        # podium, floor rings and the ribs of the dome
        ang = np.linspace(0, 2 * np.pi, 97)
        ring = lambda rad, y: np.column_stack([rad * np.sin(ang), np.full(97, y), -rad * np.cos(ang)])
        for rad, a_ in ((1.6, 0.9), (3.2, 0.4), (5.0, 0.22), (18.4, 0.3)):
            c = ring(rad, 0.0)
            self.stage.lines(cam, c[:-1], c[1:], (1.0, 0.68, 0.32, a_), 2.0)
        self.stage.points(cam, np.array([(0, 0.9, 0), (0, 2.0, 0)]), np.array([(1, 0.9, 0.7, 1.6), (1, 0.7, 0.35, 0.35)]),
                          np.array([0.8, 3.6]), maxsize=240)
        for az in np.linspace(0, 2 * np.pi, 33)[:-1]:
            el = np.linspace(0.25, 1.52, 24)
            rib = np.column_stack([20 * np.cos(el) * np.sin(az), 16 * np.sin(el) - 2, -20 * np.cos(el) * np.cos(az) - 4])
            self.stage.lines(cam, rib[:-1], rib[1:], (0.45, 0.55, 0.9, 0.11), 1.6)
        mote = np.random.default_rng(4).uniform((-16, 0, -18), (16, 12, 6), (500, 3))
        mote[:, 1] = (mote[:, 1] + t * 0.25) % 12
        self.stage.points(cam, mote, (1.0, 0.7, 0.35, 0.25), 0.05)
        return 0.0
