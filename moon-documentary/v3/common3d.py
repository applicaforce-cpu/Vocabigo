"""Camera and uniform helpers shared by the ray-marched worlds."""
import numpy as np
from scipy.interpolate import PchipInterpolator


def track(rows, x):
    """Smooth keyframes [[x, v1, v2, ...], ...] evaluated at x."""
    a = np.array(rows, float)
    if len(a) == 1:
        return a[0, 1:]
    return PchipInterpolator(a[:, 0], a[:, 1:], axis=0)(min(max(x, a[0, 0]), a[-1, 0]))


def camera(eye, look, fov):
    eye, look = np.array(eye, float), np.array(look, float)
    f = look - eye
    f /= np.linalg.norm(f)
    rt = np.cross([0, 1, 0], f)
    rt /= np.linalg.norm(rt)
    up = np.cross(f, rt)
    return dict(cam_pos=tuple(eye), cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f),
                tanf=float(np.tan(np.radians(fov) / 2)), aspect=16 / 9)


def put(prog, **kw):
    for k, v in kw.items():
        if k in prog:
            prog[k].value = v


def direction(az, el):
    az, el = np.radians(az), np.radians(el)
    return (float(np.sin(az) * np.cos(el)), float(np.sin(el)), float(np.cos(az) * np.cos(el)))


CAM_GLSL = """
uniform vec3 cam_pos, cam_r, cam_u, cam_f;
uniform float tanf, aspect, time;
vec3 camRay(vec2 uv){ vec2 s=(uv*2.-1.)*vec2(aspect,1.)*tanf; return normalize(cam_f+s.x*cam_r+s.y*cam_u); }
"""
