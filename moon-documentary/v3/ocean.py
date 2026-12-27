"""Night ocean under the Moon, fully 3D: ray-marched swell, lit volumetric clouds, sea rocks, surf.

render(t, p) parameters:
  gone_at  second at which the Moon vanishes (None = it stays)
"""
import numpy as np
import moderngl
from core import ROOT, FULLSCREEN_VS, Track, ease
from glsl import COMMON
import moonmap

PANO = (3072, 640)

# moon-lit scatter (R), sky-lit ambient (G), transmittance (A) of the cloud layer
CLOUD_FS = """
#version 410
in vec2 uv; out vec4 o; uniform float time; uniform vec3 moon;
""" + COMMON + """
float density(vec3 p){
  float h=(p.y-1.0)/0.55;
  if(h<0.||h>1.) return 0.;
  vec3 q=p*vec3(0.85,2.6,0.85)+vec3(time*0.035,0.,time*0.012);
  float cover=smoothstep(0.34,0.72,fbm(vec3(p.x*0.23+time*0.008,0.,p.z*0.23)));
  float d=fbm(q+1.3*vec3(noise(q*1.7),noise(q*1.7+4.),noise(q*1.7+9.)));
  d+=0.16*(noise(q*9.)-0.5);
  return clamp((d-0.66+0.30*cover-0.14*abs(h-0.4))*5.0,0.,1.);
}
void main(){
  float az=(uv.x*2.-1.)*PI, el=uv.y*uv.y*PI*0.5;
  vec3 rd=vec3(sin(az)*cos(el), sin(el), cos(az)*cos(el));
  float y=rd.y+0.045;
  float t0=1.0/y, t1=1.55/y, dt=(t1-t0)/34.;
  float T=1., lit=0., amb=0.;
  float phase=0.22+1.5*pow(max(dot(rd,moon),0.),8.)+3.0*pow(max(dot(rd,moon),0.),90.);
  float j=hash(vec3(uv*997.,1.));
  for(int i=0;i<34;i++){
    vec3 p=rd*(t0+dt*(float(i)+j));
    float d=density(p);
    if(d>0.001){
      float sh=0.;
      for(int k=1;k<=4;k++) sh+=density(p+moon*0.055*float(k));
      float a=1.-exp(-d*dt*9.);
      lit+=T*a*exp(-sh*0.95)*phase;
      amb+=T*a*(0.35+0.65*(p.y-1.0)/0.55);
      T*=1.-a;
      if(T<0.02) break;
    }
  }
  float far=smoothstep(0.0,0.16,rd.y);          // clouds dissolve into the horizon haze
  o=vec4(lit*far, amb*far, 0., mix(1.,T,far));
}
"""

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D sky0, sky1, moonMap;
uniform float mixk, time, tanf, aspect, moonI, adapt, moonR, storm, bolt;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, moon;
""" + COMMON + """
const vec3 MOONLIGHT=vec3(1.0,0.66,0.33);

