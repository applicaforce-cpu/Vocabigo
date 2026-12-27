"""Ilk 5 sn: sonen okyanus -> astronot yakin -> genis (mikro kesmeler; kamera shots.py'de)."""
from common import *
import astronaut, moon_ocean

DUR = duration("hook", 4.6)


class Scene:
    def __init__(self):
        self.a, self.m = astronaut.Scene(), moon_ocean.Scene()

    def frame(self, t):
        if t < 1.25:                                  # isigin sondugu an
            return self.m.frame(moon_ocean.T_GONE - 0.35 + t * 0.95)
        return self.a.frame(1.0 + (t - 1.25) * 1.1)
