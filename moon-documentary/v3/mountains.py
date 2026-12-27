"""A mountain lake at night: ray-marched peaks, conifers on the shore, mirror water, Milky Way, aurora.

render(t, p): p["cam"] rows [second, eye xyz, look xyz]; p["aurora"] 0 or 1; p["adapt"] = (start, end).
"""
import moderngl
from core import FULLSCREEN_VS, ease
from common3d import CAM_GLSL, track, camera, put
from glsl import COMMON

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform float aurora, adapt;
""" + COMMON + CAM_GLSL + """
float ridge(vec2 p){
  float a=1., s=0., w=1.; mat2 M=mat2(1.6,1.2,-1.2,1.6);
  for(int i=0;i<7;i++){ float n=1.-abs(2.*vnoise2(p)-1.); n*=n; s+=n*a*w; w=clamp(n*1.6,0.,1.); a*=0.5; p=M*p; }
  return s;
}
float land(vec2 p){
  float z=p.y;
  float wall=smoothstep(330.,900.,z+60.*sin(p.x*0.0042));
  float side=smoothstep(130.,520.,abs(p.x-40.*sin(z*0.006))+z*0.04);
  float valley=1.-0.55*exp(-pow(p.x/260.,2.));
  return -9.+ridge(p*0.0036+vec2(3.1,1.7))*205.*max(wall*valley,side*0.8);
}
vec3 auroraCol(vec3 rd){
  if(aurora<0.001||rd.y<0.025) return vec3(0.);
  vec3 sum=vec3(0.); float j=hash(vec3(rd*911.));
  for(int i=0;i<46;i++){
    float k=(float(i)+j)/46.;
    float h=1.0+k*1.3;                              // layers of altitude
    vec2 q=rd.xz*(h/(rd.y+0.03));
    float warp=fbm(vec3(q*0.55, time*0.05));
    float dens=0.;
    for(int c=0;c<3;c++){
      float fc=float(c);
      float line=q.y-(2.2+fc*1.7) - 1.3*sin(q.x*0.55+fc*2.3+time*0.11) - 2.2*(warp-0.5);
      float rays=0.35+1.3*pow(vnoise2(vec2(q.x*(7.+fc*2.)+warp*6.-time*0.55, fc*9.)),2.0);
      dens+=exp(-line*line*14.)*rays*(1.-fc*0.22);
    }
    vec3 tint=mix(vec3(0.05,1.0,0.42),vec3(0.10,0.55,0.60),smoothstep(0.15,0.5,k));
    tint=mix(tint,vec3(0.55,0.10,0.62),smoothstep(0.45,0.95,k));
    sum+=tint*dens*exp(-k*2.3)*smoothstep(0.0,0.06,k);
  }
  return sum*0.052*aurora*smoothstep(0.025,0.16,rd.y)*exp(-dot(rd.xz,rd.xz)*0.05);
}
vec3 skyCol(vec3 d, float sharp){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.006,0.014,0.034),vec3(0.0008,0.0022,0.010),smoothstep(0.,0.6,h));
  c+=vec3(0.020,0.030,0.050)*exp(-h*7.);
  c+=milkyway(d,normalize(vec3(0.90,-0.43,0.05)))*(0.8+2.8*adapt)*(1.-0.6*aurora);
  c+=stars(d,time,(0.35+1.0*adapt)*sharp*(1.-0.35*aurora));
  c*=1.+0.7*adapt*(1.-aurora);
  return c+auroraCol(d);
}
/* light arriving from the whole sky: green while the aurora burns */
vec3 ambient(){ return mix(vec3(0.060,0.100,0.185), vec3(0.030,0.115,0.085), aurora); }
float march(vec3 ro, vec3 rd, float tmax){
  float t=1., pt=1.;
  for(int i=0;i<150;i++){
    vec3 p=ro+rd*t; float h=p.y-land(p.xz);
    if(h<0.){ for(int k=0;k<6;k++){ float m=0.5*(pt+t); vec3 q=ro+rd*m; if(q.y<land(q.xz)) t=m; else pt=m; } return t; }
    pt=t; t+=max(h*0.45, 0.6+t*0.006);
    if(t>tmax||(rd.y>0.&&p.y>330.)) break;
  }
  return -1.;
}
vec3 shadeLand(vec3 p, float t){
  float e=0.35+t*0.0016; float h=land(p.xz);
  vec3 n=normalize(vec3(h-land(p.xz+vec2(e,0)), e, h-land(p.xz+vec2(0,e))));
  float snow=smoothstep(14.,42.,p.y+30.*(vnoise2(p.xz*0.05)-0.5))*smoothstep(0.45,0.75,n.y+0.3*(vnoise2(p.xz*0.23)-0.5));
  vec3 rock=vec3(0.075,0.070,0.070)*(0.6+0.8*vnoise2(vec2(p.y*0.35,p.x*0.04)));
  vec3 alb=mix(rock,vec3(0.62,0.66,0.74),snow);
  float key=max(dot(n,normalize(vec3(-0.55,0.55,-0.35))),0.);
  vec3 col=alb*(ambient()*(1.2+1.4*n.y)*(1.+0.9*adapt) + vec3(0.16,0.23,0.40)*key);
  vec3 haze=mix(vec3(0.008,0.015,0.033),vec3(0.008,0.035,0.032),aurora);
  return mix(col,haze,1.-exp(-t*0.00055));
}
/* conifers on the near shores */
float tree(vec3 p, out float base){
  float cell=5.5; vec2 id=floor(p.xz/cell); float d=1e9; base=0.;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){
    vec2 c=id+vec2(x,y); vec2 q=(c+0.2+0.6*vec2(hash(vec3(c,1.)),hash(vec3(c,2.))))*cell;
    float shore=abs(q.x-6.*sin(q.y*0.04))-(17.+q.y*0.13+9.*vnoise2(q*0.05));
    if(shore<0.||q.y>210.||q.y<14.) continue;
    float H=4.5+8.*pow(hash(vec3(c,3.)),1.5); float g=min(shore*0.12,3.);
    vec3 r=p-vec3(q.x,g,q.y); float k=clamp(r.y/H,0.,1.);
    float tier=fract(k*9.);
    float rad=(1.-k)*H*0.19*(0.55+0.55*(1.-tier))+0.06;
    float e=max(length(r.xz)-rad, max(-r.y, r.y-H));
    if(e<d){ d=e; base=g; }
  }
  return d*0.55;
}
float trees(vec3 ro, vec3 rd, float tmax){
  float t=8.;
  for(int i=0;i<90;i++){
    vec3 p=ro+rd*t; float b;
    float away=(17.+p.z*0.13)-abs(p.x-6.*sin(p.z*0.04));
    float d;
    if(away>6.) d=away-4.; else if(p.y>17.) d=p.y-15.; else d=min(tree(p,b),3.);
    d+= (noise(p*4.)-0.5)*0.22*step(d,0.6);
    if(d<0.004*t*0.3) return t;
    t+=max(d,0.03);
    if(t>min(tmax,240.)) break;
  }
  return -1.;
}
float shoreLine(vec2 p){ return abs(p.x-6.*sin(p.y*0.04))-(17.+p.y*0.13+9.*vnoise2(p*0.05)); }
vec3 scene(vec3 ro, vec3 rd, float sharp, int withTrees){
  float t=march(ro,rd,2200.);
  float tt=withTrees==1? trees(ro,rd,t>0.?t:1e9) : -1.;
  if(tt>0.){ vec3 p=ro+rd*tt; float n=noise(p*3.);
    return mix(vec3(0.0012,0.0022,0.0032)+ambient()*0.10*n*smoothstep(1.,9.,p.y), vec3(0.008,0.016,0.032), 1.-exp(-tt*0.002)); }
  if(t>0.) return shadeLand(ro+rd*t,t);
  return skyCol(rd,sharp);
}
void main(){
  vec3 rd=camRay(uv);
  float tw=rd.y<0. ? -cam_pos.y/rd.y : -1.;
  float tl=march(cam_pos,rd,tw>0.?min(tw,2200.):2200.);
  float tt=trees(cam_pos,rd,tl>0.?tl:(tw>0.?tw:1e9));
  vec3 col;
  if(tt>0.||tl>0.||tw<0.){
    col=scene(cam_pos,rd,1.,1);
  } else {
    vec3 p=cam_pos+rd*tw;
    float shore=shoreLine(p.xz);
    if(shore>0.){                                             // stony bank
      float n=vnoise2(p.xz*1.3)*0.6+vnoise2(p.xz*5.)*0.4;
      col=vec3(0.035,0.040,0.050)*n*n*(ambient()*22.);
      col=mix(col,vec3(0.008,0.016,0.032),1.-exp(-tw*0.002));
    } else {
      float a=time*0.6;
      vec2 g=vec2(vnoise2(p.xz*vec2(0.35,0.9)+vec2(a*0.4,a))-0.5, vnoise2(p.xz*vec2(0.9,0.35)-vec2(a,a*0.3)+9.)-0.5)*0.022
            +vec2(0.,vnoise2(p.xz*vec2(0.08,0.55)+a*0.5)-0.5)*0.018;
      vec3 n=normalize(vec3(g.x,1.,g.y));
      vec3 r=reflect(rd,n); r.y=abs(r.y);
      float fres=0.25+0.75*pow(1.-max(-rd.y,0.),4.);
      col=scene(p+vec3(0.,0.05,0.),r,0.55,1)*fres+vec3(0.0006,0.0022,0.0045);
    }
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)

    def render(self, t, p, dur):
        r = self.r
        v = track(p["cam"], t)
        a = p.get("adapt")
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        put(self.prog, **camera(v[:3], v[3:], p.get("fov", 58)), time=t, aurora=float(p.get("aurora", 0.0)),
            adapt=1.0 if a is None else ease(t, *a))
        r.fullscreen(self.prog)
        return 0.0
