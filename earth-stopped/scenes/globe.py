"""Scene: the planet. One ray-traced Earth, driven entirely by keyframes from the film file.

params (every value is either a number or a list of [u, value] keys, u = 0..1 through the shot):
  lon, lat, dist    orbital camera (degrees, degrees, planet radii)
  fov, tx, ty       lens and screen-space framing offset (+tx pushes the planet right)
  roll              camera roll, degrees
  spin              rotation of the solid Earth, degrees (keys that flatten out = the planet stops)
  cloud             rotation of the atmosphere, degrees
  sun_lon, sun_lat  where the Sun is overhead (world frame)
  flood             0 today .. 1 non-rotating sea level (model in tools/ocean_model.py)
  bulge             visual exaggeration of the equatorial bulge (0 = sphere)
  wind, path, bands, moon, green, westcoast   overlay strengths 0..1
"""
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL
from engine.stage import keys

HI = ROOT / "assets" / "hires"
D_M = 21385.0

BAKE_FS = """
#version 410
in vec2 uv; out vec4 o; uniform float swirl;
""" + NOISE_GLSL + """
const float PI=3.14159265;
void main(){
  float lon=(uv.x-0.5)*2.*PI, lat=(0.5-uv.y)*PI;
  vec3 n=vec3(cos(lat)*sin(lon), sin(lat), cos(lat)*cos(lon));
  // swirl systems: twist the sample point around a handful of storm centres
  vec3 p=n;
  for(int i=0;i<14;i++){
    float a=hash(vec3(float(i),2.,5.))*6.2832, b=(hash(vec3(float(i),7.,1.))-0.5)*2.2;
    vec3 c=vec3(cos(b)*sin(a), sin(b), cos(b)*cos(a));
    float d=distance(n,c), t=swirl*5.0*exp(-d*d*22.)*sign(b+0.001);
    p=p*cos(t)+cross(c,p)*sin(t)+c*dot(c,p)*(1.-cos(t));
  }
  vec3 w=vec3(fbm(p*3.1),fbm(p*3.1+5.2),fbm(p*3.1+9.7));
  float v=fbm(p*vec3(3.2,6.5,3.2)+w*3.0);
  v+=0.45*(fbm(p*14.+w*5.)-0.5)+0.25*(fbm(p*52.+w*9.)-0.5);
  float L=abs(lat)*180./PI;                                   // cloudy tropics and storm tracks, clear subtropics
  v+=0.07*exp(-pow((L-6.)/9.,2.))+0.09*exp(-pow((L-52.)/14.,2.))-0.07*exp(-pow((L-25.)/10.,2.));
  o=vec4(vec3(smoothstep(0.47,0.80,v)),1.);
}
"""

