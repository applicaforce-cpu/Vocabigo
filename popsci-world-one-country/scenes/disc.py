"""Scene: the Sun's visible disc growing back from its centre (the return of the light).

Same picture and parameters as `sun` with view "white", but one continuous glow follows the growing edge,
so no faint ring of the still-dark limb shows around it.
"""
import re
import scenes.sun as sun

_old = re.search(r"    col\+=vec3\(1\.0,0\.62,0\.28\)\*halo.*?\n    if\(grow<1\.\).*?\n", sun.FS, re.S).group(0)
_new = """    float gx=max(r-min(grow,1.),0.);
    col+=vec3(1.0,0.62,0.28)*(exp(-gx*5.)*0.30+exp(-gx*1.3)*0.10)*(1.-disc*lit)*life*glare*smoothstep(0.02,0.35,grow);
"""
FS = sun.FS.replace(_old, _new)


class Scene(sun.Scene):
    def __init__(self, r):
        keep, sun.FS = sun.FS, FS
        try:
            super().__init__(r)
        finally:
            sun.FS = keep
