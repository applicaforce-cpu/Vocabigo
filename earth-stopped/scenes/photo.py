"""A supplied still turned into a moving shot: estimated depth, real parallax, rain/dust and light."""
import numpy as np
import moderngl
from PIL import Image
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D img, depth; uniform vec2 shift, centre; uniform float zoom, time, rain, dust, img_aspect, aspect;
""" + NOISE_GLSL + """
void main(){
  vec2 p=uv-0.5; p.y=-p.y;
  if(img_aspect>aspect) p.x*=aspect/img_aspect; else p.y*=img_aspect/aspect;
  p/=zoom;
  p+=centre;
  vec2 q=p+0.5;
  for(int i=0;i<12;i++){ float d=texture(depth,q).r; q=p+0.5+shift*(d-0.45); }   // near moves more than far
  float d=texture(depth,q).r;
  vec3 c=texture(img,q).rgb;
  c=mix(c, c*vec3(0.75,0.85,1.15), (1.-d)*0.35);
  c*=1.0+0.10*sin(time*1.7)*smoothstep(0.35,0.9,max(c.r,c.g));
  if(dust>0.){ for(int i=0;i<3;i++){ float fi=float(i); vec2 s=(uv+vec2(time*0.006*(fi+1.),time*0.012*(fi+1.))+shift*fi)*vec2(48.,27.)/(1.+fi*0.6);
      float h=hash(vec3(floor(s),fi)); if(h>0.93) c+=vec3(1.0,0.75,0.45)*smoothstep(0.10,0.,length(fract(s)-0.5))*dust*(h-0.93)*5.; } }
  if(rain>0.){ vec2 s=vec2(uv.x*240.+uv.y*26., uv.y*9.+time*11.); float h=hash(vec3(floor(s.x),floor(s.y+hash(vec3(floor(s.x)))*7.),1.));
      c+=vec3(0.45,0.55,0.75)*step(0.90,h)*smoothstep(0.5,0.,abs(fract(s.x)-0.5))*0.10*rain; }
  o=vec4(clamp(c,0.,1.),1.);
}
"""
MODEL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"


def depth_of(path):
    """Depth map (near = bright), computed once with Depth Anything V2 Small (Apache-2.0)."""
    out = ROOT / "cache" / f"{path.stem}.depth.png"
    if out.exists():
        return Image.open(out).convert("L")
    import urllib.request
    import onnxruntime as ort
    model = ROOT / "models" / "depth_anything_v2_small.onnx"
    if not model.exists():
        urllib.request.urlretrieve(MODEL, model)
    im = Image.open(path).convert("RGB")
    W = 518 * 2
    H = max(14, round(W * im.height / im.width / 14) * 14)
    x = np.asarray(im.resize((W, H), Image.BICUBIC), np.float32) / 255
    x = (x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    s = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
    d = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("f4")})[0][0]
    d = ((d - d.min()) / (np.ptp(d) + 1e-6) * 255).astype(np.uint8)
    from PIL import ImageFilter
    res = Image.fromarray(d).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    res.save(out)
    return res


class Scene:
    direct = True                      # already tone-mapped: the renderer only adds grain and vignette

    def __init__(self, r):
        self.r = r
        self.fbo = r.ctx.simple_framebuffer((r.w, r.h), components=3)
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.tex = {}

    def load(self, name):
        if name not in self.tex:
            path = ROOT / name
            a = self.r.image_texture(path)
            d = depth_of(path)
            b = self.r.ctx.texture(d.size, 1, d.tobytes())
            a.repeat_x = a.repeat_y = b.repeat_x = b.repeat_y = False
            self.tex[name] = (a, b)
        return self.tex[name]

    def frame(self, t, p, dur):
        u = t / dur
        a, b = self.load(p["image"])
        r = self.r
        self.fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        e = ease(u, -0.15, 1.15) - 0.5
        dx = p.get("pan", 0.045) * e
        put = dict(shift=(dx, 0.012 * np.sin(u * 3.1)), zoom=p.get("zoom", 1.07) + p.get("push", 0.10) * (e + 0.5), centre=tuple(p.get("centre", (0.0, 0.0))), time=t,
                   rain=p.get("rain", 0.0), dust=p.get("dust", 1.0), img_aspect=a.width / a.height, aspect=r.w / r.h)
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        a.use(0); b.use(1)
        self.prog["img"] = 0
        self.prog["depth"] = 1
        r.fullscreen(self.prog)
        return np.flipud(np.frombuffer(self.fbo.read(components=3), np.uint8).reshape(r.h, r.w, 3)).copy()
