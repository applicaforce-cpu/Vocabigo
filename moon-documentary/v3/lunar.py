"""The lunar surface: ray-marched craters and regolith, a suited astronaut, boot prints, Earth in a black sky.

render(t, p): p["cam"] rows [second, eye xyz, look xyz]; p["dissolve"] = (start, end) takes the Moon away.
"""
import moderngl
from core import ROOT, FULLSCREEN_VS, ease
from common3d import CAM_GLSL, track, camera, put, direction
from glsl import COMMON

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D marble, night;
uniform vec3 sun, earthDir;
uniform float dissolve, earthR;
""" + COMMON + CAM_GLSL + """
vec2 hash2(vec2 c){ return vec2(hash(vec3(c,3.)),hash(vec3(c,7.))); }
float crater2(vec2 p, float freq, float density){
  vec2 q=p*freq, c=floor(q), f=fract(q); float h=0.;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){
    vec2 o=vec2(x,y), id=c+o;
    if(hash(vec3(id,11.))>density) continue;
    float rad=0.14+0.36*pow(hash(vec3(id,5.)),2.);
    float r=length(o+hash2(id)-f)/rad;
    if(r<1.9) h+=(-smoothstep(1.05,0.0,r)*0.55 + exp(-pow((r-1.05)*2.8,2.))*0.20)*rad/freq;
  }
  return h;
}
/* boot prints walking from behind the camera up to the astronaut at z=9 */
float prints(vec2 p){
  if(p.y>8.8||p.y<0.5||abs(p.x)>1.6) return 0.;
  float k=floor(p.y/0.52); float side=mod(k,2.)*2.-1.;
  vec2 c=vec2(side*0.17+0.22*sin(k*0.37), (k+0.5)*0.52);
  vec2 d=(p-c)/vec2(0.085,0.165); float r=length(d);
  float tread=0.6+0.4*step(0.0,sin(d.y*14.));
  return smoothstep(1.0,0.75,r)*-0.028*tread + exp(-pow((r-1.15)*4.,2.))*0.010;
}
float ground(vec2 p, int oct){
  float h=(vnoise2(p*0.035)-0.5)*3.4+(vnoise2(p*0.11)-0.5)*0.9;
  float open_=smoothstep(2.0,16.0,length(vec2(p.x,(p.y-6.)*0.55)));      // level ground along the walk
  h*=smoothstep(3.0,22.0,length(p-vec2(0.,7.)));
  h+=(crater2(p,0.045,0.6)+crater2(p+17.,0.17,0.55))*open_+crater2(p+41.,0.62,0.45)*0.9;
  if(oct>1) h+=crater2(p+5.,2.3,0.45)*0.8+(vnoise2(p*3.1)-0.5)*0.035+(vnoise2(p*11.)-0.5)*0.012;
  if(oct>2) h+=(vnoise2(p*37.)-0.5)*0.006+prints(p);
  return h;
}
/* ---- astronaut, facing away from the camera (towards Earth) ---- */
float capsule(vec3 p, vec3 a, vec3 b, float r){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-r; }
float box(vec3 p, vec3 b, float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float smin(float a,float b,float k){ float h=clamp(0.5+0.5*(b-a)/k,0.,1.); return mix(b,a,h)-k*h*(1.-h); }
const vec3 MAN=vec3(0.,0.,9.);
vec2 man(vec3 p){                      // distance, material (0 suit, 1 pack, 2 helmet, 3 boot)
  p-=MAN; p.y-=ground(MAN.xz,2)-0.03; p/=1.18;
  vec3 m=vec3(abs(p.x),p.y,p.z);
  float d=capsule(m,vec3(0.13,0.16,0.0),vec3(0.14,0.52,0.01),0.105);
  d=smin(d,capsule(m,vec3(0.14,0.52,0.01),vec3(0.11,0.92,0.0),0.128),0.05);
  d=smin(d,capsule(p,vec3(0.,0.98,0.),vec3(0.,1.40,0.),0.235),0.09);
  d=smin(d,capsule(m,vec3(0.25,1.40,0.0),vec3(0.40,1.11,0.02),0.105),0.06);
  d=smin(d,capsule(m,vec3(0.40,1.11,0.02),vec3(0.43,0.82,0.07),0.085),0.04);
  d=min(d,length(m-vec3(0.44,0.74,0.08))-0.078);
  d+=0.007*sin(p.y*46.+3.*noise(p*7.))*smoothstep(0.2,0.0,abs(p.y-0.55)) + (noise(p*26.)-0.5)*0.012;
  vec2 r=vec2(d,0.);
  float boot=box(m-vec3(0.135,0.075,0.04),vec3(0.105,0.085,0.19),0.06);
  if(boot<r.x) r=vec2(boot,3.);
  float pack=box(p-vec3(0.,1.27,-0.27),vec3(0.255,0.355,0.125),0.05);
  pack=min(pack,box(p-vec3(0.,1.66,-0.25),vec3(0.19,0.055,0.09),0.03));
  pack=min(pack,capsule(m,vec3(0.22,1.55,-0.22),vec3(0.16,1.60,0.02),0.022));
  if(pack<r.x) r=vec2(pack,1.);
  float helm=length(p-vec3(0.,1.72,0.01))-0.19;
  if(helm<r.x) r=vec2(helm,2.);
  r.x*=1.18;
  return r;
}
float manShadow(vec3 p){
  float t=0.05, res=1.;
  for(int i=0;i<34;i++){ vec3 q=p+sun*t; float d=man(q).x; res=min(res,12.*d/t); t+=max(d,0.02); if(res<0.01||t>7.) break; }
  return clamp(res,0.,1.);
}
float terrainShadow(vec3 p){
  float t=0.06, res=1.;
  for(int i=0;i<28;i++){ vec3 q=p+sun*t; float h=q.y-ground(q.xz,2); res=min(res,22.*h/t); t+=max(0.04,t*0.16); if(res<0.01||t>25.) break; }
  return clamp(res,0.,1.);
}
vec3 sky(vec3 d){
  vec3 c=stars(d,0.,0.20+0.45*dissolve)+milkyway(d,normalize(vec3(0.6,0.55,0.6)))*(0.10+0.5*dissolve);
  float m=dot(d,earthDir);
  float r=acos(clamp(m,-1.,1.))/earthR;
  if(r<1.0){
    vec3 rx=normalize(cross(vec3(0,1,0),earthDir)), ry=cross(earthDir,rx);
    vec2 q=vec2(dot(d,rx),dot(d,ry))/sin(earthR);
    vec3 n=vec3(q, sqrt(max(1.-dot(q,q),0.)));
    float tl=0.38; n=vec3(n.x, cos(tl)*n.y+sin(tl)*n.z, -sin(tl)*n.y+cos(tl)*n.z);
    float a=0.45+time*0.012; vec3 g=vec3(cos(a)*n.x+sin(a)*n.z, n.y, -sin(a)*n.x+cos(a)*n.z);
    vec2 st=vec2(atan(g.x,g.z)/(2.*PI)+0.5, 0.5-asin(clamp(g.y,-1.,1.))/PI);
    vec3 dm=textureLod(marble,st,3.0).rgb, nt=textureLod(night,st,2.0).rgb;
    vec3 es=normalize(vec3(-0.85,0.25,0.35)); vec3 vn=vec3(q, sqrt(max(1.-dot(q,q),0.)));
    float sd=dot(vn,es), day=smoothstep(-0.12,0.25,sd);
    float cl=smoothstep(0.50,0.82,fbm(g*3.6+fbm(g*7.)*1.7)+0.2*(noise(g*30.)-0.5));
    vec3 e=pow(dm,vec3(1.5))*max(sd,0.)*1.5;
    e=mix(e,vec3(1.0,0.98,0.95)*max(sd+0.05,0.)*1.1,cl*0.85);
    e+=vec3(1.0,0.55,0.2)*pow(max(nt.r-nt.b*0.55-0.045,0.),1.25)*2.6*(1.-day)*(1.-cl);
    e+=vec3(0.001,0.003,0.009);
    e+=vec3(0.07,0.22,0.65)*pow(1.-vn.z,2.2)*(0.15+1.2*day);
    c=mix(c,e,smoothstep(1.0,0.985,r));
  }
  c+=vec3(0.08,0.22,0.62)*exp(-max(r-1.,0.)*16.)*step(1.0,r)*0.45;
  return c;
}
void main(){
  vec3 rd=camRay(uv);
  float tg=1e9, tm=1e9;
  if(rd.y<0.12){
    float t=0.1, pt=0.1;
    for(int i=0;i<170;i++){
      vec3 p=cam_pos+rd*t; float h=p.y-ground(p.xz,t<30.?2:1);
      if(h<0.){ for(int k=0;k<7;k++){ float m=0.5*(pt+t); vec3 q=cam_pos+rd*m; if(q.y-ground(q.xz,t<14.?3:2)<0.) t=m; else pt=m; } tg=t; break; }
      pt=t; t+=max(h*0.5, 0.006*t+0.012);
      if(t>220.) break;
    }
  }
  vec2 mm=vec2(0.);
  { vec3 oc=cam_pos-(MAN+vec3(0.,1.1,0.)); float b=dot(oc,rd), disc=b*b-(dot(oc,oc)-1.9*1.9);
    if(disc>0.){ float t=max(-b-sqrt(disc),0.01), tend=-b+sqrt(disc);
      for(int i=0;i<80;i++){ vec2 m=man(cam_pos+rd*t); if(m.x<0.0009*t){ tm=t; mm=m; break; } t+=m.x*0.85; if(t>min(tend,tg)) break; } } }
  vec3 col=sky(rd);
  if(tm<tg){
    vec3 p=cam_pos+rd*tm; vec2 e=vec2(0.004,0);
    vec3 n=normalize(vec3(man(p+e.xyy).x-man(p-e.xyy).x, man(p+e.yxy).x-man(p-e.yxy).x, man(p+e.yyx).x-man(p-e.yyx).x));
    vec3 alb=vec3(0.62,0.62,0.60);
    if(mm.y==1.) alb=vec3(0.54,0.54,0.53);
    if(mm.y==3.) alb=vec3(0.22,0.21,0.20);
    vec3 q=(p-MAN)/1.18; q.y-=ground(MAN.xz,2)/1.18;
    if(mm.y==0.){ alb*=1.-0.35*smoothstep(0.012,0.0,abs(q.y-0.56))-0.30*smoothstep(0.012,0.0,abs(q.y-0.98)); }
    if(mm.y==1.){ alb*=1.-0.4*step(0.982,fract(q.y*6.3))-0.3*smoothstep(0.012,0.,abs(abs(q.x)-0.16)); }
    if(mm.y<0.5 && abs(q.x)>0.3) alb=mix(alb,vec3(0.45,0.05,0.04),smoothstep(0.02,0.0,abs(q.y-1.27)));
    alb*=0.9+0.2*noise(p*60.);
    float ndl=max(dot(n,sun),0.), sh=manShadow(p+n*0.01);
    float bounce=max(-n.y*0.5+0.5,0.);
    col=alb*(vec3(1.0,0.96,0.90)*ndl*sh*1.45 + vec3(0.055,0.055,0.058)*bounce + vec3(0.012,0.020,0.040)*max(dot(n,earthDir),0.)*4.);
    float rim=pow(1.-max(dot(n,-rd),0.),3.);
    col+=vec3(0.10,0.20,0.45)*rim*max(dot(n,earthDir)+0.3,0.)*0.5;
    if(mm.y==2.){ vec3 r=reflect(rd,n); col=col*0.8+sky(r)*0.2+vec3(1.)*pow(max(dot(r,sun),0.),60.)*0.8*sh; }
    col=mix(col,sky(rd),dissolve);
  } else if(tg<1e8){
    vec3 p=cam_pos+rd*tg; float e=max(0.004,tg*0.0011); int oct=tg<14.?3:2;
    float h0=ground(p.xz,oct);
    vec3 n=normalize(vec3(h0-ground(p.xz+vec2(e,0),oct), e, h0-ground(p.xz+vec2(0,e),oct)));
    float alb=0.20*(0.75+0.5*vnoise2(p.xz*0.23))*(0.86+0.28*vnoise2(p.xz*4.3))*(0.88+0.24*vnoise2(p.xz*23.));
    float sh=terrainShadow(p+n*0.008);
    if(tg<25.) sh*=manShadow(p+n*0.008);
    float ndl=max(dot(n,sun),0.);
    float ndv=max(dot(n,-rd),0.02);
    float ls=ndl/(ndl+ndv);                                   // regolith back-scatter (Lommel-Seeliger)
    col=vec3(alb)*vec3(1.02,0.99,0.94)*(mix(ndl,ls*1.5*step(0.001,ndl),0.5)*sh*2.05+0.024);
    col+=vec3(0.010,0.018,0.038)*alb*3.*max(dot(n,earthDir),0.);
    col=mix(col,sky(rd),dissolve);
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        hi = ROOT / "assets/earth/hires"
        self.marble = r.image_texture(hi / "day_16k.jpg")
        self.night = r.image_texture(hi / "BlackMarble_2016_3km.jpg")

    def render(self, t, p, dur):
        r = self.r
        v = track(p["cam"], t)
        d = p.get("dissolve")
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.marble.use(0)
        self.night.use(1)
        put(self.prog, marble=0, night=1, **camera(v[:3], v[3:], p.get("fov", 46)), time=t + p.get("t0", 0.0),
            sun=direction(-112, 21), earthDir=direction(2.0, 12.5), earthR=0.125,
            dissolve=0.0 if d is None else ease(t, *d))
        r.fullscreen(self.prog)
        return 0.0
