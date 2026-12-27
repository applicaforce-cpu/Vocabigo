"""Renderer shared with the "one country" film (popsci-world-one-country/engine/core.py): HDR target, bloom, ACES grade."""
import sys
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).resolve().parents[1]

FULLSCREEN_VS = """
#version 410
in vec2 in_pos; out vec2 uv;
void main(){ uv = in_pos*0.5+0.5; gl_Position = vec4(in_pos,0.,1.); }
"""

NOISE_GLSL = """
float hash(vec3 p){ p=fract(p*0.3183099+0.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=0.5,s=0.; for(int i=0;i<5;i++){ s+=a*noise(p); p=p*2.03+1.7; a*=0.5; } return s; }
"""


class Renderer:
    def __init__(self, w=1920, h=1080):
        self.w, self.h = w, h
        # Linux servers need EGL; Windows and macOS use their native OpenGL.
        kw = {"backend": "egl"} if sys.platform.startswith("linux") else {}
        self.ctx = moderngl.create_standalone_context(require=410, **kw)
        self.quad = self.ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self.hdr = self.ctx.texture((w, h), 4, dtype="f2")
        self.depth = self.ctx.depth_renderbuffer((w, h))
        self.scene_fbo = self.ctx.framebuffer([self.hdr], self.depth)
        self.out_fbo = self.ctx.framebuffer([self.ctx.texture((w, h), 3)])
        self.bright = self.program(FULLSCREEN_VS, """
            #version 410
            in vec2 uv; out vec4 o; uniform sampler2D t;
            void main(){ vec3 c=texture(t,uv).rgb; float l=max(c.r,max(c.g,c.b));
              o=vec4(isnan(l)?vec3(0.):clamp(c,0.,20.)*smoothstep(0.55,1.4,l),1.); }""")
        self.blur = self.program(FULLSCREEN_VS, """
            #version 410
            in vec2 uv; out vec4 o; uniform sampler2D t; uniform vec2 d;
            void main(){ vec3 c=texture(t,uv).rgb*0.227;
              c+=(texture(t,uv+d*1.385).rgb+texture(t,uv-d*1.385).rgb)*0.316;
              c+=(texture(t,uv+d*3.231).rgb+texture(t,uv-d*3.231).rgb)*0.070;
              o=vec4(c,1.); }""")
        self.final = self.program(FULLSCREEN_VS, """
            #version 410
            in vec2 uv; out vec4 o;
            uniform sampler2D t,b1,b2,b3; uniform float time,fade,flash,rush;
            float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
            vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.,1.); }
            void main(){
              vec2 d=(uv-0.5); vec2 ca=d*dot(d,d)*0.006;
              vec3 c=vec3(texture(t,uv+ca).r, texture(t,uv).g, texture(t,uv-ca).b);
              if(rush>0.001){ vec3 s=c; float j=h(uv*731.+time);
                for(int i=1;i<14;i++) s+=texture(t,uv-d*rush*0.16*(float(i)+j)/14.).rgb;
                c=s/14.; }
              c=clamp(c,0.,50.);
              c+=texture(b1,uv).rgb*0.55+texture(b2,uv).rgb*0.55+texture(b3,uv).rgb*0.6;
              c+=vec3(1.0,0.86,0.68)*flash*(1.2-length(d));
              c=aces(c*1.05);
              c=pow(c,vec3(1./1.12));
              float l=dot(c,vec3(.299,.587,.114));
              c+=mix(vec3(-0.008,0.004,0.022),vec3(0.018,0.004,-0.014),smoothstep(0.1,0.7,l));
              c*=1.-0.5*smoothstep(0.35,0.95,length(d*vec2(1.0,0.85)));
              c+=(h(uv*vec2(1920.,1080.)+fract(time*7.31))-0.5)*0.022;
              o=vec4(c*fade,1.); }""")
        self.levels = []
        for div in (2, 4, 8):
            size = (w // div, h // div)
            pair = []
            for _ in range(2):
                t = self.ctx.texture(size, 4, dtype="f2")
                t.repeat_x = t.repeat_y = False
                pair.append((t, self.ctx.framebuffer([t])))
            self.levels.append(pair)
        self.hdr.repeat_x = self.hdr.repeat_y = False

    def program(self, vs, fs):
        return self.ctx.program(vertex_shader=vs, fragment_shader=fs)

    def fullscreen(self, prog):
        self.ctx.vertex_array(prog, [(self.quad, "2f", "in_pos")]).render(moderngl.TRIANGLE_STRIP)

    def image_texture(self, path, mips=True):
        Image.MAX_IMAGE_PIXELS = None          # trusted NASA sources are very large
        im = Image.open(path).convert("RGB")
        t = self.ctx.texture(im.size, 3, im.tobytes())
        if mips:
            t.build_mipmaps()
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            t.anisotropy = 8.0
        return t

    def post(self, time, fade=1.0, flash=0.0, rush=0.0):
        ctx = self.ctx
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        src = self.hdr
        for i, ((ta, fa), (tb, fb)) in enumerate(self.levels):
            fa.use()
            if i == 0:
                src.use(0)
                self.bright["t"] = 0
                self.fullscreen(self.bright)
            else:
                src.use(0)
                self.blur["t"] = 0
                self.blur["d"] = (0.0, 0.0)
                self.fullscreen(self.blur)
            for _ in range(2):
                fb.use(); ta.use(0); self.blur["t"] = 0; self.blur["d"] = (1.0 / ta.width, 0.0); self.fullscreen(self.blur)
                fa.use(); tb.use(0); self.blur["d"] = (0.0, 1.0 / ta.height); self.fullscreen(self.blur)
            src = ta
        self.out_fbo.use()
        self.hdr.use(0)
        for i, name in enumerate(("b1", "b2", "b3")):
            self.levels[i][0][0].use(i + 1)
            self.final[name] = i + 1
        self.final["t"] = 0
        self.final["time"] = time
        self.final["fade"] = fade
        self.final["flash"] = flash
        self.final["rush"] = rush
        self.fullscreen(self.final)
        a = np.frombuffer(self.out_fbo.read(components=3), np.uint8).reshape(self.h, self.w, 3)
        return a[::-1].copy()


class Track:
    """Smooth, overshoot-free keyframe curve."""
    def __init__(self, keys):
        t, v = zip(*keys)
        self.f = PchipInterpolator(t, np.array(v, float), axis=0)
        self.t0, self.t1 = t[0], t[-1]

    def __call__(self, t):
        return self.f(min(max(t, self.t0), self.t1))


def ease(t, a, b):
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Text:
    """Cinematic tracked typography, composited on the finished frame."""
    DIR = f"{ROOT}/fonts/"

    def __init__(self):
        self.cache = {}

    def layer(self, text, size, weight, color, track):
        key = (text, size, weight, color, round(track, 1))
        if key not in self.cache:
            font = ImageFont.truetype(f"{self.DIR}{weight}.otf", size)
            widths = [font.getlength(ch) for ch in text]
            W = int(sum(widths) + track * (len(text) - 1)) + 80
            H = int(size * 1.6) + 40
            a = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(a)
            x = 40.0
            for ch, wd in zip(text, widths):
                d.text((x, 20), ch, font=font, fill=255)
                x += wd + track
            from PIL import ImageFilter
            shadow = a.filter(ImageFilter.GaussianBlur(10))
            if len(self.cache) > 240:
                self.cache.pop(next(iter(self.cache)))
            self.cache[key] = (np.asarray(a, np.float32) / 255, np.asarray(shadow, np.float32) / 255)
        return self.cache[key]

    def draw(self, frame, text, center, size, t, t_in, t_out, weight="InterDisplay-Bold",
             color=(245, 238, 228), track=6.0, breathe=True):
        if not (t_in <= t <= t_out):
            return
        k = (t - t_in) / (t_out - t_in)
        alpha = ease(t, t_in, t_in + 0.6) * (1 - ease(t, t_out - 0.5, t_out))
        tr = round((track + breathe * (10 * k + 14 * (1 - ease(t, t_in, t_in + 1.1))) * min(size / 66, 1) ** 2) * 2) / 2
        a, sh = self.layer(text, size, weight, color, tr)
        h, w = a.shape
        x0 = int(center[0] - w / 2)
        y0 = int(center[1] - h / 2 + 16 * (1 - ease(t, t_in, t_in + 0.9)))
        # left-to-right light wipe
        edge = ease(t, t_in, t_in + 0.9) * (w + 160) - 80
        wipe = np.clip((edge - np.arange(w)) / 80 + 0.5, 0, 1)[None, :]
        H, W = frame.shape[:2]
        sx, sy = max(0, -x0), max(0, -y0)
        ex, ey = min(w, W - x0), min(h, H - y0)
        if ex <= sx or ey <= sy:
            return
        roi = frame[y0 + sy:y0 + ey, x0 + sx:x0 + ex].astype(np.float32)
        m = (wipe * alpha)[:, sx:ex]
        roi *= 1 - (sh[sy:ey, sx:ex] * m * 0.95)[..., None]
        pad = 70
        ya, yb = max(0, y0 - pad), min(H, y0 + h + pad)
        xa, xb = max(0, x0 - pad), min(W, x0 + w + pad)
        yy = (np.arange(ya, yb) - (y0 + h / 2)) / (h / 2 + pad)
        xx = (np.arange(xa, xb) - (x0 + w / 2)) / (w / 2 + pad)
        d = np.clip(1 - (yy[:, None] ** 2 + xx[None, :] ** 2), 0, 1) * (0.42 if size >= 30 else 0.0) * alpha
        band = frame[ya:yb, xa:xb]
        band[:] = (band * (1 - d[..., None])).astype(np.uint8)
        roi = frame[y0 + sy:y0 + ey, x0 + sx:x0 + ex].astype(np.float32) * (1 - (sh[sy:ey, sx:ex] * m * 0.6))[..., None]
        am = (a[sy:ey, sx:ex] * m)[..., None]
        roi = roi * (1 - am) + np.array(color, np.float32) * am
        frame[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = np.clip(roi, 0, 255).astype(np.uint8)
