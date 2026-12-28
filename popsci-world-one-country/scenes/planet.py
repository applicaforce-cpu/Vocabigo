"""Scene: Earth under real sunlight, and without it.

Real NASA surface, city-light and cloud layers with a ray-marched Rayleigh + Mie atmosphere.
cam rows: [u, lat, lon, altitude, aim-up, roll] (altitude in Earth radii)
sun: [lat, lon] of the point where the Sun is overhead; drift = degrees the Sun moves during the shot
off_at / on_at: seconds [t0, t0+2.32]. The dimming follows the real geometry: light from the Sun's edge
arrives 2.3 s after light from its centre, so daylight falls as (1 - x)^2.
"""
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease
from engine.stage import keys
from scenes.earth import xyz

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D night, marble, water, cloudmap;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, sun;
uniform float tanf, aspect, time, light, lamps, expo, starry, spot, sunsize, thermal, cool; uniform vec4 sat; uniform vec3 satrot; uniform float beacon;
""" + NOISE_GLSL + """
const float PI=3.14159265;
const float H=0.0026, HM=0.0011, TOP=1.024;
const vec3 BR=vec3(0.18,0.43,1.06)*34.; const float BM=7.;
float lod_base;
vec4 tex(sampler2D s, vec2 t){ return textureLod(s,t,max(0.,lod_base+log2(float(textureSize(s,0).x)))); }
vec2 ll(vec3 n){ return vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI); }
float cloud(vec3 n, float detail){
  float a=time*0.0016; n.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*n.xz;
  vec3 w=vec3(fbm(n*38.),fbm(n*38.+7.),fbm(n*38.+13.))-0.47;
  float c=tex(cloudmap,ll(normalize(n+w*0.010))).r;
  float f=fbm(n*130.+w*3.)-0.47;
  c=c*(1.+f*1.1*detail)+f*0.20*detail*smoothstep(0.10,0.35,c);
  float lat=abs(n.y); float pole=smoothstep(0.80,0.88,lat);
  c=mix(c,0.62*smoothstep(0.30,0.75,fbm(n*9.+fbm(n*22.)*1.5)),pole);
  return smoothstep(0.24,0.80,c);
}
float chap(float X, float mu){
  float c=sqrt(X*PI*0.5);
  if(mu>=0.) return c/((c-1.)*mu+1.);
  float x0=sqrt(max(1.-mu*mu,0.))*X, c0=sqrt(x0*PI*0.5);
  return 2.*c0*exp(clamp(X-x0,-50.,50.))-c/((c-1.)*(-mu)+1.);
}
vec3 trans(vec3 p){                                 // sunlight left after crossing the air to p
  float r=length(p), mu=dot(p/r,sun);
  float a=exp(-(r-1.)/H)*H*chap(r/H,mu), b=exp(-(r-1.)/HM)*HM*chap(r/HM,mu);
  return exp(-min(BR*a+BM*1.1*b,vec3(60.)));
}
vec3 stars(vec3 d){
  vec3 col=vec3(0.);
  for(int i=0;i<3;i++){ float s=150.+float(i)*140.; vec3 p=d*s, c=floor(p); float h=hash(c+float(i)*7.);
    if(h>0.982){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5; float r=length(fract(p)-0.5-j*0.5);
      col+=mix(vec3(1.0,0.86,0.70),vec3(0.74,0.85,1.0),hash(c+4.))*smoothstep(0.20,0.0,r)*(h-0.982)*75./(1.+float(i)); } }
  float band=exp(-pow(dot(d,normalize(vec3(0.35,0.80,-0.48)))*3.2,2.));
  float dust=fbm(d*7.+2.);
  col+=vec3(0.050,0.046,0.060)*band*smoothstep(0.30,0.75,fbm(d*4.))*(0.4+dust);
  return col;
}
vec2 shell(vec3 ro, vec3 rd, float R){ float b=dot(ro,rd), c=dot(ro,ro)-R*R, d=b*b-c; if(d<0.) return vec2(1e9,-1e9); d=sqrt(d); return vec2(-b-d,-b+d); }
// a generic satellite: foil body, two solar wings, a dish
float box(vec3 p, vec3 b){ vec3 q=abs(p)-b; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.); }
vec2 satmap(vec3 p){
  vec2 d=vec2(box(p,vec3(0.34,0.46,0.34))-0.02,1.);
  vec3 w=p; w.x=abs(w.x); w.yz=mat2(0.90,-0.43,0.43,0.90)*w.yz;
  float k=box(w-vec3(1.62,0.,0.),vec3(0.96,0.40,0.012)); float gap=abs(mod(w.x-0.66,0.64)-0.0); k=max(k,0.012-min(gap,0.64-gap)); if(k<d.x) d=vec2(k,2.);
  k=max(length(w.yz)-0.030,w.x-0.72); if(k<d.x) d=vec2(k,3.);
  vec3 q=p-vec3(0.,-0.78,0.12); float sh=abs(length(q+vec3(0.,0.42,0.))-0.52)-0.010; sh=max(sh,-(q.y-(-0.02))); if(sh<d.x) d=vec2(sh,4.);
  k=max(length(p.xz-vec2(0.16,0.10))-0.014,abs(p.y-0.72)-0.30); if(k<d.x) d=vec2(k,3.);
  k=length(p-vec3(0.16,1.04,0.10))-0.034; if(k<d.x) d=vec2(k,5.);
  return d; }