PLANET_FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D day, night, elev, clouds, calmclouds;
uniform float calm;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, sun, moonpos;
uniform float tanf, aspect, time, spin, cloudrot, flood, sealevel, squash, bands, path, moon, green, westcoast, resy, heat;
uniform vec2 shift;
""" + NOISE_GLSL + """
const float PI=3.14159265, D=21385.0;
vec3 stars(vec3 d){
  vec3 col=vec3(0.);
  for(int i=0;i<2;i++){
    float s=170.+float(i)*190.; vec3 p=d*s, c=floor(p); float h=hash(c+float(i)*7.);
    if(h>0.985){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5;
      col+=vec3(0.8,0.86,1.0)*smoothstep(0.24,0.,length(fract(p)-0.5-j*0.5))*(h-0.985)*55./(1.+float(i)); }
  }
  float neb=noise(d*2.3)*noise(d*5.1+3.); col+=vec3(0.010,0.015,0.032)*neb;
  return col;
}
float height(vec2 st, float lat){ float c=cos(lat); return textureLod(elev,st,0.).r + flood*D*c*c - sealevel; }
float cloudAt(vec3 n){
  float a=-cloudrot; n.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*n.xz;
  vec2 st=vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI);
  float l=max(0.,log2(length(cam_pos)-0.98)+0.6);
  return mix(textureLod(clouds,st,l).r, textureLod(calmclouds,st,l).r, calm);
}
void main(){
  vec2 p=(uv*2.-1.-shift)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  // ellipsoid: stretch space along y so the planet becomes a unit sphere
  vec3 S=vec3(1.,1./(1.-squash),1.);
  vec3 ro=cam_pos*S, d=rd*S; float A=dot(d,d), B=dot(ro,d), C=dot(ro,ro)-1.; float disc=B*B-A*C;
  vec3 col; float tplanet=1e9;
  if(disc>0. && B<0.){
    float t=(-B-sqrt(disc))/A; tplanet=t;
    vec3 ns=ro+d*t; vec3 n=normalize(ns*S);                 // surface normal in world space
    vec3 g=normalize(ns);
    float lat=asin(clamp(g.y,-1.,1.)); float lon=atan(g.x,g.z)-spin;
    vec2 st=vec2(fract(lon/(2.*PI)+0.5), 0.5-lat/PI);
    float px=2.*tanf/resy*t/max(dot(n,-rd),0.22);
    float lod=max(0.,log2(px/(2.*PI)*float(textureSize(day,0).x)));
    vec3 dm=textureLod(day,st,lod).rgb, nt=textureLod(night,st,max(0.,lod-0.3)).rgb;
    float raw=textureLod(elev,st,0.).r;
    float h=height(st,lat);
    float water, depth;
    if(flood<0.001){ water=smoothstep(0.015,0.05,dm.b-dm.r)*step(raw,30.); depth=max(-raw,0.); }
    else { water=smoothstep(30.,-30.,h); depth=max(-h,0.); }
    vec3 ground=dm;
    if(flood>0.001 && raw<0.){                              // sea floor that is now exposed
      float rough=fbm(g*90.);
      vec3 bed=mix(vec3(0.20,0.145,0.095), vec3(0.42,0.33,0.22), smoothstep(-5500.,-300.,raw)+0.35*(rough-0.5));
      bed=mix(bed, vec3(0.62,0.56,0.45), smoothstep(-250.,0.,raw)*0.5);
      ground=mix(dm, bed*(0.75+0.5*fbm(g*330.)), smoothstep(5.,-60.,raw));
    }
    if(green>0.) ground=mix(ground, vec3(0.045,0.13,0.045)*(0.6+0.9*fbm(g*45.)),
                            green*smoothstep(0.42,0.62,fbm(g*7.+3.))*(1.-smoothstep(0.9,1.3,abs(lat))));
    // hill shading from the elevation data
    float e=1./float(textureSize(elev,0).x);
    float hx=textureLod(elev,st+vec2(e,0.),0.).r-textureLod(elev,st-vec2(e,0.),0.).r;
    float hy=textureLod(elev,st-vec2(0.,e*2.),0.).r-textureLod(elev,st+vec2(0.,e*2.),0.).r;
    vec3 east=normalize(vec3(n.z,0.,-n.x)+1e-5), north=cross(n,east);
    vec3 nl=normalize(n-(east*hx+north*hy)*0.000022*(1.-water));
    float sd=dot(n,sun), sl=max(dot(nl,sun),0.);
    float dayk=smoothstep(-0.10,0.22,sd);
    vec3 lit=pow(ground,vec3(1.6))*sl*1.75*vec3(1.05,1.0,0.94);
    if(water>0.001){
      vec3 sea=mix(vec3(0.012,0.085,0.12), vec3(0.0035,0.014,0.050), smoothstep(0.,3500.,depth));
      if(flood<0.001) sea=pow(dm,vec3(1.5))*0.75;
      vec3 wn=normalize(n+0.012*(vec3(noise(g*900.+time*0.4),noise(g*900.+7.),noise(g*900.-time*0.4))-0.5));
      vec3 hv=normalize(sun-rd);
      float spec=pow(max(dot(wn,hv),0.),260.)*0.75+pow(max(dot(wn,hv),0.),30.)*0.06;
      vec3 wcol=sea*max(sd,0.)*2.2+vec3(1.0,0.86,0.66)*spec*dayk;
      lit=mix(lit,wcol,water);
      if(flood>0.001) lit+=vec3(0.10,0.45,0.60)*exp(-abs(h)/90.)*0.22*dayk;
    }
    vec3 nightbase=pow(ground,vec3(1.5))*vec3(0.030,0.047,0.095)*(1.-0.75*water)+vec3(0.0012,0.0028,0.009);
    float lum=max(nt.r-nt.b*0.55-0.045,0.);
    vec3 lights=vec3(1.0,0.55,0.20)*pow(lum,1.2)*3.6*(1.-water)*(1.-min(flood*4.,1.))*(1.-green);
    col=lit+(nightbase+lights)*(1.-dayk);
    // clouds with a soft shadow
    float cl=cloudAt(n), sh=cloudAt(normalize(n+sun*0.010));
    col*=1.-0.42*sh*dayk;
    vec3 term=mix(vec3(1.35,0.62,0.32),vec3(1.0,0.98,0.96),smoothstep(0.0,0.35,sd));
    vec3 cc=term*max(sd+0.04,0.)*1.15+vec3(0.006,0.010,0.022)+lights*0.12;
    col=mix(col,cc,cl*0.88*(1.-green*0.2));
    // tropical-to-polar surface speed bands
    if(bands>0.){
      float v=cos(lat);
      vec3 bc=mix(vec3(0.05,0.35,0.9),vec3(1.4,0.45,0.08),v*v);
      float line=smoothstep(0.018,0.0,abs(fract(lat*180./PI/15.+0.5)-0.5));
      col=mix(col, col*0.55+bc*v*0.45, bands*0.62); col+=bc*line*bands*0.9;
    }
    if(westcoast>0. && flood<0.001 && raw<60. && raw>-900.){  // coasts that face the oncoming sea
      float w0=step(raw,0.); float e2=e*9.;
      float east_land=step(0.,textureLod(elev,st+vec2(e2,0.),0.).r);
      float k=w0*east_land*(1.-smoothstep(1.0,1.25,abs(lat)));
      col+=vec3(0.15,0.9,1.2)*k*westcoast*(0.7+0.5*sin(time*5.-lon*60.));
    }
    float fres=pow(1.-max(dot(n,-rd),0.),3.0);
    vec3 atm=mix(vec3(0.07,0.22,0.68),vec3(1.2,0.45,0.15),smoothstep(0.34,0.0,abs(sd))*0.8);
    col+=atm*fres*(0.12+1.25*smoothstep(-0.2,0.4,sd));
    col+=vec3(0.03,0.09,0.22)*(1.-max(dot(n,-rd),0.))*dayk*0.5;
    if(heat>0.){                                           // schematic: hot under the Sun, cold opposite
      float sh=dot(n,sun);
      vec3 hc=mix(vec3(0.05,0.20,0.75), vec3(0.45,0.55,0.75), smoothstep(-1.,-0.15,sh));
      hc=mix(hc, vec3(1.3,0.55,0.08), smoothstep(-0.05,0.45,sh));
      hc=mix(hc, vec3(1.25,0.10,0.03), smoothstep(0.55,0.97,sh));
      float iso=smoothstep(0.05,0.,abs(fract(sh*6.+0.5)-0.5));
      col=mix(col, col*0.22+hc*0.30+hc*iso*0.30, heat*0.9);
    }
  } else {
    col=stars(rd);
    float b=dot(cam_pos,rd); float closest=length(cam_pos*S-rd*S*dot(cam_pos*S,rd*S)/dot(rd*S,rd*S));
    float hh=max(closest-1.0,0.);
    if(b<0.){
      vec3 n=normalize(cam_pos-rd*b); float sd=dot(n,sun);
      vec3 atm=mix(vec3(0.05,0.20,0.66),vec3(1.4,0.52,0.16),smoothstep(0.45,0.0,abs(sd))*0.8);
      col+=atm*(exp(-hh*75.)*0.85+exp(-hh*16.)*0.13)*(0.10+1.5*smoothstep(-0.3,0.4,sd));
    }
    float sg=max(dot(rd,sun),0.);
    col+=vec3(1.0,0.84,0.62)*(smoothstep(0.99986,0.99994,sg)*14.+pow(sg,1500.)*2.2+pow(sg,60.)*0.16);
  }
  if(moon>0.){
    vec3 oc=cam_pos-moonpos; float b=dot(oc,rd), c=dot(oc,oc)-0.075, q=b*b-c;
    if(q>0. && -b-sqrt(q)<tplanet){
      vec3 n=normalize(oc+rd*(-b-sqrt(q)));
      float m=0.55+0.6*fbm(n*4.)+0.25*(noise(n*22.)-0.5);
      col=mix(col, vec3(0.22,0.21,0.20)*m*(max(dot(n,sun),0.)*1.9+0.02), moon);
    }
  }
  // the yearly track of the overhead Sun is drawn as geometry (see render)
  o=vec4(col,1.);
}
"""

LINE_VS = """
#version 410
in vec2 corner; in vec3 a, b; in vec4 col;
uniform vec3 cam_pos, cam_r, cam_u, cam_f; uniform float tanf, aspect, width; uniform vec2 res, shift;
out float side; out vec4 c;
vec4 proj(vec3 p){ vec3 q=p-cam_pos; float z=dot(q,cam_f);
  return vec4(dot(q,cam_r)/(tanf*aspect)+shift.x*z, dot(q,cam_u)/tanf+shift.y*z, 0., z); }
