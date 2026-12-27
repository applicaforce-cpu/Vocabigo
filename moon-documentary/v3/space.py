"""Earth and Moon from space: ray-traced globes with NASA maps, clouds, atmosphere, relief-lit Moon.

render(t, p) parameters:
  cam      rows [u, eye x,y,z, target x,y,z]; u is 0..1 through the scene, Earth radius = 1
  gone_at  second at which the Moon vanishes (None = it stays)
The Moon's light (faint on Earth's night side, exaggerated) goes out 1.28 s after the Moon does.
"""
import numpy as np
import moderngl
from core import ROOT, FULLSCREEN_VS, ease
from glsl import COMMON
import moonmap

MOON_POS = np.array([2.75, 0.50, 0.15])
MOON_R = 0.273
LIGHT_DELAY = 1.28

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D night, marble, water, moonMap;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, sun, moonPos;
uniform float tanf, aspect, time, moonVis, moonLight, spin, moonR, tilt;
""" + COMMON + """
float lod_base;
vec4 tex(sampler2D s, vec2 t){ return textureLod(s,t,max(0.,lod_base+log2(float(textureSize(s,0).x)))); }
vec3 rotY(vec3 p, float a){ return vec3(cos(a)*p.x+sin(a)*p.z, p.y, -sin(a)*p.x+cos(a)*p.z); }
/* world -> Earth-fixed frame for an axis leaning by `tilt` in the x-y plane */
vec3 lean(vec3 p){ return vec3(cos(tilt)*p.x-sin(tilt)*p.y, sin(tilt)*p.x+cos(tilt)*p.y, p.z); }
float clouds(vec3 n){
  vec3 w=vec3(fbm(n*2.6+time*0.012),fbm(n*2.6+5.),fbm(n*2.6+9.));
  float bands=0.10*sin(n.y*9.0+w.x*4.0);
  float c=fbm(n*4.2+w*2.6)+bands*0.6;
  c+=0.34*(fbm(n*17.+w*6.)-0.5)+0.16*(noise(n*70.+w*9.)-0.5)+0.08*(noise(n*210.)-0.5);
  return smoothstep(0.47,0.80,c);
}
float sphere(vec3 ro, vec3 rd, float R){ float b=dot(ro,rd), c=dot(ro,ro)-R*R, d=b*b-c;
  return (d>0.&&b<0.)? -b-sqrt(d) : -1.; }

