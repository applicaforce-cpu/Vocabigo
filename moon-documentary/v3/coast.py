"""A rocky shore from the air in low sunlight, with a tide that still rises and falls, only less far.

render(t, p): p["cam"] rows [second, eye xyz, look xyz]; p["period"] seconds per tide cycle.
The dashed lines mark where high and low water reached when the Moon was still pulling.
"""
import numpy as np
import moderngl
from core import FULLSCREEN_VS
from common3d import CAM_GLSL, track, camera, put, direction
from glsl import COMMON

OLD = 1.25          # metres of rise and fall with the Moon (illustrative)
NEW = OLD * 0.46    # the Sun alone: about 46 % of the lunar tide

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform vec3 sun;
uniform float level, wetline, oldHi, oldLo;
""" + COMMON + CAM_GLSL + """
float fb(vec2 p){ float a=0.5,s=0.; mat2 M=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<5;i++){ s+=a*vnoise2(p); p=M*p; a*=0.5; } return s; }
/* sea to the left (x<0), beach rising to the right, rock outcrops and a cliff */
float coastX(float z){ return 7.*sin(z*0.021)+4.*sin(z*0.057+1.7)+9.*(vnoise2(vec2(z*0.013,4.))-0.5); }
float rocks(vec2 p){
  float x=p.x-coastX(p.y);
  float m=smoothstep(0.56,0.78,fb(p*0.052+7.))*smoothstep(-24.,-6.,x)*smoothstep(34.,12.,x);
  float r=1.-abs(2.*vnoise2(p*0.21)-1.);
  return m*(1.2+4.2*r*r+1.5*fb(p*0.6));
}
float land(vec2 p){
  float x=p.x-coastX(p.y);
  float h=x*0.085 + (x<0.? x*0.06 : 0.);
  h+=0.11*sin(x*2.1+3.*fb(p*0.11))*smoothstep(12.,2.,abs(x));                  // sand ripples
  h+=(fb(p*0.17)-0.5)*0.9;
  float cl=smoothstep(22.,30.,x+9.*(fb(p*0.06)-0.5));                           // cliff
  h+=cl*(10.+5.*fb(p*0.09)+2.2*(1.-abs(2.*vnoise2(p*0.3)-1.)));
  return h+rocks(p);
}
vec3 skyCol(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.95,0.55,0.30),vec3(0.10,0.24,0.52),smoothstep(0.0,0.38,h));
  float m=max(dot(d,sun),0.);
  c+=vec3(1.4,0.75,0.35)*pow(m,8.)*0.45+vec3(3.,2.2,1.4)*pow(m,600.);
  float cl=smoothstep(0.52,0.85,fbm(vec3(d.xz/(h+0.12)*1.3,time*0.02)));
  c=mix(c,mix(vec3(0.85,0.48,0.34),vec3(0.20,0.17,0.24),smoothstep(0.5,0.9,cl)),cl*0.75*smoothstep(0.0,0.12,h));
  return c;
}
float shadow(vec3 p){
  float t=0.3, res=1.;
  for(int i=0;i<36;i++){ vec3 q=p+sun*t; float h=q.y-land(q.xz); res=min(res,9.*h/t); t+=max(0.25,t*0.12); if(res<0.01||q.y>22.) break; }
  return clamp(res,0.,1.);
}
vec3 shadeLand(vec3 p, float t){
  float e=0.02+t*0.0012; float h=land(p.xz);
  vec3 n=normalize(vec3(h-land(p.xz+vec2(e,0)), e, h-land(p.xz+vec2(0,e))));
  float x=p.x-coastX(p.z);
  float rk=clamp(rocks(p.xz)*1.4,0.,1.)+smoothstep(0.85,0.6,n.y);
  rk=clamp(rk,0.,1.);
  vec3 sand=vec3(0.36,0.255,0.150)*(0.82+0.36*vnoise2(p.xz*3.3))*(0.9+0.2*vnoise2(p.xz*17.));
  sand*=1.-0.35*smoothstep(0.62,0.8,vnoise2(p.xz*0.9))*vnoise2(p.xz*6.);
  vec3 rock=vec3(0.105,0.085,0.072)*(0.55+0.9*vnoise2(vec2(p.y*2.2,p.x*0.3+p.z*0.2)))*(0.7+0.6*fb(p.xz*1.3));
  vec3 alb=mix(sand,rock,rk);
  float grass=smoothstep(2.6,4.2,p.y)*smoothstep(0.82,0.94,n.y)*smoothstep(22.,30.,x);
  alb=mix(alb,vec3(0.060,0.095,0.028)*(0.5+fb(p.xz*2.)),grass);
  alb=mix(alb,vec3(0.035,0.050,0.020),rk*smoothstep(wetline+0.35,wetline,p.y)*smoothstep(0.4,0.7,vnoise2(p.xz*2.7)));
  float wet=smoothstep(wetline+0.08,wetline-0.12,p.y+0.10*(vnoise2(p.xz*0.8)-0.5));
  alb*=1.-0.48*wet;
  float ndl=max(dot(n,sun),0.), sh=shadow(p+n*0.05);
  vec3 col=alb*(vec3(1.75,1.12,0.62)*ndl*sh*1.55+vec3(0.20,0.29,0.48)*(0.45+0.55*n.y)*0.75);
  vec3 r=reflect(normalize(p-cam_pos),n);
  col+=skyCol(vec3(r.x,abs(r.y),r.z))*wet*0.11*(1.-rk*0.6);
  return col;
}
float march(vec3 ro, vec3 rd){
  float t=1., pt=1.;
  if(rd.y<0. && ro.y>24.) t=pt=(24.-ro.y)/rd.y;
  for(int i=0;i<220;i++){
    vec3 p=ro+rd*t; float h=p.y-land(p.xz);
    if(h<0.){ for(int k=0;k<7;k++){ float m=0.5*(pt+t); vec3 q=ro+rd*m; if(q.y<land(q.xz)) t=m; else pt=m; } return t; }
    pt=t; t+=max(h*0.38, 0.03+t*0.003);
    if(t>600.) break;
  }
  return -1.;
}
float waves(vec2 p){
  float x=p.x-coastX(p.y);
  float swell=sin(-x*0.55+time*1.7+2.*vnoise2(p*0.06))*0.10*smoothstep(2.,-14.,x);
  return swell+(vnoise2(p*0.45+vec2(time*0.7,time*0.3))-0.5)*0.16+(vnoise2(p*1.3-vec2(time*0.9,-time*0.5))-0.5)*0.07;
}
void main(){
  vec3 rd=camRay(uv);
  float tl=march(cam_pos,rd);
  float tw=rd.y<-0.001 ? (level-cam_pos.y)/rd.y : -1.;
  vec3 col; float th=0.; vec3 hp=vec3(0.);
  if(tw>0. && (tl<0.||tw<tl)){
    vec3 p=cam_pos+rd*tw; th=tw; hp=p;
    float depth=level-land(p.xz)+waves(p.xz)*0.5;
    float e=0.05+tw*0.001; float w0=waves(p.xz);
    vec3 n=normalize(vec3(w0-waves(p.xz+vec2(e,0)), e, w0-waves(p.xz+vec2(0,e))));
    n=normalize(mix(n,vec3(0,1,0),smoothstep(60.,320.,tw)));
    vec3 r=reflect(rd,n); r.y=abs(r.y);
    float fres=0.03+0.97*pow(1.-max(dot(n,-rd),0.),5.);
    vec3 floorCol=tl>0.? shadeLand(cam_pos+rd*tl,tl) : vec3(0.02,0.06,0.07);
    vec3 absorb=exp(-max(depth,0.)*vec3(1.5,0.55,0.42));
    vec3 deep=vec3(0.006,0.045,0.066);
    vec3 body=floorCol*absorb + deep*(1.-absorb);
    col=mix(body,skyCol(r),fres);
    col+=vec3(2.6,1.7,0.9)*pow(max(dot(r,sun),0.),260.)*1.4;
    /* surf: foam at the waterline and lines of broken waves running in */
    float x=p.x-coastX(p.z);
    float lace=smoothstep(0.40,0.72,0.6*vnoise2(p.xz*2.4+time*0.5)+0.4*vnoise2(p.xz*7.-time*0.7));
    float edge=smoothstep(0.42,0.0,depth);
    float band=fract(depth*1.15+time*0.23+0.6*vnoise2(p.xz*0.12));
    float run=smoothstep(0.72,0.95,band)*smoothstep(1.9,0.35,depth);
    float foam=clamp(edge*(0.55+lace)+run*lace*1.3,0.,1.);
    col=mix(col,vec3(0.88,0.74,0.62)*(0.6+0.4*lace),foam);
  } else if(tl>0.){
    hp=cam_pos+rd*tl; th=tl;
    col=shadeLand(hp,tl);
  } else col=skyCol(rd);
  if(th>0.){
    /* where the water reached with the Moon: dashed contour lines on the ground */
    float h=land(hp.xz);
    float dash=step(0.45,fract(hp.z*0.55));
    float wdt=0.012+th*0.00045;
    float line=max(smoothstep(wdt,wdt*0.3,abs(h-oldHi)), smoothstep(wdt,wdt*0.3,abs(h-oldLo)));
    float nearShore=smoothstep(30.,18.,hp.x-coastX(hp.z))*smoothstep(0.3,0.0,rocks(hp.xz));
    col=mix(col,vec3(1.25,1.22,1.10),line*dash*nearShore*0.8*smoothstep(0.6,2.0,time));
    col=mix(col,skyCol(normalize(vec3(rd.x,0.03,rd.z)))*0.62,1.-exp(-th*0.0022));
  }
  o=vec4(col*0.92,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)

    def render(self, t, p, dur):
        r = self.r
        v = track(p["cam"], t)
        period = p.get("period", 5.2)
        ph = 2 * np.pi * t / period
        level = NEW * np.sin(ph)
        wetline = max(NEW * np.sin(ph - x) for x in np.linspace(0.0, 1.2, 12)) + 0.06      # sand dries slowly
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        put(self.prog, **camera(v[:3], v[3:], p.get("fov", 50)), time=t, level=float(level), wetline=float(wetline),
            oldHi=OLD, oldLo=-OLD, sun=direction(-38, 17))
        r.fullscreen(self.prog)
        return 0.0
