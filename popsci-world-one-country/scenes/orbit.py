"""Earth circling the Sun without spinning: the pin keeps facing the same way among the stars,
so it passes once through day and once through night in a year. Schematic, not to scale.

params: year [u0, u1]  fraction of the orbit at the start and end of the shot; tilt_cam degrees
"""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL, ROOT, ease
from PIL import Image

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D day;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, earth;
uniform float tanf, aspect, time, done;
""" + NOISE_GLSL + """
const float PI=3.14159265, RO=3.2, RE=0.42, RS=0.62;
float sph(vec3 ro, vec3 rd, vec3 c, float r){ vec3 q=ro-c; float b=dot(q,rd), h=b*b-dot(q,q)+r*r;
  return h<0.? -1. : -b-sqrt(h); }
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  vec3 col=vec3(0.);
  for(int i=0;i<2;i++){ float s=210.+float(i)*180.; vec3 q=rd*s, c=floor(q); float h=hash(c+float(i)*5.);
    if(h>0.984) col+=vec3(0.7,0.78,1.)*smoothstep(0.24,0.,length(fract(q)-0.5))*(h-0.984)*36./(1.+float(i)); }
  float near=1e9;
  float tp=-cam_pos.y/rd.y;                               // orbit, drawn in the plane y=0
  float ts=sph(cam_pos,rd,vec3(0.),RS), te=sph(cam_pos,rd,earth,RE);
  if(ts>0.) near=ts;
  if(te>0.&&te<near) near=te;
  if(tp>0.&&tp<near){ vec3 h=cam_pos+rd*tp; float d=abs(length(h.xz)-RO)/max(fwidth(length(h.xz)),1e-4);
    float ang=fract(atan(h.z,h.x)/(2.*PI)); float travelled=step(ang,done);
    col+=mix(vec3(0.12,0.17,0.30),vec3(1.5,0.85,0.35),travelled)*(1.-smoothstep(0.8,1.8,d)); }
  if(ts>0.&&near==ts){ vec3 n=normalize(cam_pos+rd*ts);
    float g=noise(n*14.+time*0.2)*0.6+noise(n*40.-time*0.3)*0.4;
    col=vec3(3.4,1.9,0.75)*(0.7+0.6*g)*(0.55+0.45*max(dot(n,-rd),0.)); }
  if(te>0.&&near==te){ vec3 n=normalize(cam_pos+rd*te-earth);
    vec2 st=vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI);
    vec3 alb=pow(textureLod(day,st,3.).rgb,vec3(2.0));
    float sd=dot(n,normalize(-earth));
    col=alb*vec3(1.6,1.5,1.35)*max(sd,0.)+alb*0.035;
    float pin=acos(clamp(dot(n,normalize(vec3(0.,0.25,1.))),-1.,1.));
    col=mix(col,vec3(4.,0.6,0.25),1.-smoothstep(0.075,0.095,pin));
    col+=vec3(0.1,0.3,0.8)*pow(1.-max(dot(n,-rd),0.),3.)*(0.2+smoothstep(-0.2,0.4,sd)); }
  float b=max(-dot(cam_pos,rd),0.); float m=length(cam_pos+rd*b);
  if(!(te>0.&&near==te)) col+=vec3(1.5,0.75,0.28)*(exp(-max(m-RS,0.)*3.2)*0.42);
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        Image.MAX_IMAGE_PIXELS = None
        self.day = r.image_texture(ROOT / "assets" / "earth" / "hires" / "day_16k.jpg")

    def render(self, t, p, dur):
        u = t / dur
        y0, y1 = p.get("year", [0.0, 1.0])
        year = y0 + (y1 - y0) * u
        a = year * 2 * np.pi
        earth = 3.2 * np.array([np.cos(a), 0, np.sin(a)])
        el = np.radians(p.get("tilt_cam", 34))
        dist = 9.6 - 0.9 * ease(u, 0, 1)
        az = np.radians(90 + 8 * (u - 0.5))
        pos = dist * np.array([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)])
        f = -pos / np.linalg.norm(pos)
        right = np.cross(f, [0, 1, 0]); right /= np.linalg.norm(right)
        up = np.cross(right, f)
        v = dict(cam_pos=tuple(pos), cam_r=tuple(right), cam_u=tuple(up), cam_f=tuple(f), earth=tuple(earth),
                 tanf=float(np.tan(np.radians(19))), aspect=self.r.w / self.r.h, time=float(t), done=float(year % 1.0001))
        for k, x in v.items():
            if k in self.prog:
                self.prog[k].value = x
        self.day.use(0)
        self.prog["day"] = 0
        self.r.scene_fbo.use()
        self.r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.r.fullscreen(self.prog)
        return 0.0