void main(){
  vec2 s=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+s.x*cam_r+s.y*cam_u);
  float te=sphere(cam_pos,rd,1.0);
  float tm=moonVis>0.001 ? sphere(cam_pos-moonPos,rd,moonR) : -1.;
  float b=dot(cam_pos,rd), closest=length(cam_pos-rd*b);
  vec3 moonDir=normalize(moonPos);
  vec3 col;
  if(te>0.){
    vec3 n=normalize(cam_pos+rd*te);
    vec3 g=rotY(lean(n),spin);
    vec2 st=vec2(atan(g.x,g.z)/(2.*PI)+0.5, 0.5-asin(clamp(g.y,-1.,1.))/PI);
    lod_base=log2(2.*tanf/1080.*te/max(dot(n,-rd),0.25)/(2.*PI));
    vec3 nt=tex(night,st).rgb, dm=tex(marble,st).rgb; float w=tex(water,st).r;
    float sd=dot(n,sun), day=smoothstep(-0.10,0.30,sd);
    float lum=max(nt.r-nt.b*0.55-0.045,0.);
    vec3 lights=vec3(1.0,0.55,0.20)*pow(lum,1.25)*3.4;
    /* night side: city lights, plus moonlight while it still arrives */
    float ml=max(dot(n,moonDir),0.);
    vec3 moonlit=(pow(dm,vec3(1.5))*0.62+vec3(0.004,0.010,0.022))*vec3(0.55,0.70,1.0)*pow(ml,0.8)*moonLight*1.25;
    vec3 base=pow(dm,vec3(1.6))*vec3(0.020,0.030,0.055)+vec3(0.0008,0.0018,0.005);
    vec3 dm2=mix(vec3(dot(dm,vec3(.299,.587,.114))),dm,0.82);
    vec3 dayc=pow(dm2,vec3(1.55))*vec3(1.08,1.02,0.96)*max(sd,0.)*1.45*(1.-0.25*w);
    col=base+moonlit+lights*(1.-day)+dayc*day;
    vec3 rf=reflect(rd,n);
    col+=vec3(1.0,0.78,0.52)*w*(pow(max(dot(rf,sun),0.),140.)*0.30+pow(max(dot(rf,sun),0.),18.)*0.10)*day;
    float tc=sphere(cam_pos,rd,1.010);
    vec3 cn=rotY(lean(normalize(cam_pos+rd*tc)),spin*1.02+time*0.002);
    float cl=clouds(cn), sh=clouds(rotY(lean(normalize(n+sun*0.010)),spin*1.02+time*0.002));
    col*=1.-0.42*sh*day;
    float csd=max(sd+0.06,0.);
    vec3 cloudcol=vec3(0.004,0.007,0.016)+vec3(1.0,0.97,0.93)*csd*1.15+vec3(0.10,0.13,0.20)*ml*moonLight*0.9+lights*0.06;
    cloudcol=mix(cloudcol,vec3(1.0,0.50,0.24)*csd*1.6,smoothstep(0.22,0.0,abs(sd))*0.7);
    col=mix(col,cloudcol,cl*0.86);
    float fres=pow(1.-max(dot(n,-rd),0.),3.0);
    vec3 atm=mix(vec3(0.06,0.20,0.62),vec3(1.1,0.42,0.16),smoothstep(0.30,0.0,abs(sd))*0.8);
    col+=atm*fres*(0.10+1.25*day);
    col=mix(col,vec3(0.10,0.24,0.55)*day,0.16*day);
  } else {
    col=stars(rd,time,0.85)+milkyway(rd,normalize(vec3(0.35,0.85,0.40)))*0.75;
    float h=max(closest-1.0,0.);
    if(b<0.){
      vec3 n=normalize(cam_pos-rd*b); float sd=dot(n,sun);
      vec3 atm=mix(vec3(0.05,0.18,0.62),vec3(1.3,0.48,0.16),smoothstep(0.40,0.0,abs(sd))*0.8);
      col+=atm*(exp(-h*70.)*0.85+exp(-h*13.)*0.13)*(0.10+1.35*smoothstep(-0.25,0.45,sd));
    }
    float sg=max(dot(rd,sun),0.);
    col+=vec3(1.0,0.82,0.58)*(pow(sg,900.)*3.+pow(sg,40.)*0.10);
  }
  if(tm>0. && (te<0.||tm<te)){
    vec3 n=normalize(cam_pos+rd*tm-moonPos);
    /* tidal locking: the near side (map longitude 0) faces Earth */
    float yaw=atan(moonPos.x,-moonPos.z);
    vec3 m=moonShade(moonMap,rotY(n,yaw),rotY(sun,yaw),0.006);
    col=mix(col,m*1.05,moonVis);
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        hi = ROOT / "assets/earth/hires"
        self.night = r.image_texture(hi / "BlackMarble_2016_3km.jpg")
        self.marble = r.image_texture(hi / "day_16k.jpg")
        self.water = r.image_texture(hi / "water_16k.png")
        self.moonmap = moonmap.texture(r.ctx)
        self.tracks = {}

    def render(self, t, p, dur):
        from scipy.interpolate import PchipInterpolator
        r, ctx = self.r, self.r.ctx
        keys = np.array(p["cam"], float)
        v = PchipInterpolator(keys[:, 0], keys[:, 1:], axis=0)(min(max(t / dur, 0), 1))
        eye, target = v[:3], v[3:]
        f = target - eye
        f /= np.linalg.norm(f)
        rt = np.cross(f, [0, 1, 0])
        rt /= np.linalg.norm(rt)
        up = np.cross(rt, f)
        gone = p.get("gone_at")
        vis = 1.0 if gone is None else 1.0 - ease(t, gone, gone + 0.07)
        out_at = p.get("light_at", None if gone is None else gone + LIGHT_DELAY)
        light = 1.0 if gone is None else 1.0 - ease(t, out_at, out_at + 0.25)
        sun = np.array(p.get("sun", (0.20, 0.22, 0.95)), float)
        sun /= np.linalg.norm(sun)
        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        for i, tx in enumerate((self.night, self.marble, self.water, self.moonmap)):
            tx.use(i)
        vals = dict(night=0, marble=1, water=2, moonMap=3, cam_pos=tuple(eye), cam_r=tuple(rt), cam_u=tuple(up),
                    cam_f=tuple(f), sun=tuple(sun), moonPos=tuple(MOON_POS), moonR=MOON_R, time=t, moonVis=vis,
                    moonLight=light, tilt=float(np.radians(p.get("tilt", 0.0))), spin=float(p.get("spin", 0.0)) + 0.008 * t,
                    tanf=float(np.tan(np.radians(36) / 2)), aspect=r.w / r.h)
        for key, val in vals.items():
            if key in self.prog:
                self.prog[key].value = val
        r.fullscreen(self.prog)
        return 0.0
