"""Scene: Sun and Earth in one space, with the orbit. Sizes and distances are compressed for the camera.

cam rows: [u, ex, ey, ez, tx, ty, tz, fov]; Sun at the origin, orbit radius 10 in the xz plane.
earth: [phase0, phase1] radians across the shot; escape_at: seconds when Earth leaves on a tangent (gravity gone)
sun: brightness 0..1, or off_at [a, b] seconds; earth_off_at [a, b]: when the last light reaches Earth (default: with the Sun); wave_at [a, b]: edge of the last light travelling outwards
"""
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease
from engine.stage import keys

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D a304, a171, marble, night, cloudmap;
uniform vec3 eye, R, U, F, earth; uniform float tanf, aspect, time, sunl, earthl, wave, er, sr, orbit, away; uniform vec3 dir;
""" + NOISE_GLSL + """
const float PI=3.14159265;
vec3 stars(vec3 d){
  vec3 col=vec3(0.);
  for(int i=0;i<3;i++){ float s=150.+float(i)*140.; vec3 p=d*s, c=floor(p); float h=hash(c+float(i)*7.);
    if(h>0.982){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5; float r=length(fract(p)-0.5-j*0.5);
      col+=mix(vec3(1.0,0.86,0.70),vec3(0.74,0.85,1.0),hash(c+4.))*smoothstep(0.20,0.0,r)*(h-0.982)*60./(1.+float(i)); } }
  float band=exp(-pow(dot(d,normalize(vec3(0.30,0.86,-0.40)))*3.0,2.));
  col+=vec3(0.012,0.012,0.018)*band*(0.4+fbm(d*8.));
  return col;
}
float sph(vec3 ro, vec3 rd, vec3 c, float r){ vec3 q=ro-c; float b=dot(q,rd), d=b*b-dot(q,q)+r*r; return d<0.?1e9:-b-sqrt(d); }
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf; vec3 rd=normalize(F+p.x*R+p.y*U);
  vec3 col=stars(rd)*(0.45+1.1*(1.-sunl));
  float ts=sph(eye,rd,vec3(0.),sr), te=sph(eye,rd,earth,er); if(ts<0.) ts=1e9; if(te<0.) te=1e9;
  // orbit: a fine line in the ecliptic
  float tp=-eye.y/rd.y; float near=min(ts,te);
  if(tp>0. && tp<near){ vec3 q=eye+rd*tp; float r=length(q.xz); float w=tp*tanf*2./1080.*1.3; float fw=w/max(abs(rd.y),0.02);
    float l=exp(-pow((r-10.)/max(fw,0.004),2.));
    float ang=atan(q.z,q.x)-atan(earth.z,earth.x); ang=mod(ang+4.*PI,2.*PI);
    col+=vec3(0.40,0.62,1.0)*l*orbit*(0.20+0.8*exp(-(2.*PI-ang)*0.9));
    // the last light, leaving
    float e=r-wave; if(wave>0.) col+=vec3(1.0,0.72,0.42)*(exp(-pow(e*2.2,2.))*0.16+step(0.,e)*0.030*smoothstep(26.,6.,r));
    if(away>0.){ vec2 rel=q.xz-(earth.xz-dir.xz*away); float al=dot(rel,dir.xz), ac=length(rel-dir.xz*al);
      col+=vec3(1.0,0.45,0.20)*exp(-pow(ac/max(fw,0.004),2.))*step(0.,al)*step(al,away)*0.8; }
  }
  vec3 bs=eye+rd*max(dot(-eye,rd),0.); float ds=length(bs)/sr;
  if(ts<te && ts<1e8){ vec3 n=normalize(eye+rd*ts); vec3 vz=normalize(eye), vx=normalize(cross(vec3(0,1,0),vz)), vy=cross(vz,vx);
    vec2 q=0.5+vec2(dot(n,vx),-dot(n,vy))*0.3925; float g=texture(a304,q).r*0.75+texture(a171,q).r*0.6; g*=0.85+0.3*fbm(n*18.+time*0.05);
    vec3 b=mix(vec3(0.35,0.03,0.003),vec3(1.7,0.62,0.12),smoothstep(0.1,0.8,g)); b=mix(b,vec3(3.2,2.0,0.9),smoothstep(0.7,1.3,g)); b*=mix(0.30,1.,smoothstep(1.5,9.,ts));
    col=b*sunl+vec3(0.012,0.004,0.002)*g; }
  else if(te<1e8){ vec3 n=normalize(eye+rd*te-earth); float a=time*0.05+2.2; vec3 m=n; m.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*m.xz;
    vec2 st=vec2(atan(m.x,m.z)/(2.*PI)+0.5,0.5-asin(clamp(m.y,-1.,1.))/PI); float lod=log2(te*tanf/540./er/max(dot(n,-rd),0.25)/(2.*PI)*4096.);
    float sd=dot(n,normalize(-earth)); float lit=earthl; if(wave>0.) lit=smoothstep(10.2,9.8,wave)>0.5?1.:0.;
    vec3 al=pow(textureLod(marble,st,max(lod+2.,0.)).rgb,vec3(1.6)); float cl=smoothstep(0.22,0.75,textureLod(cloudmap,st,max(lod,0.)).r);
    al=mix(al,vec3(0.85),cl*0.9); float dayw=smoothstep(-0.05,0.25,sd);
    vec3 nt=textureLod(night,st,max(lod+1.7,0.)).rgb; float lum=max(nt.r-nt.b*0.55-0.045,0.);
    col=al*max(sd,0.)*2.0*lit+al*vec3(0.10,0.14,0.24)+vec3(1.0,0.55,0.2)*lum*2.2*(1.-dayw*lit);
    col+=vec3(0.10,0.28,0.80)*pow(1.-max(dot(n,-rd),0.),2.6)*(0.10+1.1*lit*smoothstep(-0.2,0.4,sd)); }
  if(te>1e8 && ts>1e8){ vec3 be=eye+rd*max(dot(earth-eye,rd),0.); float d=length(be-earth)/er; if(d>1.) col+=vec3(0.10,0.30,0.85)*exp(-(d-1.)*16.)*0.55*(0.08+earthl*smoothstep(-0.5,0.5,dot(normalize(be-earth),normalize(-earth)))); }
  if(ts>1e8){ float h=max(ds-1.,0.); col+=smoothstep(-0.15,0.75,dot(rd,normalize(-eye)))*step(1e8,te)*(vec3(1.5,0.66,0.22)*exp(-h*3.4)*0.9*mix(0.25,1.,smoothstep(1.5,9.,length(eye)-sr))+vec3(1.0,0.5,0.2)*exp(-h*0.8)*0.10+vec3(0.8,0.5,0.35)*exp(-h*0.16)*0.018)*sunl; }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        e, s = ROOT / "assets/earth", ROOT / "assets/sun"
        self.tex = [r.image_texture(s / "aia304.jpg"), r.image_texture(s / "aia171.jpg"), r.image_texture(e / "hires" / "day_16k.jpg"),
                    r.image_texture(e / "hires" / "BlackMarble_2016_3km.jpg"), r.image_texture(e / "clouds_nasa.jpg")]

    def render(self, t, p, dur):
        r, u = self.r, t / dur
        ph0, ph1 = p.get("earth", [0.0, 0.3])
        te = p.get("escape_at", 1e9)
        rate = (ph1 - ph0) / dur
        a = ph0 + rate * min(t, te)
        pos = np.array([np.cos(a), 0, np.sin(a)]) * 10
        d = np.array([-np.sin(a), 0, np.cos(a)]) * np.sign(rate or 1)
        away = max(t - te, 0) * abs(rate) * 10
        pos = pos + d * away
        k = keys(p["cam"], u)
        eye, tgt = np.array(k[:3], float), np.array(k[3:6], float)
        if p.get("follow"):
            eye, tgt = eye + pos, tgt + pos
        F = tgt - eye; F /= np.linalg.norm(F)
        R = np.cross(F, [0, 1, 0]); R /= np.linalg.norm(R)
        U = np.cross(R, F)
        sunl = p.get("sun", 1.0)
        if "off_at" in p:
            sunl *= 1 - ease(t, *p["off_at"])
        if "on_at" in p:
            sunl = ease(t, *p["on_at"])
        earthl = 1 - ease(t, *p["earth_off_at"]) if "earth_off_at" in p else sunl
        wave = 0.0
        if "wave_at" in p:
            x = (t - p["wave_at"][0]) / (p["wave_at"][1] - p["wave_at"][0])
            wave = float(np.interp(x, [0, 1], [0.01, 10.0])) if x > 0 else 0.0
            if x > 1:
                wave = 10 * x
        put = dict(eye=tuple(eye), R=tuple(R), U=tuple(U), F=tuple(F), earth=tuple(pos), dir=tuple(d), away=float(away),
                   tanf=float(np.tan(np.radians(k[6]) / 2)), aspect=r.w / r.h, time=t, sunl=float(sunl), earthl=float(earthl), wave=wave,
                   er=float(p.get("er", 0.55)), sr=float(p.get("sr", 1.9)) if sunl > 0.002 else 0.001, orbit=float(p.get("orbit", 1.0)),
                   a304=0, a171=1, marble=2, night=3, cloudmap=4)
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        for i, tx in enumerate(self.tex):
            tx.use(i)
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        r.fullscreen(self.prog)
        return 0.0