void main(){
  vec4 A=proj(a), B=proj(b);
  if(A.w<0.05||B.w<0.05){ gl_Position=vec4(2.,2.,2.,1.); side=0.; c=vec4(0.); return; }
  vec2 d=B.xy/B.w*res-A.xy/A.w*res; d=length(d)>1e-4?normalize(d):vec2(1,0);
  vec4 P=mix(A,B,corner.x);
  P.xy+=vec2(-d.y,d.x)*corner.y*width/res*2.*P.w*0.5;
  gl_Position=P; side=corner.y;
  // hide what is behind the planet
  vec3 m=mix(a,b,corner.x), rd=m-cam_pos; float tm=length(rd); rd/=tm;
  float bb=dot(cam_pos,rd), dd=bb*bb-dot(cam_pos,cam_pos)+1.;
  float vis=(dd>0. && -bb-sqrt(dd)<tm-0.02) ? 0. : 1.;
  c=vec4(col.rgb, col.a*vis);
}
"""
LINE_FS = """
#version 410
in float side; in vec4 c; out vec4 o;
void main(){ o=vec4(c.rgb*c.a*exp(-side*side*4.2),1.); }
"""


def xyz(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1)


def val(p, name, u, default):
    v = p.get(name, default)
    if isinstance(v, list):
        return float(keys(v, u)[0])
    return float(v)


class Scene:
    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        self.planet = r.program(FULLSCREEN_VS, PLANET_FS)
        self.day = r.image_texture(HI / "day_8k.jpg")
        self.night = r.image_texture(HI / "BlackMarble_2016_3km.jpg")
        z = np.load(HI / "elevation.npy").astype("f4")
        self.elev = ctx.texture((z.shape[1], z.shape[0]), 1, z.tobytes(), dtype="f4")
        self.elev.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.elev.repeat_y = False
        self.sea = np.load(HI / "sea_levels.npy")
        self.clouds = self.bake(1.0)
        self.calmclouds = self.bake(0.0)   # no rotation, no cyclones
        self.line = r.program(LINE_VS, LINE_FS)
        corner = ctx.buffer(np.array([0, -1, 1, -1, 0, 1, 1, 1], "f4").tobytes())
        self.lbuf = ctx.buffer(reserve=40000 * 40)
        self.lvao = ctx.vertex_array(self.line, [(corner, "2f", "corner"), (self.lbuf, "3f 3f 4f/i", "a", "b", "col")])
        rng = np.random.default_rng(11)
        n = 2600
        self.w_lat = np.degrees(np.arcsin(rng.uniform(-0.96, 0.96, n)))
        self.w_lon = rng.uniform(-180, 180, n)
        self.w_h = rng.uniform(1.012, 1.075, n)
        self.w_ph = rng.random(n)

    def bake(self, swirl):
        ctx = self.r.ctx
        prog = self.r.program(FULLSCREEN_VS, BAKE_FS)
        tex = ctx.texture((4096, 2048), 3)
        fbo = ctx.framebuffer([tex])
        fbo.use()
        prog["swirl"].value = swirl
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.r.fullscreen(prog)
        tex.build_mipmaps()
        tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        tex.repeat_y = False
        return tex

    def draw_lines(self, a, b, col, width):
        n = min(len(a), 40000)
        if not n:
            return
        data = np.empty((n, 10), "f4")
        data[:, :3], data[:, 3:6], data[:, 6:] = a[:n], b[:n], col[:n]
        self.lbuf.write(data.tobytes())
        self.line["width"].value = width * self.r.h / 1080
        self.lvao.render(moderngl.TRIANGLE_STRIP, instances=n)

    def render(self, t, p, dur):
        r, ctx = self.r, self.r.ctx
        u = min(max(t / dur, 0.0), 1.0)
        g = lambda name, d: val(p, name, u, d)
        lon, lat, dist = g("lon", 0), g("lat", 15), g("dist", 3.2)
        f_pos = xyz(lon, lat) * dist
        fwd = -f_pos / np.linalg.norm(f_pos)
        right = np.cross(fwd, [0, 1, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        roll = np.radians(g("roll", 0))
        right, up = right * np.cos(roll) + up * np.sin(roll), up * np.cos(roll) - right * np.sin(roll)
        tanf = np.tan(np.radians(g("fov", 34)) / 2)
        sun = xyz(g("sun_lon", -40), g("sun_lat", 12))
        flood = g("flood", 0)
        sealevel = float(np.interp(flood, self.sea[:, 0], self.sea[:, 1]))
        shift = (g("tx", 0), g("ty", 0))
        cam = dict(cam_pos=tuple(f_pos), cam_r=tuple(right), cam_u=tuple(up), cam_f=tuple(fwd),
                   tanf=float(tanf), aspect=r.w / r.h, shift=shift)
        pr = self.planet
        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        uni = dict(cam, sun=tuple(sun), time=t, spin=np.radians(g("spin", 0)), cloudrot=np.radians(g("cloud", 0)),
                   flood=flood, sealevel=sealevel, squash=g("bulge", 0), bands=g("bands", 0), path=g("path", 0),
                   calm=g("calm", 0), moon=g("moon", 0), green=g("green", 0), westcoast=g("westcoast", 0), heat=g("heat", 0), resy=float(r.h),
                   moonpos=tuple(xyz(g("moon_lon", 60), 8) * 2.1))
        for k, v in uni.items():
            if k in pr:
                pr[k].value = v
        for i, (name, tex) in enumerate((("day", self.day), ("night", self.night), ("elev", self.elev),
                                         ("clouds", self.clouds), ("calmclouds", self.calmclouds))):
            tex.use(i)
            pr[name].value = i
        r.fullscreen(pr)

        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.ONE, moderngl.ONE
        for k, v in dict(cam, res=(float(r.w), float(r.h))).items():
            if k in self.line:
                self.line[k].value = v
        wind = g("wind", 0)
        if wind > 0.001:              # air keeps moving east at the old surface speed (length ~ cos latitude)
            travel = g("wind_travel", 0) + t * p.get("wind_rate", 9.0)
            c = np.cos(np.radians(self.w_lat))
            head = self.w_lon + travel * c + self.w_ph * 360
            seg = 14
            s = np.linspace(0, 1, seg + 1)
            lons = head[:, None] - (1 - s[None, :]) * (4 + 26 * c[:, None])
            pts = xyz(lons, np.repeat(self.w_lat[:, None], seg + 1, 1)) * self.w_h[:, None, None]
            tint = np.stack([0.25 + 1.1 * c ** 3, 0.55 + 0.05 * c, 1.0 - 0.75 * c ** 2], 1)
            alpha = wind * (0.10 + 0.42 * c ** 2)[:, None] * (s[:-1] ** 1.6)[None, :]
            col = np.concatenate([np.repeat(tint[:, None, :], seg, 1), alpha[..., None]], 2)
            self.draw_lines(pts[:, :-1].reshape(-1, 3), pts[:, 1:].reshape(-1, 3), col.reshape(-1, 4), 3.2)
        flow = g("flow", 0)
        if flow > 0.001:              # schematic air currents: day side to night side, aloft
            e1 = np.cross(sun, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(sun, e1)
            az = np.linspace(0, 2 * np.pi, 49)[:-1]
            seg = 40
            A, B, C = [], [], []
            for k in range(3):
                head = (t * 0.16 + k / 3 + 0.13 * np.sin(az * 5 + k)) % 1.0
                s = head[:, None] - 0.20 * (1 - np.linspace(0, 1, seg + 1))[None, :]
                th = 0.12 + np.clip(s, 0, 1) * 2.8
                dirs = np.cos(az)[:, None, None] * e1 + np.sin(az)[:, None, None] * e2
                pts = (np.cos(th)[..., None] * sun + np.sin(th)[..., None] * dirs) * (1.03 + 0.07 * np.sin(np.clip(s, 0, 1) * np.pi))[..., None]
                al = flow * np.linspace(0, 1, seg) ** 1.5 * np.ones((48, 1)) * np.sin(np.pi * np.clip(head, 0, 1))[:, None] * 0.9
                mix = np.clip(s[:, :-1], 0, 1)
                col = np.stack([1.5 - 1.2 * mix, 0.6 + 0.1 * mix, 0.15 + 1.1 * mix, al], -1)
                A.append(pts[:, :-1].reshape(-1, 3)); B.append(pts[:, 1:].reshape(-1, 3)); C.append(col.reshape(-1, 4))
            self.draw_lines(np.concatenate(A), np.concatenate(B), np.concatenate(C), 3.6)
        ref = g("refcircle", 0)
        if ref > 0.001:               # a perfect sphere, for comparison with the bulge
            a = np.linspace(0, 2 * np.pi, 241)
            pts = (np.cos(a)[:, None] * right + np.sin(a)[:, None] * up) * (1.0 - g("bulge", 0) + 0.004)
            col = np.tile([1.4, 1.3, 1.1, ref], (240, 1))
            col[1::2, 3] = 0
            pts = pts - fwd * 1.02           # just in front, so the planet never hides it
            pts = f_pos + (pts - f_pos) * (np.linalg.norm(f_pos) - 1.02) / np.linalg.norm(f_pos)
            ctx.enable(moderngl.BLEND)
            self.draw_lines(pts[:-1], pts[1:], col, 3.0)
        path = g("path", 0)
        if path > 0.001:              # yearly track of the overhead Sun on a non-rotating Earth (the ecliptic)
            eps = np.radians(23.44)
            node = np.radians(p.get("node", -90.0))
            s = np.linspace(0, 2 * np.pi, 721)
            lam = node + np.arctan2(np.sin(s) * np.cos(eps), np.cos(s))
            dec = np.arcsin(np.sin(eps) * np.sin(s))
            pts = xyz(np.degrees(lam), np.degrees(dec)) * 1.022
            shown = int(g("path_draw", 1.0) * 720)
            col = np.tile([1.6, 0.85, 0.25, path], (shown, 1))
            self.draw_lines(pts[:shown], pts[1:shown + 1], col, 7.0)
            mark = sun * 1.024
            ring = []
            e1 = np.cross(sun, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(sun, e1)
            for rad, al in ((0.022, 1.0), (0.05, 0.55), (0.085, 0.25)):
                a = np.linspace(0, 2 * np.pi, 49)
                ring.append((mark + rad * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2), al))
            for pts, al in ring:
                self.draw_lines(pts[:-1], pts[1:], np.tile([2.0, 1.4, 0.6, al * path], (48, 1)), 6.0)
        return 0.0