/* ---------- sky ---------- */
vec4 cloudAt(vec3 d){
  vec2 q=vec2(atan(d.x,d.z)/(2.*PI)+0.5, sqrt(clamp(asin(clamp(d.y,0.,1.))/(PI*0.5),0.,1.)));
  return mix(textureLod(sky0,q,0.),textureLod(sky1,q,0.),mixk);
}
vec3 skyBase(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.010,0.020,0.046),vec3(0.0015,0.0035,0.014),smoothstep(0.0,0.45,h));
  float m=max(dot(d,moon),0.);
  c+=MOONLIGHT*moonI*(pow(m,14.)*0.085+pow(m,180.)*0.30+exp(-h*16.)*pow(m,5.)*0.16);
  c+=vec3(0.010,0.016,0.030)*moonI*exp(-h*7.);
  return c;
}
vec3 sky(vec3 d, float detail){
  vec4 cl=cloudAt(d);
  vec3 c=skyBase(d);
  c+=(milkyway(d,normalize(vec3(0.80,-0.56,-0.12)))*(0.12+adapt*1.5) + stars(d,time,(0.22+adapt*0.9)*detail))*smoothstep(0.0,0.10,d.y);
  float m=dot(d,moon);
  if(moonI>0.001 && detail>0.5){
    float r=acos(clamp(m,-1.,1.))/moonR;
    if(r<1.0){
      vec3 rx=normalize(cross(vec3(0,1,0),moon)), ry=cross(moon,rx);
      vec2 q=vec2(dot(d,rx),dot(d,ry))/sin(moonR);
      float z=sqrt(max(1.-dot(q,q),0.));
      vec3 n=vec3(q.x,q.y,z);
      vec3 surf=moonShade(moonMap,n,normalize(vec3(-0.22,0.16,0.96)),0.02)*vec3(1.0,0.79,0.50)*1.55;
      c=mix(c,surf*moonI+c*(1.-moonI),smoothstep(1.0,0.975,r));
    }
  }
  vec3 cloud=MOONLIGHT*cl.r*0.36*moonI + mix(vec3(0.0022,0.0042,0.010),vec3(0.0095,0.015,0.032),moonI)*cl.g;
  /* storm: a heavy overcast lit from a pale break on the horizon and by lightning */
  float deck=fbm(vec3(d.x*3.5+time*0.09, d.y*11., d.z*3.5));
  vec3 grey=mix(vec3(0.004,0.008,0.016),vec3(0.055,0.078,0.11),smoothstep(0.35,0.75,deck))
            + vec3(0.10,0.14,0.18)*exp(-max(d.y,0.)*13.)*(0.5+deck)
            + vec3(0.55,0.62,0.85)*bolt*smoothstep(0.3,0.75,deck)*exp(-pow(d.x+0.25,2.)*5.);
  return mix(c*cl.a + cloud, grey*1.5, storm);
}

/* ---------- sea ---------- */
float wave(vec2 p, vec2 dir, float len, float speed){
  float x=dot(p,dir)*6.2831853/len - time*speed;
  return pow(0.5+0.5*sin(x),2.2)-0.35;                 // sharp crests, wide troughs
}
float sea(vec2 p, int oct){
  vec2 w=vec2(vnoise2(p*0.055+time*0.03), vnoise2(p*0.055+19.-time*0.024))-0.5;
  p+=w*7.;
  float h=0.62*wave(p,normalize(vec2(0.18,-1.0)),19.,1.75)+0.30*wave(p,normalize(vec2(-0.55,-0.83)),11.,2.3)
         +0.15*wave(p,normalize(vec2(0.71,-0.70)),6.3,3.0);
  float a=0.17, f=0.42; mat2 M=mat2(1.6,1.2,-1.2,1.6); vec2 q=p;
  for(int i=0;i<8;i++){
    if(i>=oct) break;
    float n=vnoise2(q*f+vec2(time*(0.55+0.11*float(i)), -time*(0.8+0.07*float(i))));
    h+=a*(1.-abs(2.*n-1.))-a*0.5;
    q=M*q; a*=0.50; f*=1.04;
  }
  return h*0.86*(1.+1.5*storm);
}

/* ---------- rocks ---------- */
const vec4 ROCK[5]=vec4[5](vec4(-9.5,-0.6,17.,3.1), vec4(-13.5,0.0,24.,3.6), vec4(-6.4,-0.9,13.5,1.7),
                          vec4(17.,-0.8,36.,3.4), vec4(21.5,-0.3,45.,4.6));
