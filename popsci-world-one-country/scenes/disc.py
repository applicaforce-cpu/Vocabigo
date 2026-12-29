"""Scene: the Sun's visible disc growing back from its centre (the return of the light).

Same picture and parameters as `sun` with view "white", but one continuous glow follows the growing edge,
so no faint ring of the still-dark limb shows around it.
"""
import re
import numpy as np
from engine.core import ease
import scenes.sun as sun

_old = re.search(r"    col\+=vec3\(1\.0,0\.62,0\.28\)\*halo.*?\n    if\(grow<1\.\).*?\n", sun.FS, re.S).group(0)
_new = """    float gx=max(r-min(grow,1.),0.);
    col+=vec3(1.0,0.62,0.28)*(exp(-gx*5.)*0.30+exp(-gx*1.3)*0.10)*(1.-disc*lit)*life*glare*smoothstep(0.0,0.05,grow);
"""
FS = sun.FS.replace(_old, _new)


class Scene(sun.Scene):
    def __init__(self, r):
        keep, sun.FS = sun.FS, FS
        try:
            super().__init__(r)
        finally:
            sun.FS = keep

    def render(self, t, p, dur):
        """spark_at [a, b, c]: a point of light from a, still tiny at b, the full disc at c (seconds)."""
        if "spark_at" in p:
            a, b, c = p["spark_at"]
            g = 0.0 if t < a else 0.03 + 0.04 * min((t - a) / (b - a), 1.0) + 0.93 * ease(t, b, c)
            tau = 1 - float(np.sqrt(max(1 - g * g, 0.0)))
            p = {**p, "grow_at": [t - tau, t - tau + 1.0]}
        return super().render(t, p, dur)
