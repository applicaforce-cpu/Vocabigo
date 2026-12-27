"""Hatchlings crossing a beach at night towards the brighter sea; then lamps come on behind the shore.

render(t, p): p["cam"] rows; p["lamps"] = (start, end) lamps fade in and some hatchlings turn to them.
"""
import numpy as np
import moderngl
from core import FULLSCREEN_VS, ease
from common3d import CAM_GLSL, track, camera, put
from glsl import COMMON

N = 16
LAMP = np.array([6.5, 1.5, 4.6])

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform vec4 turtle[16];        /* x, z, heading (0 = towards +z, the sea), stride phase */
uniform float lamps;
uniform vec3 lampPos;
""" + COMMON + CAM_GLSL + """
float water(vec2 p){ return -0.10+0.020*sin(p.y*2.6+time*1.9+2.*vnoise2(p*0.7))*smoothstep(3.6,5.,p.y)+(vnoise2(p*3.+time*0.6)-0.5)*0.012; }
float sandH(vec2 p){
  float h=(3.3-p.y)*0.035;
  if(p.y<-3.) h+=smoothstep(-3.,-9.,p.y)*(0.5+0.7*vnoise2(p*0.45));
  h+=(vnoise2(p*1.3)-0.5)*0.05+(vnoise2(p*6.)-0.5)*0.014+(vnoise2(p*27.)-0.5)*0.004;
  return h;
}
float ell(vec3 p, vec3 r){ float k0=length(p/r), k1=length(p/(r*r)); return k0*(k0-1.)/k1; }
float smin(float a,float b,float k){ float h=clamp(0.5+0.5*(b-a)/k,0.,1.); return mix(b,a,h)-k*h*(1.-h); }
/* one hatchling in its own frame: +z is forward, length about 8 cm (drawn at 1.0 = 1 m) */
vec2 hatchling(vec3 p, float ph){
  float s=sin(ph);
  float shell=ell(p-vec3(0.,0.030,0.),vec3(0.040,0.025,0.052));
  shell=max(shell,-(p.y-0.022));
  float body=ell(p-vec3(0.,0.024,0.),vec3(0.036,0.014,0.048));
  float head=ell(p-vec3(0.,0.033+0.004*s,0.062),vec3(0.017,0.015,0.022));
  body=smin(body,head,0.010);
  vec3 m=vec3(abs(p.x),p.y,p.z); float side=sign(p.x);
  float a=0.35+0.55*sin(ph+(side>0.?0.:0.5));
  vec3 q=m-vec3(0.032,0.020,0.028); q.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*q.xz;
  float flip=ell(q-vec3(0.036,0.,-0.004),vec3(0.042,0.0055,0.014));
  float b=-0.5+0.3*sin(ph+3.14);
  vec3 w=m-vec3(0.027,0.018,-0.036); w.xz=mat2(cos(b),-sin(b),sin(b),cos(b))*w.xz;
  float rear=ell(w-vec3(0.018,0.,-0.006),vec3(0.022,0.005,0.012));
  float skin=smin(body,min(flip,rear),0.006);
  return shell<skin ? vec2(shell,1.) : vec2(skin,0.);
}
const float SCALE=1.7;
vec3 toLocal(vec3 p, vec4 T){
  vec3 q=p-vec3(T.x, sandH(T.xy)-0.004, T.y);
  float c=cos(T.z), s=sin(T.z);
  return vec3(c*q.x - s*q.z, q.y, s*q.x + c*q.z)/SCALE;
}
vec3 turtles(vec3 p){                       // distance, material, index
  vec3 r=vec3(1e9,0.,0.);
  for(int i=0;i<16;i++){
    vec4 T=turtle[i];
    float bound=length(p.xz-T.xy)-0.135*SCALE;
    if(bound>0.02){ if(bound<r.x) r.x=bound; continue; }
    vec2 h=hatchling(toLocal(p,T),T.w);
    h.x*=SCALE;
    if(h.x<r.x) r=vec3(h.x,h.y,float(i));
  }
  return r;
}
/* paired flipper tracks trailing behind each hatchling */
float tracks(vec2 p){
  float d=0.;
  for(int i=0;i<16;i++){
    vec4 T=turtle[i]; vec2 f=vec2(sin(T.z),cos(T.z)); vec2 r=p-T.xy;
    float back=-dot(r,f), side=abs(r.x*f.y-r.y*f.x);
    if(back<0.03||back>1.1||side>0.13) continue;
    float dots=smoothstep(0.35,0.8,abs(sin(back*62.+float(i))));
    d=max(d,exp(-pow((side-0.072)*55.,2.))*dots*(1.-back/1.1));
  }
  return d;
}
vec3 skyCol(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.012,0.024,0.055),vec3(0.0015,0.004,0.016),smoothstep(0.,0.5,h));
  c+=vec3(0.075,0.125,0.205)*exp(-h*9.)*(0.55+0.45*max(d.z,0.));                 // the open-sea horizon is brightest
  c+=milkyway(d,normalize(vec3(0.80,-0.55,-0.12)))*1.7*smoothstep(0.,0.1,h);
  c+=stars(d,time,0.9*smoothstep(0.,0.08,h));
  return c;
}
const vec3 LAMPCOL=vec3(1.0,0.55,0.18);
vec3 lampLight(vec3 p, vec3 n){
  vec3 sum=vec3(0.);
  for(int i=0;i<3;i++){
    vec3 lp=lampPos+vec3(float(i)*1.2,0.12*float(i),-float(i)*2.0);
    vec3 l=lp-p; float d2=dot(l,l);
    sum+=LAMPCOL*max(dot(n,l/sqrt(d2))*0.8+0.2,0.)*18./(d2+14.);
  }
  return sum*lamps*0.55;
}
void main(){
  vec3 rd=camRay(uv);
  float tg=-1.;
  { float t=0.05, pt=0.05;
    for(int i=0;i<160;i++){ vec3 p=cam_pos+rd*t; float h=p.y-sandH(p.xz);
      if(h<0.){ for(int k=0;k<7;k++){ float m=0.5*(pt+t); vec3 q=cam_pos+rd*m; if(q.y<sandH(q.xz)) t=m; else pt=m; } tg=t; break; }
      pt=t; t+=max(h*0.6, 0.004+t*0.008); if(t>60.) break; } }
  float tw=rd.y<-0.0005 ? (-0.10-cam_pos.y)/rd.y : -1.;
  if(tw>0.) tw=(water((cam_pos+rd*tw).xz)-cam_pos.y)/rd.y;
  float tt=-1.; vec3 hit=vec3(0.);
  { float t=0.05, lim=tg>0.?tg:12.;
    for(int i=0;i<110;i++){ vec3 r=turtles(cam_pos+rd*t); if(r.x<0.0006*t+0.0002){ tt=t; hit=r; break; } t+=r.x*0.9; if(t>min(lim,12.)) break; } }
  vec3 key=normalize(vec3(-0.25,0.32,0.90));
  vec3 col; float depthT;
  if(tt>0.){
    vec3 p=cam_pos+rd*tt; vec2 e=vec2(0.0015,0);
    vec3 n=normalize(vec3(turtles(p+e.xyy).x-turtles(p-e.xyy).x, turtles(p+e.yxy).x-turtles(p-e.yxy).x, turtles(p+e.yyx).x-turtles(p-e.yyx).x));
    vec3 lp=toLocal(p,turtle[int(hit.z)]);
    vec3 alb=vec3(0.075,0.078,0.072);
    if(hit.y==1.){
      float plate=abs(sin(lp.z*190.))*abs(sin(lp.x*190.+step(0.5,fract(lp.z*30.))*1.57));
      alb=vec3(0.120,0.100,0.072)*(0.30+1.0*smoothstep(0.05,0.35,plate));
      alb*=1.-0.35*smoothstep(0.004,0.0,abs(lp.x));
    } else alb*=0.75+0.6*noise(lp*420.);
    float ndl=max(dot(n,key),0.);
    col=alb*(vec3(0.55,0.75,1.15)*ndl*1.5+vec3(0.10,0.16,0.30)*(0.5+0.5*n.y)+lampLight(p,n)*2.2);
    col+=vec3(0.16,0.27,0.46)*pow(1.-max(dot(n,-rd),0.),3.)*max(n.z+0.6,0.)*0.55;
    col+=vec3(0.30,0.45,0.70)*pow(max(dot(reflect(rd,n),key),0.),22.)*0.35;
    depthT=tt;
  } else if(tg>0. && (tw<0.||tg<tw)){
    vec3 p=cam_pos+rd*tg; float e=0.004+tg*0.002; float h=sandH(p.xz);
    vec3 n=normalize(vec3(h-sandH(p.xz+vec2(e,0)), e, h-sandH(p.xz+vec2(0,e))));
    float grain=0.78+0.44*vnoise2(p.xz*95.);
    vec3 alb=vec3(0.20,0.155,0.105)*(0.8+0.4*vnoise2(p.xz*4.))*mix(grain,1.,smoothstep(1.5,7.,tg));
    float wet=smoothstep(-0.035,-0.085,h+0.012*sin(time*1.9+p.x*2.));
    alb*=1.-0.5*wet;
    float occ=1.; for(int i=0;i<16;i++){ vec2 d=p.xz-turtle[i].xy; occ*=1.-0.65*exp(-dot(d,d)/0.009); }
    alb*=1.-0.55*tracks(p.xz);
    col=alb*(vec3(0.50,0.70,1.10)*max(dot(n,key),0.)*0.95+vec3(0.10,0.17,0.32)*0.8+lampLight(p,n))*occ;
    if(wet>0.01){ vec3 r=reflect(rd,n); r.y=abs(r.y); col+=skyCol(r)*wet*(0.15+0.6*pow(1.-max(-rd.y,0.),5.)); }
    depthT=tg;
  } else if(tw>0.){
    vec3 p=cam_pos+rd*tw; float e=0.03+tw*0.004; float w0=water(p.xz);
    vec3 n=normalize(vec3((w0-water(p.xz+vec2(e,0)))*2., e, (w0-water(p.xz+vec2(0,e)))*2.));
    n=normalize(mix(n,vec3(0,1,0),smoothstep(10.,120.,tw)));
    vec3 r=reflect(rd,n); r.y=abs(r.y);
    float fres=0.04+0.96*pow(1.-max(dot(n,-rd),0.),5.);
    col=mix(vec3(0.001,0.006,0.012),skyCol(r),fres);
    float depth=water(p.xz)-sandH(p.xz);
    float lace=smoothstep(0.35,0.75,0.6*vnoise2(p.xz*9.+time)+0.4*vnoise2(p.xz*26.-time*1.3));
    float roll=smoothstep(0.55,0.95,sin(p.z*1.7+time*1.9+1.5*vnoise2(p.xz*0.6)))*smoothstep(0.55,0.1,depth);
    col=mix(col,vec3(0.085,0.125,0.19),clamp(smoothstep(0.035,0.0,depth)+roll*0.8,0.,1.)*lace);
    depthT=tw;
  } else { col=skyCol(rd); depthT=-1.; }
  if(depthT>0.) col=mix(col,vec3(0.030,0.052,0.095),1.-exp(-depthT*0.012));
  /* the lamps themselves, with glare */
  for(int i=0;i<3;i++){
    vec3 lp=lampPos+vec3(float(i)*1.2,0.12*float(i),-float(i)*2.0)-cam_pos;
    float dl=length(lp); float m=max(dot(rd,lp/dl),0.);
    float vis=(depthT<0.||depthT>dl-0.5)?1.:0.25;
    col+=LAMPCOL*lamps*(smoothstep(0.999965,0.999990,m)*14.*vis + pow(m,1400.)*0.55 + pow(m,60.)*0.07);
    vec3 foot=vec3(lp.x, sandH((lp+cam_pos).xz)-cam_pos.y, lp.z);
    float hh=clamp(dot(rd*dl-foot, lp-foot)/dot(lp-foot,lp-foot),0.,1.);
    if(length(rd*dot(foot+(lp-foot)*hh,rd)-(foot+(lp-foot)*hh))<0.035 && (depthT<0.||depthT>dl-0.5)) col=mix(col,vec3(0.003),lamps*0.9);
  }
  /* shallow focus: the eye is on the hatchlings */
  o=vec4(col*1.75,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        rng = np.random.default_rng(4)
        self.start = np.column_stack([rng.uniform(-0.85, 0.85, N), rng.uniform(-0.55, 2.3, N)])
        self.start[:4] = [(-0.17, 0.28), (0.21, 0.55), (-0.45, 0.95), (0.55, 0.15)]      # near the lens
        self.speed = rng.uniform(0.060, 0.115, N)
        self.head = rng.uniform(-0.22, 0.22, N)
        self.phase = rng.uniform(0, 6.3, N)
        self.stray = np.zeros(N, bool)
        self.stray[[1, 3, 6, 9, 12]] = True
        self.path = {}

    def turtles(self, t, lamps):
        """Positions are integrated from the start so turns are smooth and repeatable."""
        step = 1 / 30
        pos, head = self.start.copy(), self.head.copy()
        x = 0.0
        while x < t - 1e-9:
            k = 0.0 if lamps is None else ease(x, lamps[0] + 0.5, lamps[0] + 2.0)
            to = np.arctan2(LAMP[0] - pos[:, 0], LAMP[2] - pos[:, 1])
            want = np.where(self.stray, self.head * (1 - k) + to * k, self.head)
            head += np.clip(want - head, -1.3 * step, 1.3 * step)
            gait = 0.55 + 0.75 * np.maximum(np.sin(self.phase + x * 8.0), 0)
            d = self.speed * gait * step
            pos[:, 0] += np.sin(head) * d
            pos[:, 1] += np.cos(head) * d
            x += step
        return np.column_stack([pos, head, self.phase + t * 8.0]).astype("f4")

    def render(self, t, p, dur):
        r = self.r
        v = track(p["cam"], t)
        lm = p.get("lamps")
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.prog["turtle"].write(self.turtles(t, lm).tobytes())
        put(self.prog, **camera(v[:3], v[3:], p.get("fov", 52)), time=t, lampPos=tuple(LAMP),
            lamps=0.0 if lm is None else ease(t, *lm))
        r.fullscreen(self.prog)
        return 0.0
