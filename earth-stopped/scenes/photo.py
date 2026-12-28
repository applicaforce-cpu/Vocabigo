"""A supplied still turned into a moving shot: estimated depth, real parallax, rain/dust and light."""
import numpy as np
from scipy import ndimage
import moderngl
from PIL import Image
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D img, depth, mask;
uniform float sway, flow, drift, debris, haze, birds, steam, shake;
uniform vec2 cup; uniform vec2 shift, centre; uniform float zoom, time, rain, dust, img_aspect, aspect;
""" + NOISE_GLSL + """
void main(){
  vec2 p=uv-0.5; p.y=-p.y;
  if(img_aspect>aspect) p.x*=aspect/img_aspect; else p.y*=img_aspect/aspect;
  p/=zoom;
  p+=centre;
  vec2 q=p+0.5;
  if(shake>0.) p+=shake*0.0035*vec2(noise(vec3(time*7.,1.,0.))-0.5, noise(vec3(time*9.,4.,0.))-0.5);
  q=p+0.5;
  for(int i=0;i<12;i++){ float d=texture(depth,q).r; q=p+0.5+shift*(d-0.45); }   // near moves more than far
  float d=texture(depth,q).r;
  vec3 m=texture(mask,q).rgb;                       // r leaves, g water, b sky
  vec2 w=vec2(0.);
  if(m.r>0.01){                                     // leaves and branches move in gusts
    float gust=0.6+0.8*noise(vec3(time*0.7,q.x*3.,2.));
    vec2 n=vec2(noise(vec3(q*38.,time*2.3))-0.5, noise(vec3(q*38.+9.,time*2.9))-0.5);
    w+=m.r*sway*gust*(n*0.9+vec2(sin(time*(1.6+sway*90.)+q.y*14.+noise(vec3(q*9.,1.))*6.), 0.)*0.45);
  }
  if(m.b>0.01) w.x+=m.b*drift*(noise(vec3(q.x*5.-time*0.25,q.y*8.,3.))-0.5)*2.;     // cloud roll
  vec3 c=texture(img,q+w).rgb;
  if(m.g>0.01 && flow>0.){                          // moving water: two offset copies cross-faded
    vec2 ripple=vec2(noise(vec3(q*vec2(70.,120.),time*2.2))-0.5, noise(vec3(q*vec2(70.,120.)+5.,time*2.6))-0.5)*0.006;
    vec2 dir=vec2(-0.016,0.020)+(vec2(noise(vec3(q*9.,7.)),noise(vec3(q*9.,13.)))-0.5)*0.016;
    float a=fract(time*0.55), b=fract(time*0.55+0.5);
    vec3 moving=mix(texture(img,q+ripple-dir*(a-0.5)).rgb, texture(img,q+ripple-dir*(b-0.5)).rgb, abs(a*2.-1.));
    float foam=smoothstep(0.55,0.8,dot(moving,vec3(0.333)));
    moving+=foam*0.16*(noise(vec3(q*vec2(220.,300.),time*6.))-0.35);
    c=mix(c,moving,m.g*flow);
  }
  c=mix(c, c*vec3(0.75,0.85,1.15), (1.-d)*0.35);
  c*=1.0+0.10*sin(time*1.7)*smoothstep(0.35,0.9,max(c.r,c.g));
  if(dust>0.){ for(int i=0;i<3;i++){ float fi=float(i); vec2 s=(uv+vec2(time*0.006*(fi+1.),time*0.012*(fi+1.))+shift*fi)*vec2(48.,27.)/(1.+fi*0.6);
      float h=hash(vec3(floor(s),fi)); if(h>0.93) c+=vec3(1.0,0.75,0.45)*smoothstep(0.10,0.,length(fract(s)-0.5))*dust*(h-0.93)*5.; } }
  if(rain>0.){ vec2 s=vec2(uv.x*240.+uv.y*26., uv.y*9.+time*11.); float h=hash(vec3(floor(s.x),floor(s.y+hash(vec3(floor(s.x)))*7.),1.));
      c+=vec3(0.45,0.55,0.75)*step(0.90,h)*smoothstep(0.5,0.,abs(fract(s.x)-0.5))*0.10*rain; }
  vec2 s0=vec2(uv.x*aspect, 1.-uv.y);              // screen space, y down
  if(haze>0.){                                      // sheets of dust blowing across
    float n=fbm(vec3(s0.x*2.2-time*1.3, s0.y*5.+noise(vec3(s0*3.,time))*0.6, time*0.15));
    float k=haze*smoothstep(0.45,0.8,n)*smoothstep(0.15,0.75,s0.y);
    c=mix(c, vec3(0.66,0.50,0.34), k*0.5);
  }
  if(debris>0.){                                    // tumbling paper and leaves with motion blur
    for(int i=0;i<46;i++){
      float fi=float(i); float h1=hash(vec3(fi,1.,3.)), h2=hash(vec3(fi,7.,2.)), h3=hash(vec3(fi,4.,9.));
      float z=0.35+h3*h3*1.4;                       // nearer pieces are bigger and faster
      float x=fract(h1+time*(0.28+0.30*z))*(aspect+0.4)-0.2;
      float y=h2*0.95+0.07*sin(time*(2.+h1*3.)+fi)+0.10*fract(h1+time*(0.28+0.30*z));
      float an=time*(5.+h2*9.)+fi; vec2 dv=s0-vec2(x,y); dv.x/=1.9;
      dv=mat2(cos(an),-sin(an),sin(an),cos(an))*dv; dv.y/=max(abs(cos(time*7.+fi)),0.18);
      float size=0.0042*z; float a=1.-smoothstep(size*0.6,size*1.25,max(abs(dv.x),abs(dv.y)*1.5));
      vec3 col=h3>0.72?vec3(0.83,0.80,0.72):mix(vec3(0.20,0.16,0.06),vec3(0.42,0.27,0.09),h1);
      c=mix(c,col,a*debris*0.92);
    }
  }
  if(birds>0.){
    for(int i=0;i<7;i++){
      float fi=float(i); float h1=hash(vec3(fi,8.,1.)), h2=hash(vec3(fi,2.,6.));
      vec2 pos=vec2(fract(0.30+h1*0.45+time*(0.018+0.012*h2))*aspect, 0.07+h2*0.17+0.012*sin(time*1.3+fi));
      vec2 dv=(s0-pos)/(0.0052+0.003*h1);
      float wing=abs(dv.x); float flap=0.55*sin(time*(8.+h2*3.)+fi*2.);
      float line=abs(dv.y - flap*wing + 0.45*wing*wing);
      float a=(1.-smoothstep(0.10,0.34,line))*step(wing,1.25);
      c=mix(c,vec3(0.10,0.11,0.13),a*birds*0.85*smoothstep(0.02,0.3,m.b+0.15));
    }
  }
  if(steam>0.){
    vec2 dv=q-cup; float up=-dv.y;
    if(up>0. && up<0.14){
      float bend=0.012*sin(up*55.-time*2.4)+(noise(vec3(up*30.-time,2.,time*0.4))-0.5)*0.022*(up/0.14);
      float a=exp(-pow((dv.x-bend)/(0.006+up*0.09),2.))*smoothstep(0.14,0.02,up)*smoothstep(0.,0.012,up);
      a*=0.35+0.65*noise(vec3(dv.x*260.,up*70.-time*3.2,time*0.5));
      c=mix(c,vec3(0.93,0.93,0.95),clamp(a*steam,0.,0.75));
    }
  }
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


def masks(path, spec, dep):
    """Where the leaves, the water and the sky are, so only those move. r leaves, g water, b sky."""
    from PIL import ImageDraw, ImageFilter
    im = Image.open(path).convert("RGB")
    w, h = im.size
    x = np.asarray(im, np.float32) / 255
    r, g, b = x[..., 0], x[..., 1], x[..., 2]

    def area(polys):
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for p in polys:
            d.polygon([(u * w, v * h) for u, v in p], fill=255)
        return np.asarray(m, np.float32) / 255

    def soft(a, radius):
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))

    # foliage is far more saturated than stone, even when it turns olive or gold
    leaves = (((g - b) > spec.get("sat", 0.30) * np.maximum(g, 0.05)) & (g > r * spec.get("gr", 0.88))
              & (g < 0.80)).astype(np.float32)
    leaves = leaves * (area(spec["leaves"]) if spec.get("leaves") else 1.0)
    if spec.get("still"):
        leaves = leaves * (1 - area(spec["still"]))
    water = area(spec.get("water", [])) * ((b - g > -0.035) | (r + g + b > 1.55)) if spec.get("water") else np.zeros((h, w))
    far = np.asarray(dep.resize((w, h)), np.float32) / 255
    # sky: smooth, distant and connected to the top edge. Far-off buildings have windows, so they fail "smooth".
    lum = x @ (0.299, 0.587, 0.114)
    mean = ndimage.uniform_filter(lum, 7)
    rough = np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 7) - mean * mean, 0))
    open_air = (far < 0.06) & (rough < spec.get("rough", 0.035))
    open_air[int(h * spec.get("horizon", 0.55)):] = False
    lab, _ = ndimage.label(open_air)
    sky = np.isin(lab, np.unique(lab[0][lab[0] > 0])).astype(np.float32)
    sky = ndimage.minimum_filter(sky, 9)          # keep clear of roof lines
    return Image.merge("RGB", [soft(leaves, 2.5), soft(water, 3.0), soft(sky, 4.0)])


