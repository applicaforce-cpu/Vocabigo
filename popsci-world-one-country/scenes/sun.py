"""Scene: the Sun, built on real NASA SDO images: boiling surface, corona, and the switch-off.

view "uv"    extreme-ultraviolet look (surface activity, loops, corona), warm graded
view "white" the visible disc as seen through a filter from Earth
cam rows: [u, radius (fraction of frame height), x, y, roll]
off_at / on_at: [u0, u1] seconds-like fractions; mode "spot" darkens from the centre outwards as light-travel
geometry demands (seen from far away), mode "fade" dims the whole surface together (seen from close by).
"""
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease
from engine.stage import keys

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D a171, a304, a193, hmi;
uniform vec2 centre; uniform float R, roll, aspect, time, white, life, spot, spin, glare, gain, grow;
""" + NOISE_GLSL + """
vec3 flowtex(sampler2D s, vec2 q, float k){            // two-phase flow map: plasma that keeps moving without drifting away
  vec2 f=vec2(fbm(vec3(q*7.,time*0.05))-0.47, fbm(vec3(q*7.+31.,time*0.05))-0.47);
  float a=fract(time*0.16), b=fract(time*0.16+0.5);
  vec3 A=texture(s,q+f*(a-0.5)*k).rgb, B=texture(s,q+f*(b-0.5)*k).rgb;
  return mix(A,B,abs(a-0.5)*2.);
}
vec3 stars(vec2 p){
  vec3 c=vec3(0.);
  for(int i=0;i<2;i++){ vec2 s=p*(60.+50.*float(i)); vec2 g=floor(s); float h=hash(vec3(g,float(i)));
    if(h>0.93){ vec2 j=vec2(hash(vec3(g,5.)),hash(vec3(g,9.)))-0.5; c+=vec3(0.8,0.88,1.)*smoothstep(0.10,0.,length(fract(s)-0.5-j*0.6))*(h-0.93)*9.; } }
  return c;
}
void main(){
  vec2 p=(uv-0.5)*vec2(aspect,1.)-centre;
  float c=cos(roll), s=sin(roll); p=mat2(c,-s,s,c)*p;
  float r=length(p)/R; vec2 d=p/R; float ang=atan(p.y,p.x);
  float aa=1.5/(R*1080.);
  float disc=smoothstep(1.+aa,1.-aa,r);
  vec3 col=stars(uv*vec2(aspect,1.)*1.3)*(1.-disc)*mix(1.,0.05,life*clamp(1.6-r*0.25,0.,1.));
  float mu=sqrt(max(1.-r*r,0.));
  // gentle solar rotation: shift longitude on the visible hemisphere
  vec2 q=d;
  if(r<0.985 && spin!=0.){ float lat=asin(clamp(d.y,-1.,1.)), lon=asin(clamp(d.x/max(cos(lat),1e-3),-1.,1.))+spin*smoothstep(0.985,0.80,r);
    q=vec2(sin(lon)*cos(lat),d.y); }
  float lit=1.; if(spot>0.) lit=smoothstep(spot-0.035,spot+0.02,r+0.006*(noise(vec3(d*14.,time))-0.5));
  if(spot>=1.) lit*=smoothstep(1.12,1.0,spot);
  lit*=smoothstep(grow+0.02,grow-0.035,r);
  if(white>0.5){
    vec2 t=0.5+vec2(q.x,-q.y)*0.4695; vec3 h=texture(hmi,t).rgb;
    float g=pow(max(h.g,0.),2.2);
    vec3 w=vec3(1.0,0.80,0.50)*mix(0.22,1.0,pow(mu,0.6))*g*1.55;
    w*=0.95+0.10*fbm(vec3(d*60.,time*0.4));
    col+=w*disc*lit*life;
    float halo=exp(-(r-1.)*5.)*0.30+exp(-(r-1.)*1.3)*0.10;
    float remain=pow(clamp(1.-spot,0.,1.),1.);
    col+=vec3(1.0,0.62,0.28)*halo*(1.-disc)*life*mix(remain,1.,step(spot,0.))*glare*(0.15*smoothstep(0.1,0.9,grow)+0.85*smoothstep(0.93,1.1,grow));
    if(grow<1.) col+=vec3(1.0,0.60,0.26)*(exp(-max(r-grow,0.)*7.)*0.55+exp(-max(r-grow,0.)*1.6)*0.10)*step(grow,r)*smoothstep(0.02,0.30,grow)*smoothstep(1.03,0.90,grow);
    if(spot>0.) col+=vec3(1.0,0.55,0.22)*exp(-abs(r-1.)*26.)*0.5*life*step(spot,1.0);
  } else {
    // AIA disc radius is 0.3925 of the frame width
    vec2 t=0.5+vec2(q.x,-q.y)*0.3925;
    vec3 x=flowtex(a304,t,0.018), y=flowtex(a171,t,0.014), z=flowtex(a193,t,0.012);
    float hot=dot(y,vec3(0.5,0.4,0.1)), chrom=x.r, cor=dot(z,vec3(0.4,0.4,0.2));
    float g=clamp(chrom*0.75+hot*0.55+cor*0.35,0.,2.);
    g*=0.82+0.36*fbm(vec3(q*26.,time*0.35));
    vec3 body=mix(vec3(0.30,0.020,0.002),vec3(1.25,0.34,0.045),smoothstep(0.10,0.75,g));
    body=mix(body,vec3(2.6,1.45,0.55),smoothstep(0.62,1.35,g));
    body*=1.0+1.1*pow(1.-mu,3.);                       // limb brightening in the ultraviolet
    float cool=mix(1.,0.,pow(1.-life,0.6));
    vec3 ember=vec3(0.10,0.010,0.003)*smoothstep(0.35,0.9,g)*life*2.;
    col+=(body*pow(life,1.6)+ember)*disc*lit*gain;
    // real off-limb corona, extended with streamers
    if(r>0.98){ vec2 u2=0.5+vec2(d.x,-d.y)*0.3925; vec3 c1=flowtex(a171,u2,0.006)+flowtex(a193,u2,0.006)*0.8;
      float inside=step(max(abs(d.x),abs(d.y))*0.3925,0.495);
      float ray=fbm(vec3(cos(ang)*5.,sin(ang)*5.,time*0.03+r*0.4))*0.7+0.6*pow(noise(vec3(cos(ang)*14.,sin(ang)*14.,time*0.04)),2.);
      vec3 k=vec3(1.0,0.46,0.14)*(pow(max(dot(c1,vec3(0.3)),0.),1.3)*1.6*inside*smoothstep(1.30,1.04,r)
              +exp(-(r-1.)*3.2)*0.42*ray+exp(-(r-1.)*1.1)*0.055);
      k+=vec3(1.4,0.30,0.05)*exp(-(r-1.)*42.)*0.9;
      col+=k*gain*(1.-disc)*pow(life,1.2)*(1.-smoothstep(0.7,1.1,spot)); }
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        d = ROOT / "assets" / "sun"
        self.tex = [r.image_texture(d / f"{n}.jpg") for n in ("aia171", "aia304", "aia193", "hmi")]
        for t in self.tex:
            t.repeat_x = t.repeat_y = False

    def render(self, t, p, dur):
        r = self.r
        rad, x, y, roll = keys(p["cam"], t / dur)
        life, spot = 1.0, 0.0
        if "fade_at" in p:                                   # seconds: whole surface dims
            life = 1 - (1 - p.get("embers", 0.0)) * ease(t, *p["fade_at"])
        if "kindle_at" in p:
            life = ease(t, *p["kindle_at"])
        if "spot_at" in p:                                   # seconds: exact light-delay geometry
            a, b = p["spot_at"]
            tau = min(max((t - a) / (b - a), 0.0), 1.0)
            spot = float(np.sqrt(1 - (1 - tau) ** 2)) * (1.0 if tau < 1 else 1.13)
        grow = 2.0
        if "grow_at" in p:                                   # the return: light reaches us from the centre first
            a, b = p["grow_at"]
            tau = min(max((t - a) / (b - a), 0.0), 1.0)
            grow = 1.3 if tau >= 1 else float(np.sqrt(1 - (1 - tau) ** 2)) * 1.03 - 0.04 * (tau <= 0)
        put = dict(grow=grow, centre=(float(x), float(y)), R=float(rad), roll=float(roll), aspect=r.w / r.h, time=t + p.get("t0", 40.0),
                   white=1.0 if p.get("view") == "white" else 0.0, life=float(life), spot=spot,
                   spin=float(p.get("spin", 0.0) * (t / dur - 0.5)), glare=float(p.get("glare", 1.0)),
                   gain=float(min(1.0, 0.30 + 0.24 / rad) ** 1.6), a171=0, a304=1, a193=2, hmi=3)
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        for i, tx in enumerate(self.tex):
            tx.use(i)
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        r.fullscreen(self.prog)
        return 0.0
