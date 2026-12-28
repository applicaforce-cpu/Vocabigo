"""Scene: real archive video, graded in linear light, with the Sun under our control.

clip: name in projects/*/footage/<clip>.mp4 · start: seconds into the clip · speed
light: 1 = as filmed, 0 = the same place with no Sun (day-for-night) · off_at / on_at: seconds, 2.32 s like the real thing
exposure, sat, warm, contrast: grade · push: [zoom0, zoom1] · pan: [dx, dy] · sky: brightness of added stars (static sky shots only)
"""
import subprocess
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D img; uniform vec2 shift, sky; uniform float zoom, time, light, exposure, sat, warm, contrast, glow, stars, gain, dim; uniform vec3 point;
""" + NOISE_GLSL + """
void main(){
  vec2 q=(uv-0.5)/zoom+0.5+shift; q.y=1.-q.y;
  vec3 s=texture(img,q).rgb;
  vec3 c=pow(s,vec3(2.0));
  float l=dot(c,vec3(0.25,0.65,0.10));
  c=mix(vec3(l),c,sat); c*=mix(vec3(0.86,0.97,1.16),vec3(1.12,1.0,0.82),warm);
  c=pow(max(c,0.)*exposure/0.18,vec3(contrast))*0.18;
  // without the Sun: starlight level, blue, soft; only things that shine by themselves keep their brightness
  float lamp=smoothstep(0.55,0.95,s.r)*smoothstep(0.02,0.30,s.r-s.b)*glow;
  vec3 n=pow(vec3(l),vec3(0.80))*vec3(0.36,0.50,0.86)*0.26*dim+c*0.055*dim;
  n=mix(n,c*1.1,lamp);
  c=mix(n,c,light);
  if(stars>0.){ float up=smoothstep(sky.x,sky.x+sky.y,uv.y); vec2 g=uv*vec2(230.,130.); vec2 f=floor(g); float h=hash(vec3(f,2.));
    if(h>0.972) c+=vec3(0.8,0.88,1.)*smoothstep(0.16,0.,length(fract(g)-0.5))*(h-0.972)*26.*up*stars*(1.-light); }
  if(point.z>0.){ vec2 d=(uv-point.xy)*vec2(16./9.,1.); float r=length(d); c+=vec3(1.0,0.90,0.74)*point.z*(exp(-r*r*9.e4)*3.0+exp(-r*170.)*0.35); }
  o=vec4(c*gain,1.);
}
"""
FPS = 30


class Reader:
    def __init__(self, path, start, speed, w, h):
        self.n, self.w, self.h = -1, w, h
        vf = (f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}")
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{start}", "-i", str(path), "-an", "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None

    def frame(self, n):
        while self.n < n:
            b = self.p.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3:
                raise RuntimeError(f"clip ran out of frames at {self.n}")
            self.last, self.n = b, self.n + 1
        return self.last

    def close(self):
        self.p.kill()
        self.p.stdout.close()
        self.p.wait()


class Scene:
    W, H = 1920, 1080

    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.tex = r.ctx.texture((self.W, self.H), 3)
        self.tex.repeat_x = self.tex.repeat_y = False
        self.key, self.reader, self.first = None, None, 0

    def render(self, t, p, dur):
        r, n = self.r, int(round(t * FPS))
        speed = p.get("speed", 1.0)
        key = (p["clip"], p.get("start", 0.0), speed, round(dur, 3))
        if key != self.key or n - self.first < self.reader.n or n - self.first > self.reader.n + 90:
            if self.reader:
                self.reader.close()
            path = next((ROOT / "projects").glob(f"*/footage/{p['clip']}.mp4"))
            self.first = n
            self.reader = Reader(path, p.get("start", 0.0) + n / FPS * speed, speed, self.W, self.H)
            self.key = key
        self.tex.write(self.reader.frame(n - self.first))
        light, u = p.get("light", 1.0), t / dur
        if "off_at" in p:
            light *= (1 - min(max((t - p["off_at"]) / 2.32, 0.0), 1.0)) ** 2
        if "on_at" in p:
            light = 1 - (1 - min(max((t - p["on_at"]) / 2.32, 0.0), 1.0)) ** 2
        z0, z1 = p.get("push", [1.02, 1.06])
        dx, dy = p.get("pan", [0.0, 0.0])
        zoom = z0 + (z1 - z0) * u
        lim = 0.5 - 0.5 / zoom
        shift = (float(np.clip(dx * (u - 0.5), -lim, lim)), float(np.clip(dy * (u - 0.5), -lim, lim)))
        put = dict(img=0, shift=shift, zoom=zoom, time=t, light=float(light), exposure=p.get("exposure", 1.0), dim=float(p.get("dim", 1.0)), sat=p.get("sat", 0.92),
                   warm=p.get("warm", 0.5), contrast=p.get("contrast", 1.08), glow=p.get("glow", 0.0), stars=float(p.get("stars", 0.0)),
                   sky=tuple(p.get("sky", [0.6, 0.15])), gain=p.get("gain", 1.0) * (1 - 0.985 * ease(t, *p["out_at"]) if "out_at" in p else 1.0),
                   point=tuple(p.get("point", [0.0, 0.0, 0.0])))
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.tex.use(0)
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        r.fullscreen(self.prog)
        return 0.0