float rockShape(vec3 p){
  float d=1e9;
  for(int i=0;i<5;i++){
    vec3 q=p-ROCK[i].xyz; float R=ROCK[i].w;
    float b=length(q)-R*1.45;
    if(b>0.8){ d=min(d,b); continue; }
    float e=length(q*vec3(1.0,1.22,1.08))-R;
    e+=(noise(q*0.85+float(i)*5.)-0.5)*1.1-abs(noise(q*1.5+2.)-0.5)*1.3+0.3-abs(noise(q*2.6)-0.5)*0.75+0.19-abs(noise(q*vec3(2.,7.,2.)+4.)-0.5)*0.30+0.07+(noise(q*9.)-0.5)*0.16;
    d=min(d,e*0.62);
  }
  return d;
}
float surf(vec2 p){                                       // foam collecting around the rocks
  float f=0.;
  for(int i=0;i<5;i++){
    float d=length(p-ROCK[i].xz)-ROCK[i].w*0.86;
    float pulse=0.5+0.5*sin(time*1.7-d*1.9+float(i)*2.);
    f=max(f, smoothstep(2.6,0.1,d)*(0.45+0.75*pulse*pulse));
  }
  return f;
}

void main(){
  vec2 s=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+s.x*cam_r+s.y*cam_u);
  float tSea=1e9, tRock=1e9;
  if(rd.y<0.02+0.12*storm){
    float t=rd.y<-0.001 ? max((1.0+1.6*storm-cam_pos.y)/rd.y,0.2) : 0.2;
    float prevT=t, prevH=1.;
    for(int i=0;i<150;i++){
      vec3 p=cam_pos+rd*t; float h=p.y-sea(p.xz,4);
      if(h<0.){ for(int k=0;k<7;k++){ float m=0.5*(prevT+t); vec3 pm=cam_pos+rd*m;
                  if(pm.y-sea(pm.xz,5)<0.) t=m; else prevT=m; }
                tSea=t; break; }
      prevT=t; t+=max(h*0.55,0.015*t*0.35+0.02);
      if(t>900.||(rd.y>0.&&p.y>1.2+2.*storm)) break;
    }
    if(tSea>1e8 && rd.y<-0.0005) tSea=-cam_pos.y/rd.y;
  }
  /* rocks */
  { float t=4.;
    for(int i=0;i<90;i++){
      vec3 p=cam_pos+rd*t; float d=rockShape(p);
      if(d<0.0015*t){ tRock=t; break; }
      t+=d; if(t>min(tSea,75.)) break;
    } }

  vec3 col;
  vec3 horizonCol=skyBase(normalize(vec3(rd.x,0.012,rd.z)))*0.9;
  if(tRock<tSea){
    vec3 p=cam_pos+rd*tRock; vec2 e=vec2(0.03,0);
    vec3 n=normalize(vec3(rockShape(p+e.xyy)-rockShape(p-e.xyy), rockShape(p+e.yxy)-rockShape(p-e.yxy),
                          rockShape(p+e.yyx)-rockShape(p-e.yyx)));
    n=normalize(n+0.35*(vec3(noise(p*9.),noise(p*9.+4.),noise(p*9.+8.))-0.5));
    float wet=smoothstep(1.5,0.15,p.y);
    vec3 alb=vec3(0.030,0.026,0.024)*(0.6+0.8*fbm(p*1.7));
    alb*=1.-0.55*wet;
    float ndl=max(dot(n,moon),0.);
    vec3 h=normalize(moon-rd);
    col=alb*(MOONLIGHT*ndl*1.6*moonI + mix(vec3(0.05,0.08,0.16),vec3(0.14,0.21,0.40),moonI)*(0.4+0.6*n.y));
    col+=MOONLIGHT*moonI*pow(max(dot(n,h),0.),mix(12.,90.,wet))*wet*0.9*step(0.,dot(n,moon));
    col+=alb*vec3(0.75,0.95,1.3)*storm*(0.5+0.5*n.y)*(1.+5.*bolt);
    float fres=pow(1.-max(dot(n,-rd),0.),4.);
    col+=MOONLIGHT*moonI*fres*0.22*smoothstep(-0.1,0.4,dot(n,moon));
    float fl=smoothstep(0.40,0.0,p.y-sea(p.xz,4))*smoothstep(0.38,0.75,0.55*noise(p*5.+time)+0.45*noise(p*14.-time*2.));
    col=mix(col,(MOONLIGHT*0.16*moonI+vec3(0.012,0.017,0.030)),fl*0.8);
    col=mix(col,horizonCol,1.-exp(-tRock*0.004));
  } else if(tSea<1e8){
    vec3 p=cam_pos+rd*tSea;
    float e=max(0.012,tSea*0.0016);
    int oct=int(clamp(9.-log2(1.+tSea*0.12),3.,8.));
    float h0=sea(p.xz,oct);
    vec3 n=normalize(vec3(h0-sea(p.xz+vec2(e,0),oct), e, h0-sea(p.xz+vec2(0,e),oct)));
    n=normalize(mix(n,vec3(0,1,0),smoothstep(60.,700.,tSea)*0.75));
    vec3 r=reflect(rd,n); r.y=abs(r.y);
    float fres=0.02+0.98*pow(1.-max(dot(n,-rd),0.),5.);
    vec3 body=mix(vec3(0.0010,0.0050,0.0095),vec3(0.004,0.016,0.020),smoothstep(-0.2,0.7,h0))*(0.45+0.55*moonI);
    body+=vec3(0.020,0.055,0.050)*MOONLIGHT*moonI*pow(max(dot(rd,moon),0.),3.)*smoothstep(0.05,0.75,h0);
    col=mix(body, sky(r,0.), fres);
    if(storm>0.001){     /* overcast light: slopes facing the pale horizon catch it, crests glow grey-green */
      float face=clamp(0.5-n.z*2.2,0.,1.);
      col+=storm*(1.+3.*bolt)*(vec3(0.030,0.048,0.068)*face*face + vec3(0.012,0.045,0.042)*smoothstep(0.2,1.6,h0));
    }
    /* glitter path: GGX reflection of the Moon, rougher with distance */
    float rough=mix(0.085,0.26,smoothstep(8.,350.,tSea));
    vec3 hv=normalize(moon-rd); float nh=max(dot(n,hv),0.), a2=rough*rough;
    float D=a2/(PI*pow(nh*nh*(a2-1.)+1.,2.));
    col+=MOONLIGHT*moonI*D*(0.02+0.98*pow(1.-max(dot(hv,-rd),0.),5.))*max(dot(n,moon),0.)*0.36/max(dot(n,-rd),0.14);
    /* foam: breaking crests and surf on the rocks */
    float tex=smoothstep(0.42,0.78,0.55*vnoise2(p.xz*3.1+time*0.6)+0.45*vnoise2(p.xz*8.7-time*0.9));
    float crest=smoothstep(0.55-0.15*storm,0.95+0.55*storm,h0+0.18*(vnoise2(p.xz*0.7-time*0.4)-0.5));
    tex*=mix(1., smoothstep(0.30,0.70,0.5*vnoise2(p.xz*19.+time*2.)+0.5*vnoise2(p.xz*41.-time*3.))*1.4, storm);
    float foam=clamp(crest*0.8+surf(p.xz),0.,1.)*tex*exp(-tSea*0.006);
    vec3 foamCol=MOONLIGHT*(0.10+0.20*max(dot(n,moon),0.))*moonI+vec3(0.013,0.020,0.036)+vec3(0.30,0.37,0.45)*storm+vec3(0.3)*bolt;
    col=mix(col,foamCol,foam);
    col=mix(col,mix(horizonCol,vec3(0.085,0.115,0.155),storm),1.-exp(-pow(tSea*mix(0.0022,0.0075,storm),1.4)));
  } else {
    col=sky(rd,1.);
  }
  /* eye adaptation: after moonlight is gone the starlit sea is read slightly brighter */
  col*=1.+adapt*1.7*(1.-moonI);
  /* wind-driven rain */
  if(storm>0.001){
    for(int i=0;i<3;i++){
      float k=float(i);
      vec2 q=vec2((uv.x*aspect+uv.y*0.22)*(90.+k*55.), uv.y*(5.+k*3.)+time*(9.+k*2.));
      vec2 c=floor(q); float h=hash(vec3(c,k));
      if(h>0.80) col+=vec3(0.10,0.13,0.17)*(1.+4.*bolt)*storm*smoothstep(0.5,0.,abs(fract(q.x)-0.5)*2.2)*sin(PI*fract(q.y))*(h-0.80)*1.6;
    }
  }
  o=vec4(col,1.);
}
"""


class Scene:
    moon_dir = None

    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        self.cloud = r.program(FULLSCREEN_VS, CLOUD_FS)
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.pano = []
        for _ in range(2):
            t = ctx.texture(PANO, 4, dtype="f2")
            t.repeat_y = False
            self.pano.append([None, t, ctx.framebuffer([t])])
        self.moonmap = moonmap.texture(r.ctx)
        az, el = np.radians(4.0), np.radians(9.0)
        self.moon = (float(np.sin(az) * np.cos(el)), float(np.sin(el)), float(np.cos(az) * np.cos(el)))

    def clouds(self, k, step):
        """Cloud panoramas are computed every `step` seconds and cross-faded."""
        for slot, key in zip(self.pano, (k, k + 1)):
            if slot[0] != key:
                other = next((s for s in self.pano if s[0] == key), None)
                if other is not None and other is not slot:
                    slot[0], other[0] = other[0], slot[0]
                    slot[1], other[1] = other[1], slot[1]
                    slot[2], other[2] = other[2], slot[2]
                    continue
                slot[2].use()
                self.cloud["time"].value = key * step
                self.cloud["moon"].value = self.moon
                self.r.fullscreen(self.cloud)
                slot[0] = key

    def render(self, t, p, dur):
        r, ctx = self.r, self.r.ctx
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        step = 1.5
        k = int(t // step)
        self.clouds(k, step)
        u = t / dur
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65          # gentle start and stop
        eye = np.array(p.get("eye0", (0.0, 2.4, 0.0))) * (1 - e) + np.array(p.get("eye1", (0.9, 3.1, 7.0))) * e
        look = np.array(p.get("look0", (0.2, 3.5, 40.0))) * (1 - e) + np.array(p.get("look1", (0.8, 4.3, 47.0))) * e
        f = look - eye
        f /= np.linalg.norm(f)
        rt = np.cross([0, 1, 0], f)
        rt /= np.linalg.norm(rt)
        up = np.cross(f, rt)
        gone = p.get("gone_at")
        moonI = 1.0 if gone is None else 1.0 - ease(t, gone, gone + 0.12)
        storm = float(p.get("storm", 0.0))
        bolt = 0.0
        if storm:
            moonI = 0.0
            for at in p.get("bolts", ()):
                x = t - at
                if 0.0 <= x < 0.7:
                    bolt = max(bolt, float(np.exp(-x * 7.0) + 0.7 * np.exp(-((x - 0.22) / 0.05) ** 2)))
        adapt = float(p.get("adapt", 0.0)) if gone is None else ease(t, gone + 0.15, gone + 2.4)
        r.scene_fbo.use()
        self.pano[0][1].use(0)
        self.pano[1][1].use(1)
        self.moonmap.use(2)
        vals = dict(storm=storm, bolt=bolt, sky0=0, sky1=1, moonMap=2, mixk=t / step - k, time=t, tanf=float(np.tan(np.radians(42) / 2)),
                    aspect=r.w / r.h, moonI=moonI, adapt=adapt, moonR=float(np.radians(3.4)), cam_pos=tuple(eye),
                    cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f), moon=self.moon)
        for key, v in vals.items():
            if key in self.prog:
                self.prog[key].value = v
        r.fullscreen(self.prog)
        return 0.0
