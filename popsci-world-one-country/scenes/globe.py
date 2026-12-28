"""Daylight globe for 'What If Earth Stopped Spinning?': spin and stop, eastward wind, latitude ring,
exaggerated bulge, moving Sun (twilight sweep) and the ocean redistribution model.

params (every entry is a list of keys [u, ...], u = 0..1 through the shot):
  cam  [u, lon, lat, distance, offset_x, offset_y]   point under the camera and framing
  sun  [u, lon, lat]        sub-solar point on the planet
  spin [u, degrees]         rotation applied to the surface; a flat stretch means the planet has stopped
  drain[u, k]               0 = today's seas, 1 = settled sea of a non-rotating Earth (drain_model.py)
  wind [u, k]               eastward air streaks, strength follows cos(latitude)
  ring [u, latitude, k]     highlighted circle of latitude
  flat [u, f]               flattening of the drawn globe (real value 0.0034; larger = exaggerated)
"""
import numpy as np
import moderngl
from PIL import Image
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, Track

HI = ROOT / "assets" / "earth" / "hires"
S_REF = 0.4539          # printed by projects/earth-stops/drain_model.py

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D day, night, water, height;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, sun;
uniform vec2 off;
uniform float tanf, aspect, time, spin, drain, wind, windphase, ring_lat, ring_k, flat_, s_ref;
""" + NOISE_GLSL + """
const float PI=3.14159265, D=21385.0;
vec3 stars(vec3 d){
  vec3 col=vec3(0.);
  for(int i=0;i<3;i++){
    float s=190.+float(i)*170.; vec3 p=d*s, c=floor(p);
    float h=hash(c+float(i)*7.);
    if(h>0.983){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5;
      col+=vec3(0.75,0.82,1.0)*smoothstep(0.24,0.0,length(fract(p)-0.5-j*0.5))*(h-0.983)*38./(1.+float(i)); }
  }
  return col+vec3(0.006,0.009,0.022)*pow(fbm(d*2.2),2.);
}
vec2 lonlat_uv(vec3 n){ return vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI); }
vec3 roty(vec3 v,float a){ float c=cos(a), s=sin(a); return vec3(c*v.x+s*v.z, v.y, -s*v.x+c*v.z); }
void main(){
  vec2 p=(uv*2.-1.-off)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  float q=1.0/(1.0-flat_);
  vec3 ro2=cam_pos*vec3(1.,q,1.), rd2=rd*vec3(1.,q,1.);
  float a=dot(rd2,rd2), b=dot(ro2,rd2), c=dot(ro2,ro2)-1.0, disc=b*b-a*c;
  vec3 col;
  if(disc>0. && b<0.){
    float t=(-b-sqrt(disc))/a;
    vec3 n=normalize(ro2+rd2*t);                       // position on the unit sphere
    vec3 m=roty(n,-spin);                              // surface coordinates
    vec2 st=lonlat_uv(m);
    float foot=2.*tanf/1080.*t/max(dot(n,-rd),0.2)/(2.*PI);
    float lod=max(0.,log2(foot*float(textureSize(day,0).x)));
    vec3 albedo=pow(textureLod(day,st,lod).rgb,vec3(2.0));
    float w=textureLod(water,st,lod).r;
    float hlod=max(0.,log2(foot*float(textureSize(height,0).x)));
    float h=textureLod(height,st,hlod).r;
    vec2 e=vec2(1./5400.,0.);
    float hx=textureLod(height,st+e.xy,hlod).r-textureLod(height,st-e.xy,hlod).r;
    float hy=textureLod(height,st+e.yx,hlod).r-textureLod(height,st-e.yx,hlod).r;
    vec3 east=normalize(vec3(m.z,0.,-m.x)+vec3(1e-5,0.,0.)), north=normalize(cross(m,east));
    vec3 bump=roty(normalize(m - east*hx*0.00022 + north*hy*0.00022),spin);
    float depth=max(-h,0.);
    if(drain>0.){
      float level=drain*D*(m.y*m.y-s_ref);             // height of the new sea above the old shore
      float nd=level-h;                                // water depth now
      float was=w;
      float wet=smoothstep(-25.,25.,nd);
      if(h<0.) wet=mix(1.0, wet, smoothstep(0.0,0.08,drain));
      vec3 sea=mix(vec3(0.020,0.085,0.130),vec3(0.002,0.012,0.040),smoothstep(0.,4500.,nd));
      float g=noise(m*260.)*0.5+noise(m*900.)*0.5;
      vec3 bed=mix(vec3(0.085,0.062,0.040),vec3(0.19,0.145,0.095),smoothstep(-6500.,-200.,h))*(0.75+0.5*g);
      vec3 ground=was>0.5? bed : albedo;
      albedo=mix(ground,sea,wet);
      w=wet; depth=nd;
    }
    float sd=dot(n,sun), sdb=dot(bump,sun);
    float dayk=smoothstep(-0.12,0.18,sd);
    vec3 sunc=mix(vec3(1.5,0.62,0.28),vec3(1.25,1.18,1.08),smoothstep(0.0,0.35,sd));
    float lit=max(mix(sdb,sd,w),0.0);
    col=albedo*sunc*(lit*1.12)*dayk + albedo*vec3(0.010,0.016,0.035);
    vec3 nl=textureLod(night,st,lod).rgb;
    col+=vec3(1.0,0.55,0.2)*pow(max(nl.r-nl.b*0.55-0.045,0.),1.25)*2.6*(1.-dayk)*(1.-w);
    vec3 rf=reflect(rd,n);
    col+=sunc*w*(pow(max(dot(rf,sun),0.),90.)*0.22+pow(max(dot(rf,sun),0.),12.)*0.04)*dayk;
    // cloud deck, drifting with the surface
    vec3 cm=roty(m,time*0.004);
    vec3 wv=vec3(fbm(cm*3.),fbm(cm*3.+5.),fbm(cm*3.+9.));
    float cl=smoothstep(0.52,0.80,fbm(cm*4.2+wv*2.4)+0.22*(fbm(cm*21.+wv*4.)-0.5));
    cl*=1.-0.35*drain;
    col=mix(col, sunc*max(sd+0.06,0.)*1.05+vec3(0.006,0.010,0.022), cl*0.72);
    if(wind>0.){
      float speed=sqrt(max(1.-m.y*m.y,0.));            // cos(latitude)
      float lon=atan(n.x,n.z);
      float lane=floor(asin(clamp(n.y,-1.,1.))*70.);
      float hh=hash(vec3(lane,2.,7.));
      float s=fract(lon*(3.0+4.0*hh)/(2.*PI)-windphase*speed*(0.6+0.8*hh)+hh*7.);
      float streak=pow(s,9.)*step(0.25,hash(vec3(lane,floor(lon*(3.0+4.0*hh)/(2.*PI)-windphase*speed*(0.6+0.8*hh)+hh*7.),1.)));
      col+=vec3(1.3,0.78,0.42)*streak*wind*speed*speed*0.75;
    }
    if(ring_k>0.){
      float lat=asin(clamp(n.y,-1.,1.));
      float dl=abs(lat-ring_lat)/max(fwidth(lat),1e-5);
      col=mix(col,vec3(3.2,1.7,0.6),ring_k*(1.-smoothstep(1.2,2.6,dl)));
    }
    float fres=pow(1.-max(dot(n,-rd),0.),2.6);
    col+=mix(vec3(0.10,0.27,0.75),vec3(0.9,0.35,0.12),smoothstep(0.3,0.0,abs(sd))*0.7)*fres*(0.08+0.95*dayk);
  } else {
    col=stars(rd);
    float tc=-b/a;
    if(tc>0.){
      vec3 cp=ro2+rd2*tc; float hgt=max(length(cp)-1.,0.);
      float sd=dot(normalize(cp),sun);
      vec3 atm=mix(vec3(0.06,0.20,0.65),vec3(1.2,0.45,0.15),smoothstep(0.4,0.0,abs(sd))*0.7);
      col+=atm*(exp(-hgt*75.)*0.8+exp(-hgt*16.)*0.14)*(0.12+1.3*smoothstep(-0.25,0.35,sd));
    }
  }
  o=vec4(col,1.);
}
"""


def geo(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.array([np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)])


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        Image.MAX_IMAGE_PIXELS = None
        self.tex = [r.image_texture(HI / "day_16k.jpg"), r.image_texture(HI / "BlackMarble_2016_3km.jpg"),
                    r.image_texture(HI / "water_16k.png")]
        h = np.load(HI / "height.npy")
        t = r.ctx.texture(h.shape[::-1], 1, np.ascontiguousarray(h, "f4").tobytes(), dtype="f4")
        t.build_mipmaps()
        t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.tex.append(t)

    def render(self, t, p, dur):
        u = t / dur

        def val(name, default):
            keys = p.get(name)
            if not keys:
                return np.array(default, float)
            if len(keys) == 1:
                return np.array(keys[0][1:], float)
            return Track([(k[0], k[1:]) for k in keys])(u)

        lon, lat, dist, ox, oy = val("cam", [0, 15, 3.6, 0, 0])
        pos = geo(lon, lat) * dist
        f = -pos / np.linalg.norm(pos)
        right = np.cross(f, [0, 1, 0]); right /= np.linalg.norm(right)
        up = np.cross(right, f)
        spin = np.radians(val("spin", [0])[0])
        sun = geo(*val("sun", [lon + 35, 12]))
        ring = val("ring", [0, 0])
        w = val("wind", [0])[0]
        uniforms = dict(cam_pos=tuple(pos), cam_r=tuple(right), cam_u=tuple(up), cam_f=tuple(f), sun=tuple(sun),
                        off=(ox, oy), tanf=np.tan(np.radians(18)), aspect=self.r.w / self.r.h, time=t, spin=spin,
                        drain=val("drain", [0])[0], wind=w, windphase=t * 0.55, ring_lat=np.radians(ring[0]),
                        ring_k=ring[1], flat_=val("flat", [0.0034])[0], s_ref=S_REF)
        for k, v in uniforms.items():
            if k in self.prog:
                self.prog[k].value = v if isinstance(v, tuple) else float(v)
        for i, (name, tex) in enumerate(zip(("day", "night", "water", "height"), self.tex)):
            if name in self.prog:
                tex.use(i)
                self.prog[name] = i
        self.r.scene_fbo.use()
        self.r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.r.fullscreen(self.prog)
        return 0.0
