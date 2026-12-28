"""Shared look for the data scenes: deep-navy backdrop, glowing points and lines, perspective camera."""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL

BG_FS = """
#version 410
in vec2 uv; out vec4 o;
uniform vec3 glow; uniform float time, horizon;
""" + NOISE_GLSL + """
void main(){
  vec2 p=uv-vec2(0.5,horizon);
  vec3 c=mix(vec3(0.0030,0.0065,0.020),vec3(0.0008,0.0016,0.006),smoothstep(0.0,0.7,abs(p.y)));
  c+=glow*exp(-dot(p*vec2(1.0,2.6),p*vec2(1.0,2.6))*3.2)*(0.75+0.5*noise(vec3(uv*vec2(5.,9.),time*0.15)));
  vec2 s=uv*vec2(192.,108.)+vec2(time*0.25,0.); float h=hash(vec3(floor(s),3.));
  if(h>0.985) c+=vec3(0.35,0.45,0.7)*smoothstep(0.12,0.,length(fract(s)-0.5))*(h-0.985)*20.;
  o=vec4(c,1.);
}
"""
POINT_VS = """
#version 410
in vec3 pos; in vec4 col; in float size;
uniform mat4 mvp; uniform float focal, maxsize; out vec4 c;
void main(){
  vec4 p=mvp*vec4(pos,1.); gl_Position=p; c=col;
  float px=size*focal/max(p.w,0.3);
  c.a*=min(px,1.0);                       // sub-pixel dots fade instead of shimmering
  gl_PointSize=clamp(px,1.0,maxsize);
}
"""
POINT_FS = """
#version 410
in vec4 c; out vec4 o; uniform float hard;
void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q);
  float a=mix(exp(-r*3.2), smoothstep(1.0,0.45,r), hard);
  o=vec4(c.rgb*c.a*a,1.); }
"""
LINE_VS = """
#version 410
in vec2 corner; in vec3 a, b; in vec4 col;
uniform mat4 mvp; uniform vec2 res; uniform float width; out float side; out vec4 c;
void main(){
  vec4 A=mvp*vec4(a,1.), B=mvp*vec4(b,1.);
  if(A.w<0.3||B.w<0.3){ gl_Position=vec4(2.,2.,2.,1.); side=0.; c=vec4(0.); return; }
  vec2 d=B.xy/B.w*res-A.xy/A.w*res; d=length(d)>1e-4?normalize(d):vec2(1,0);
  vec4 P=mix(A,B,corner.x);
  P.xy+=(vec2(-d.y,d.x)*corner.y+d*(corner.x*2.-1.)*0.35)*width/res*2.*P.w*0.5;
  gl_Position=P; side=corner.y; c=col;
}
"""
LINE_FS = """
#version 410
in float side; in vec4 c; out vec4 o;
void main(){ o=vec4(c.rgb*c.a*exp(-side*side*4.0),1.); }
"""


def camera(eye, target, fov_deg, aspect, roll=0.0):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    r, u = r * np.cos(roll) + u * np.sin(roll), u * np.cos(roll) - r * np.sin(roll)
    V = np.eye(4)
    V[0, :3], V[1, :3], V[2, :3] = r, u, -f
    V[:3, 3] = -V[:3, :3] @ eye
    t = 1 / np.tan(np.radians(fov_deg) / 2)
    n, far = 0.2, 500.0
    P = np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (far + n) / (n - far), 2 * far * n / (n - far)], [0, 0, -1, 0]])
    return (P @ V).T.astype("f4"), t


def keys(table, u):
    """Smoothly interpolate [[u, v1, v2, ...], ...] rows at u in 0..1."""
    from scipy.interpolate import PchipInterpolator
    a = np.array(table, float)
    if len(a) == 1:
        return a[0, 1:]
    return PchipInterpolator(a[:, 0], a[:, 1:], axis=0)(min(max(u, a[0, 0]), a[-1, 0]))


class Stage:
    MAXP, MAXL = 260000, 60000

    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        self.bg = r.program(FULLSCREEN_VS, BG_FS)
        self.pp = r.program(POINT_VS, POINT_FS)
        self.lp = r.program(LINE_VS, LINE_FS)
        self.pbuf = ctx.buffer(reserve=self.MAXP * 32)
        self.pvao = ctx.vertex_array(self.pp, [(self.pbuf, "3f 4f 1f", "pos", "col", "size")])
        corner = ctx.buffer(np.array([0, -1, 1, -1, 0, 1, 1, 1], "f4").tobytes())
        self.lbuf = ctx.buffer(reserve=self.MAXL * 40)
        self.lvao = ctx.vertex_array(self.lp, [(corner, "2f", "corner"), (self.lbuf, "3f 3f 4f/i", "a", "b", "col")])

    def begin(self, time, glow=(0.035, 0.018, 0.012), horizon=0.5):
        r, ctx = self.r, self.r.ctx
        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.bg["glow"].value = tuple(glow)
        self.bg["time"].value = time
        self.bg["horizon"].value = horizon
        r.fullscreen(self.bg)
        ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        ctx.blend_func = moderngl.ONE, moderngl.ONE

    def points(self, cam, pos, col, size, hard=0.0, maxsize=60.0):
        mvp, t = cam
        n = min(len(pos), self.MAXP)
        if not n:
            return
        data = np.empty((n, 8), "f4")
        data[:, :3], data[:, 3:7], data[:, 7] = pos[:n], col[:n] if np.ndim(col) == 2 else col, \
            size[:n] if np.ndim(size) == 1 else size
        self.pbuf.write(data.tobytes())
        self.pp["mvp"].write(mvp.tobytes())
        self.pp["focal"].value = float(t * self.r.h / 2)
        self.pp["maxsize"].value = maxsize
        self.pp["hard"].value = hard
        self.pvao.render(moderngl.POINTS, vertices=n)

    def lines(self, cam, a, b, col, width=2.0):
        n = min(len(a), self.MAXL)
        if not n:
            return
        data = np.empty((n, 10), "f4")
        data[:, :3], data[:, 3:6], data[:, 6:] = a[:n], b[:n], col[:n] if np.ndim(col) == 2 else col
        self.lbuf.write(data.tobytes())
        self.lp["mvp"].write(cam[0].tobytes())
        self.lp["res"].value = (float(self.r.w), float(self.r.h))
        self.lp["width"].value = width
        self.lvao.render(moderngl.TRIANGLE_STRIP, instances=n)