mat3 rotm(vec3 a){ vec3 c=cos(a), q=sin(a); return mat3(c.y,0.,-q.y,0.,1.,0.,q.y,0.,c.y)*mat3(1.,0.,0.,0.,c.x,q.x,0.,-q.x,c.x)*mat3(c.z,q.z,0.,-q.z,c.z,0.,0.,0.,1.); }
vec3 heatmap(float x){ x=clamp(x,0.,1.);
  vec3 c=mix(vec3(0.010,0.018,0.09),vec3(0.05,0.10,0.42),smoothstep(0.,0.25,x)); c=mix(c,vec3(0.10,0.42,0.62),smoothstep(0.22,0.45,x));
  c=mix(c,vec3(0.80,0.52,0.14),smoothstep(0.45,0.68,x)); c=mix(c,vec3(0.95,0.30,0.05),smoothstep(0.66,0.88,x)); return mix(c,vec3(1.0,0.40,0.05),smoothstep(0.88,1.05,x)); }
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u), ro=cam_pos;
  vec2 g=shell(ro,rd,1.0), a=shell(ro,rd,TOP);
  bool hit=g.x<1e8 && g.x>0.;
  float mus=dot(rd,sun);
  vec3 col;
  float L=light*6.2;
  if(hit){
    vec3 n=normalize(ro+rd*g.x); vec2 st=ll(n);
    lod_base=log2(2.*tanf/1080.*g.x/max(dot(n,-rd),0.22)/(2.*PI));
    vec3 nt=tex(night,st).rgb, dm=tex(marble,st).rgb; float w=tex(water,st).r;
    float sd=dot(n,sun);
    float near=smoothstep(0.7,0.08,g.x);
    vec3 alb=pow(dm,vec3(1.75)); alb=mix(alb,alb*vec3(0.75,0.72,0.72)+vec3(0.,0.002,0.006),w);
    alb*=1.+near*0.7*(fbm(n*420.)-0.47)*(1.-w);
    vec3 T=trans(n*1.0004);
    float amb=smoothstep(-0.14,0.30,sd);
    float cs=cloud(normalize(n+(sun-n*sd)*0.0035),0.6);
    vec3 day=alb*(T*max(sd,0.)*(1.-0.72*cs)+vec3(0.10,0.17,0.30)*amb*0.55)*L*0.30;
    vec3 h=normalize(sun-rd); float rough=mix(90.,260.,noise(n*60.));
    float spec=pow(max(dot(n,h),0.),rough)*(0.25+0.75*pow(1.-max(dot(n,-rd),0.),4.));
    day+=T*w*spec*L*0.55*(1.-cs)*smoothstep(0.,0.1,sd);
    // lamps: real city lights; on the day side they come on region by region once it is dark
    float lum=max(nt.r-nt.b*0.55-0.045,0.);
    float dayside=smoothstep(-0.10,0.05,sd);
    float wake=mix(1.,smoothstep(0.,0.22,lamps*1.22-hash(floor(n*42.))*0.75-0.25*noise(n*9.)),dayside);
    vec3 lights=vec3(1.0,0.56,0.22)*pow(lum,1.25)*4.6*wake;
    float grain=smoothstep(0.60,0.90,noise(n*1500.))*(0.4+1.6*noise(n*330.));
    lights+=vec3(1.0,0.60,0.26)*grain*smoothstep(0.02,0.25,lum)*near*1.2*wake;
    lights*=mix(1.,0.42,near)*(1.-0.93*smoothstep(0.0,0.16,(sd+0.05)*light));
    vec3 starlit=(alb*vec3(0.55,0.75,1.25)*0.17+vec3(0.0026,0.0056,0.0140))*(1.-0.35*w);
    vec3 cn=normalize(ro+rd*shell(ro,rd,1.0016).x); float cl=cloud(cn,1.);
    vec3 cT=trans(cn*1.0030); float csd=dot(cn,sun);
    float relief=1.+1.5*(cloud(normalize(cn-(sun-cn*csd)*0.0030),1.)-cl)*-1.;
    vec3 cc=(cT*max(csd+0.03,0.)*clamp(relief,0.45,1.35)*0.78+vec3(0.12,0.17,0.26)*amb*0.45)*L*0.30;
    cc+=vec3(0.036,0.052,0.088)+lights*0.12;
    float seen=mix(1.,1.-cl*0.72,1.);
    if(thermal>0.){ float la=abs(n.y); float te=0.97-0.80*pow(la,2.0)+0.10*(fbm(n*5.)-0.47)-0.25*(1.-w)*smoothstep(0.55,0.9,la);
      te+=(1.-w)*(0.10*smoothstep(0.6,0.1,la)+0.12*(dm.r-0.3)); te-=cool*mix(0.34+0.20*(fbm(n*11.)-0.4),0.015,w)*(1.-0.5*cl);
      vec3 hc=heatmap(te)*(0.62+0.38*max(dot(n,-rd),0.))*(0.75+0.7*dm.g*(1.-w)); hc=mix(hc,hc*0.6+vec3(0.03,0.04,0.06),cl*0.35);
      day=mix(day,hc*0.60,thermal); starlit*=1.-thermal; cc*=1.-0.92*thermal; lights*=1.-0.9*thermal; cl*=1.-0.75*thermal; }
    col=day*(1.-cl*0.96)+(starlit+lights)*seen*step(0.,1.)+cc*cl*0.96;
  } else {
    col=stars(rd)*starry;
    // the Sun itself: a disc with the dark spot opening from its centre
    float ang=acos(clamp(mus,-1.,1.))/sunsize;
    if(sunsize>0.){
      float disc=smoothstep(1.05,0.95,ang)*(spot>0.?smoothstep(spot-0.05,spot+0.02,ang):1.);
      float on=light>0.0005?1.:0.;
      col+=vec3(1.0,0.90,0.74)*disc*40.*on*(spot>=1.?0.:1.);
      col+=vec3(1.0,0.72,0.42)*light*(exp(-ang*0.55)*2.6+exp(-ang*0.10)*0.30+pow(max(mus,0.),60.)*0.10);
    }
  }
  // atmosphere
  float t0=max(a.x,0.), t1=hit?g.x:a.y;
  if(t1>t0){
    const int N=14; vec3 sr=vec3(0.), sm=vec3(0.); float od=0., om=0.; float ds=(t1-t0)/float(N);
    for(int i=0;i<N;i++){
      float f=(float(i)+0.5)/float(N); vec3 q=ro+rd*(t0+(t1-t0)*f); float hq=max(length(q)-1.,0.);
      float dr=exp(-hq/H)*ds, dmm=exp(-hq/HM)*ds; od+=dr*0.5; om+=dmm*0.5;
      vec3 T=trans(q)*exp(-min(BR*od+BM*1.1*om,vec3(60.))); sr+=T*dr; sm+=T*dmm; od+=dr*0.5; om+=dmm*0.5; }
    float pr=0.0597*(1.+mus*mus), gg=0.76, pm=0.1194*((1.-gg*gg)*(1.+mus*mus))/((2.+gg*gg)*pow(max(1.+gg*gg-2.*gg*mus,1e-3),1.5));
    vec3 ext=exp(-min(BR*od+BM*1.1*om,vec3(60.)));
    float lim=hit?1.:smoothstep(0.,1.,1.);
    col=col*mix(vec3(1.),ext,0.92)+(sr*BR*pr+sm*BM*pm)*L;
    // faint airglow line so the dark limb stays readable
    float hh=length(ro-rd*dot(ro,rd))-1.; if(!hit && dot(ro,rd)<0.) col+=vec3(0.010,0.030,0.022)*exp(-pow((hh-0.0125)*260.,2.))*starry+vec3(0.008,0.018,0.042)*exp(-max(hh,0.)*190.)*starry;
  }
  if(sat.w>0.){ mat3 M=rotm(satrot); vec3 rc=normalize(vec3(p.x,p.y,1.)); vec3 r2=rc*M, o2=-vec3(sat.xyz)*M/sat.w; vec3 ls=vec3(dot(sun,cam_r),dot(sun,cam_u),dot(sun,cam_f))*M;
    float bb=dot(o2,r2), td=-bb-3.2, hd=1e9; float m=0.; if(dot(o2,o2)-bb*bb<10.){ td=max(td,0.); for(int i=0;i<90;i++){ vec2 d=satmap(o2+r2*td); if(d.x<0.0012*max(td,1.)*0.4){ hd=td; m=d.y; break; } td+=d.x*0.85; if(td>-bb+3.4) break; } }
    if(hd<1e8){ vec3 q=o2+r2*hd; vec2 e=vec2(0.003,0.); vec3 nn=normalize(vec3(satmap(q+e.xyy).x-satmap(q-e.xyy).x,satmap(q+e.yxy).x-satmap(q-e.yxy).x,satmap(q+e.yyx).x-satmap(q-e.yyx).x));
      vec3 al=vec3(0.30); float gl=30., sp=0.35; if(m==1.){ al=vec3(0.62,0.40,0.14); nn=normalize(nn+0.35*(vec3(noise(q*17.),noise(q*17.+5.),noise(q*17.+9.))-0.5)); gl=40.; sp=1.6; }
      if(m==2.){ vec3 w=q; w.yz=mat2(0.90,-0.43,0.43,0.90)*w.yz; vec2 c=abs(fract(w.xy*vec2(12.5,12.5))-0.5); float l=smoothstep(0.44,0.48,max(c.x,c.y)); al=mix(vec3(0.012,0.022,0.085),vec3(0.24,0.25,0.28),l*0.7); gl=140.; sp=1.2; }
      if(m==4.) al=vec3(0.70);
      float sh=1.; float st=0.03; for(int i=0;i<24;i++){ float d=satmap(q+nn*0.01+ls*st).x; sh=min(sh,12.*d/st); st+=clamp(d,0.03,0.25); if(d<0.001||st>3.) break; } sh=clamp(sh,0.,1.);
      vec3 er=normalize(-cam_pos); vec3 el=vec3(dot(er,cam_r),dot(er,cam_u),dot(er,cam_f))*M; vec3 hv=normalize(ls-r2);
      vec3 s1=al*(max(dot(nn,ls),0.)*sh*vec3(1.,0.95,0.88)*light*2.2+max(dot(nn,el)*0.6+0.4,0.)*vec3(0.20,0.32,0.55)*(light*0.55+0.16)); s1+=pow(max(dot(nn,hv),0.),gl)*sh*sp*light*vec3(1.,0.92,0.8);
      s1+=al*vec3(0.05,0.08,0.16)*pow(1.-max(dot(nn,-r2),0.),2.); if(m==5.) s1=vec3(9.0,0.5,0.25)*beacon; col=s1; }
    vec3 bp=M*vec3(0.16,1.04,0.10)*sat.w+sat.xyz; vec2 bs=bp.xy/bp.z; col+=vec3(1.0,0.10,0.05)*beacon*exp(-length(p-bs)*60.)*0.8; }
  o=vec4(col*expo,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        e = ROOT / "assets/earth"
        self.tex = [r.image_texture(e / "hires" / "BlackMarble_2016_3km.jpg"), r.image_texture(e / "hires" / "day_16k.jpg"),
                    r.image_texture(e / "hires" / "water_16k.png"), r.image_texture(e / "clouds_nasa.jpg")]
        for t in self.tex:
            t.repeat_x = True

    def camera(self, u, p):
        """As in the earth scene, plus p["heading"]: compass direction the view tilts towards (degrees)."""
        table = np.array(p["cam"], float)
        table[:, 3] = np.log(table[:, 3])
        lat, lon, alt, tilt, roll = (float(x) for x in keys(table, u))
        n = xyz(lon, lat).astype(float)
        n /= np.linalg.norm(n)
        pos = n * (1 + np.exp(alt))
        east = np.cross([0, 1, 0], n); east /= np.linalg.norm(east)
        north = np.cross(n, east)
        h = np.radians(p.get("heading", 0.0))
        ahead = north * np.cos(h) + east * np.sin(h)
        f = ahead * tilt * 2.0 - pos; f /= np.linalg.norm(f)
        rt = np.cross(f, n if abs(tilt) > 0.3 else ahead); rt /= np.linalg.norm(rt)
        up = np.cross(rt, f)
        rt, up = rt * np.cos(roll) + up * np.sin(roll), up * np.cos(roll) - rt * np.sin(roll)
        return pos, rt, up, f, lon

    def render(self, t, p, dur):
        r = self.r
        u = t / dur
        pos, rt, up, f, _ = self.camera(u, p)
        lat, lon = p.get("sun", [15, 0])
        sun = xyz(lon - p.get("drift", 0.0) * (u - 0.5), lat)
        sun = sun / np.linalg.norm(sun)
        light, spot, dark = p.get("light", 1.0), 0.0, 0.0
        if "off_at" in p:
            a = p["off_at"]
            tau = min(max((t - a) / 2.32, 0.0), 1.0)
            light *= (1 - tau) ** 2
            spot = float(np.sqrt(1 - (1 - tau) ** 2)) * (1.1 if tau >= 1 else 1)
            dark = ease(t, a + 1.6, a + 4.5)
        elif "on_at" in p:
            a = p["on_at"]
            tau = min(max((t - a) / 2.32, 0.0), 1.0)
            light *= 1 - (1 - tau) ** 2
            spot = 0.0
            dark = 1 - ease(t, a + 0.4, a + 2.2)
        elif light < 0.01:
            dark = 1.0
        lamps = p.get("lamps", 0.0)
        if "lamps_at" in p:
            lamps = ease(t, *p["lamps_at"])
        # reversed growth for the return: the disc fills from the centre
        size = p.get("sunsize", 0.0)
        if "on_at" in p and size:
            size *= max(float(np.sqrt(1 - (1 - tau) ** 2)), 0.02)
        cool = p.get("cool", [0, 0])
        sat, srot, beacon = (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0), 0.0
        if "sat" in p:                                    # rows [u, x, y, z, size, pitch, yaw, roll] in camera space
            k = [float(x) for x in keys(p["sat"], u)]
            sat, srot = tuple(k[:4]), tuple(k[4:7])
            alive = t < p.get("silent_at", 1e9)
            beacon = float(alive) * max(0.0, np.cos(t * 2 * np.pi / 1.6)) ** 6
        put = dict(sat=sat, satrot=srot, beacon=beacon, thermal=float(p.get("thermal", 0.0)), cool=float(cool[0] + (cool[1] - cool[0]) * ease(t, 0, dur)),
                   cam_pos=tuple(pos), cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f), tanf=float(np.tan(np.radians(p.get("fov", 38)) / 2)),
                   aspect=r.w / r.h, sun=tuple(float(x) for x in sun), time=t + p.get("t0", 0.0), light=float(light), lamps=float(lamps),
                   expo=float(p.get("expo", 1.0) * (1 + 0.7 * dark)), starry=float(p.get("starry", 0.10) + 0.9 * dark), spot=spot,
                   sunsize=float(size), night=0, marble=1, water=2, cloudmap=3)
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        for i, tx in enumerate(self.tex):
            tx.use(i)
        for k, v in put.items():
            if k in self.prog:
                self.prog[k].value = v
        r.fullscreen(self.prog)
        return 0.0