class Scene:
    direct = True                      # already tone-mapped: the renderer only adds grain and vignette

    def __init__(self, r):
        self.r = r
        self.fbo = r.ctx.simple_framebuffer((r.w, r.h), components=3)
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.tex = {}

    def load(self, name, spec):
        if name not in self.tex:
            path = ROOT / name
            a = self.r.image_texture(path)
            d = depth_of(path)
            b = self.r.ctx.texture(d.size, 1, d.tobytes())
            mk = masks(path, spec, d)
            mk.save(ROOT / "cache" / f"{path.stem}.mask.png")
            c = self.r.ctx.texture(mk.size, 3, mk.tobytes())
            a.repeat_x = a.repeat_y = b.repeat_x = b.repeat_y = c.repeat_x = c.repeat_y = False
            self.tex[name] = (a, b, c)
        return self.tex[name]

    def frame(self, t, p, dur):
        u = t / dur
        a, b, c = self.load(p["image"], p.get("areas", {}))
        r = self.r
        self.fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        e = ease(u, -0.15, 1.15) - 0.5
        dx = p.get("pan", 0.045) * e
        put = dict(shift=(dx, 0.012 * np.sin(u * 3.1)), zoom=p.get("zoom", 1.07) + p.get("push", 0.10) * (e + 0.5), centre=tuple(p.get("centre", (0.0, 0.0))), time=t,
                   rain=p.get("rain", 0.0), dust=p.get("dust", 1.0), img_aspect=a.width / a.height, aspect=r.w / r.h)
        for k in ("sway", "flow", "drift", "debris", "haze", "birds", "steam", "shake"):
            put[k] = p.get(k, 0.0)
        put["cup"] = tuple(p.get("cup", (0.0, 0.0)))
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        a.use(0); b.use(1); c.use(2)
        if "mask" in self.prog:
            self.prog["mask"] = 2
        self.prog["img"] = 0
        self.prog["depth"] = 1
        r.fullscreen(self.prog)
        return np.flipud(np.frombuffer(self.fbo.read(components=3), np.uint8).reshape(r.h, r.w, 3)).copy()
