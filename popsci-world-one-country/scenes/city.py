"""Scene: a hypothetical world capital at night, seen by a flying camera."""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL, ease
from engine.stage import keys

FOG = """
uniform vec3 cam_pos; uniform float time, alarm;
vec3 fogcol(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.075,0.052,0.060), vec3(0.004,0.009,0.028), smoothstep(0.0,0.28,h));
  c+=vec3(0.36,0.13,0.035)*exp(-h*14.)*(0.35+0.65*pow(max(dot(normalize(vec3(d.x,0,d.z)),vec3(0,0,-1)),0.),3.));
  return mix(c, vec3(dot(c,vec3(0.5,0.3,0.2)))*vec3(1.25,0.28,0.20), alarm);
}
vec3 fogged(vec3 c, vec3 wp){
  vec3 v=wp-cam_pos; float d=length(v);
  float f=1.-exp(-pow(d*0.0062,1.35));
  f=max(f, exp(-wp.y*0.22)*(1.-exp(-d*0.006))*0.75);
  return mix(c, fogcol(v/d), clamp(f,0.,1.));
}
"""

SKY_FS = """
#version 410
in vec2 uv; out vec4 o;
uniform vec3 cam_r, cam_u, cam_f; uniform float tanf, aspect;
""" + FOG + NOISE_GLSL + """
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 d=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  vec3 c=fogcol(d);
  vec3 s=d*220.; float h=hash(floor(s));
  if(h>0.992) c+=vec3(0.7,0.8,1.0)*smoothstep(0.35,0.,length(fract(s)-0.5))*smoothstep(0.08,0.35,d.y)*(h-0.992)*90.;
  float cl=fbm(vec3(d.x/(d.y+0.12),d.z/(d.y+0.12),time*0.03)*1.4);
  c+=vec3(0.10,0.055,0.045)*smoothstep(0.48,0.85,cl)*smoothstep(0.0,0.1,d.y)*(1.-smoothstep(0.2,0.6,d.y));
  // moon
  vec3 m=normalize(vec3(-0.42,0.30,-1.0)); float md=distance(d,m);
  c+=vec3(1.0,0.93,0.85)*smoothstep(0.0262,0.0250,md)*(0.55+0.45*fbm(d*90.))*1.1;
  c+=vec3(0.5,0.45,0.45)*exp(-md*26.)*0.25;
  // searchlights
  for(int i=0;i<3;i++){
    float fi=float(i);
    vec2 base=vec2((fi-1.)*0.55+0.1,0.0); float ang=sin(time*(0.45+0.13*fi)+fi*2.1)*0.55;
    vec2 q=vec2(atan(d.x,-d.z),d.y)-base; vec2 dir=vec2(sin(ang),cos(ang));
    float along=dot(q,dir), across=abs(q.x*dir.y-q.y*dir.x);
    if(along>0.) c+=mix(vec3(0.16,0.28,0.55),vec3(0.75,0.04,0.02),alarm)*exp(-pow(across/(0.004+along*0.035),2.))*exp(-along*3.4)*0.55;
  }
  o=vec4(c,1.);
}
"""

BOX_VS = """
#version 410
in vec3 pos; in vec3 nrm;
in vec3 centre; in vec3 size; in float seed; in float kind;
uniform mat4 mvp; uniform float rise;
out vec3 wp; out vec3 n; out vec3 local; out vec3 dim; out float sd; flat out int knd;
void main(){
  float g=clamp(rise*1.6-fract(seed*7.3)*0.6,0.,1.); g=1.-pow(1.-g,3.);
  vec3 s=size; vec3 c=centre; knd=int(kind+0.5);
  if(knd==0){ float m=mix(0.55,1.0,g); s.y*=m; c.y*=m; }
  wp=c+pos*s; n=normalize(nrm/max(s,vec3(0.001))); local=pos*s; dim=s; sd=seed;
  gl_Position=mvp*vec4(wp,1.);
}
"""
BOX_FS = """
#version 410
in vec3 wp; in vec3 n; in vec3 local; in vec3 dim; in float sd; flat in int knd; out vec4 o;
uniform float curved, blackout;
""" + FOG + NOISE_GLSL + """
float band(float x,float lo,float hi,float aa){ return smoothstep(lo-aa,lo+aa,x)-smoothstep(hi-aa,hi+aa,x); }
void main(){
  vec3 v=normalize(wp-cam_pos);
  vec3 sun=normalize(vec3(-0.5,0.3,-0.6));
  vec3 c=vec3(0.010,0.015,0.028)*(0.6+0.9*max(dot(n,sun),0.));
  c+=vec3(0.10,0.045,0.015)*exp(-wp.y*0.45);                        // street glow from below
  float rim=pow(1.-abs(dot(v,n)),3.);
  c+=fogcol(reflect(v,n))*(0.10+0.55*rim);                           // glass picks up the sky
  float u=curved>0.5 ? atan(local.x,local.z)*dim.x*0.5 : (abs(n.x)>abs(n.z)?local.z:local.x);
  float w=abs(n.x)>abs(n.z)?dim.z:dim.x;
  float lit=step(blackout, fract(sd*91.7));
  if(knd==0){
    if(n.y<0.6){
      float style=fract(sd*23.7);
      vec2 pitch= style<0.33 ? vec2(0.34,0.46) : style<0.66 ? vec2(1.3,0.40) : vec2(0.22,1.1);
      vec2 cell=vec2((u+31.)/pitch.x, local.y/pitch.y);
      vec2 id=floor(cell), f=fract(cell); vec2 aa=fwidth(cell)*0.8;
      float win = style<0.33 ? band(f.x,0.18,0.82,aa.x)*band(f.y,0.28,0.78,aa.y)
                : style<0.66 ? band(f.x,0.03,0.97,aa.x)*band(f.y,0.40,0.72,aa.y)
                             : band(f.x,0.30,0.70,aa.x)*band(f.y,0.06,0.94,aa.y);
      float h=hash(vec3(id,sd*97.+n.x*3.+n.z*11.));
      float floorlit=hash(vec3(id.y*0.37,sd*31.,2.));
      float on=step(0.76-0.24*step(0.82,floorlit),h)*step(0.015,fract(h*19.+time*0.02));
      vec3 wc=mix(vec3(1.0,0.60,0.26),vec3(0.55,0.78,1.0),step(0.78,fract(sd*13.7)));
      float far=clamp(max(aa.x,aa.y)*1.6,0.,1.);
      c+=lit*wc*mix(win*on*(0.3+1.0*fract(h*7.)), 0.07, far);
      c+=lit*vec3(1.0,0.55,0.2)*smoothstep(0.55,0.0,local.y)*0.25;         // lit lobbies
      float crown=step(0.86,fract(sd*5.3))*smoothstep(0.14,0.0,abs(local.y-dim.y+0.16));
      c+=lit*mix(vec3(1.0,0.5,0.15),vec3(0.2,0.7,0.9),step(0.5,fract(sd*9.)))*crown*2.0;
      if(curved<0.5){ float edge=step(0.93,fract(sd*3.1))*smoothstep(0.07,0.02,w*0.5-abs(u)); c+=lit*vec3(0.3,0.65,1.0)*edge; }
    } else {
      c=c*0.8+vec3(0.012,0.014,0.022);                                 // roofs
      vec2 q=abs(local.xz)/dim.xz;
      c+=vec3(0.5,0.3,0.15)*step(0.8,fract(sd*4.1))*smoothstep(0.03,0.0,abs(max(q.x,q.y)-0.40))*0.6;
    }
  } else if(knd==1){                                                   // concrete and steel
    c=vec3(0.030,0.032,0.042)*(0.7+0.6*max(dot(n,sun),0.))+vec3(0.14,0.07,0.025)*exp(-wp.y*0.6);
    c+=vec3(1.0,0.62,0.28)*step(0.4,dim.x+dim.z)*smoothstep(0.05,0.0,dim.y-local.y)*step(abs(n.y),0.5)*0.9;
  } else if(knd==2){                                                   // trees
    c=vec3(0.006,0.020,0.016)*(0.6+noise(wp*4.))+vec3(0.08,0.04,0.01)*exp(-wp.y*2.5);
  } else if(knd==3){                                                   // parliament dome
    float a=atan(local.x,local.z);
    float rib=smoothstep(0.12,0.0,abs(fract(a*24./6.28318)-0.5)-0.34);
    float ring=smoothstep(0.05,0.0,abs(fract(local.y/dim.y*6.)-0.5)-0.44);
    float h=local.y/dim.y;
    c=vec3(0.10,0.065,0.040)*(0.5+max(dot(n,sun),0.))+vec3(1.0,0.66,0.30)*(rib*0.55*(1.-h)+ring*0.35+0.10*(1.-h));
    c+=vec3(1.0,0.82,0.5)*smoothstep(0.90,1.0,h)*2.2+fogcol(reflect(v,n))*rim*0.5;
  } else if(knd==4){                                                   // train cars
    c=vec3(0.05,0.06,0.08);
    float yy=local.y/dim.y; float along=dim.x>dim.z?local.x:local.z;
    if(n.y<0.5) c+=vec3(1.0,0.86,0.62)*band(yy,0.42,0.72,0.04)*band(fract(along/0.42),0.12,0.88,0.05)*1.8;
    c+=vec3(0.2,0.75,0.9)*band(yy,0.10,0.20,0.03)*1.2;
  } else {                                                             // light strips
    c=mix(vec3(1.0,0.60,0.25),vec3(0.3,0.75,0.95),step(0.5,sd))*1.5;
  }
  o=vec4(fogged(c,wp),1.);
}
"""
GROUND_VS = """
#version 410
in vec3 pos; uniform mat4 mvp; out vec3 wp;
void main(){ wp=pos; gl_Position=mvp*vec4(pos,1.); }
"""
GROUND_FS = """
#version 410
in vec3 wp; out vec4 o;
uniform sampler2D refl; uniform vec2 res;
""" + FOG + NOISE_GLSL + """
void main(){
  vec3 c=vec3(0.006,0.008,0.014);
  float river=abs(wp.x-riverx(wp.z));
""" + """
  if(river<7.0){
    vec3 v=normalize(wp-cam_pos);
    float a=noise(vec3(wp.x*1.1,wp.z*0.35,time*0.9)), b=noise(vec3(wp.x*3.0+7.,wp.z*1.2,time*1.6));
    vec3 nn=normalize(vec3((a-0.5)*0.30,1.,(b-0.5)*0.30));
    vec3 r=reflect(v,nn);
    vec2 q=gl_FragCoord.xy/res;
    vec2 wob=vec2((a-0.5)*0.012+(b-0.5)*0.006,(b-0.5)*0.030+(a-0.5)*0.014);
    vec3 m=vec3(0.); float cover=0.;
    for(int k=-2;k<=2;k++){ vec4 s=texture(refl,q+wob+vec2(0.,float(k)*0.006)); m+=s.rgb; cover+=s.a; }
    m/=5.; cover/=5.;
    c=mix(fogcol(r)*0.9, m, cover)*0.72+vec3(0.002,0.006,0.012);
    float glit=smoothstep(0.62,0.95,b)*smoothstep(0.5,0.9,noise(vec3(wp.x*0.9,0.,wp.z*0.08)));
    c+=m*glit*1.4;
    c+=vec3(1.0,0.55,0.2)*smoothstep(0.16,0.0,abs(river-6.85))*1.2;
  } else {
    vec2 g=abs(fract(wp.xz/6.0)-0.5)*6.0;
    float road=min(g.x,g.y);
    c+=vec3(0.55,0.23,0.05)*exp(-road*road*2.2)*(0.18+0.14*noise(vec3(wp.xz*1.7,0.)));
    float lamp=step(0.86,fract((wp.x+wp.z)*0.9))*exp(-pow(road-0.55,2.)*90.);
    c+=vec3(1.0,0.66,0.3)*lamp*1.2;
  }
  o=vec4(fogged(c,wp),1.);
}
"""
RIVER = "float riverx(float z){ return 7.0*sin(z*0.018)+3.0; }\n"
GROUND_FS = GROUND_FS.replace("void main(){", RIVER + "void main(){", 1)

SPRITE_VS = """
#version 410
in vec3 pos; in vec4 col; in float size;
uniform mat4 mvp; uniform vec3 cam_pos; out vec4 c; out float f;
void main(){
  vec4 p=mvp*vec4(pos,1.); gl_Position=p;
  gl_PointSize=clamp(size*900.0/max(p.w,0.5),1.0,18.0);
  c=col; f=exp(-pow(length(pos-cam_pos)*0.0062,1.35));
}
"""
SPRITE_FS = """
#version 410
in vec4 c; in float f; out vec4 o;
void main(){ vec2 q=gl_PointCoord*2.-1.; o=vec4(c.rgb*c.a*exp(-dot(q,q)*3.2)*f,1.); }
"""


def riverx(z):
    return 7.0 * np.sin(z * 0.018) + 3.0


def prism(sides, top=1.0, turn=0.0):
    """Unit solid: footprint within [-0.5,0.5], height 0..1; `top` < 1 tapers it."""
    ang = np.arange(sides + 1) * 2 * np.pi / sides + turn
    k = 0.5 / np.cos(np.pi / sides) if sides == 4 else 0.5
    ring = np.stack([np.sin(ang) * k, np.cos(ang) * k], 1)
    out = []
    for i in range(sides):
        (ax, az), (bx, bz) = ring[i], ring[i + 1]
        mid = (ang[i] + ang[i + 1]) / 2
        nrm = (np.sin(mid), (1 - top) * 0.5, np.cos(mid))
        lo_a, lo_b, hi_a, hi_b = (ax, 0, az), (bx, 0, bz), (ax * top, 1, az * top), (bx * top, 1, bz * top)
        if sides > 8:                                   # smooth shading for round towers
            na = (np.sin(ang[i]), 0, np.cos(ang[i])); nb = (np.sin(ang[i + 1]), 0, np.cos(ang[i + 1]))
        else:
            na = nb = nrm
        for p, n in ((lo_a, na), (lo_b, nb), (hi_b, nb), (lo_a, na), (hi_b, nb), (hi_a, na)):
            out.append((*p, *n))
        for p in ((0, 1, 0), hi_a, hi_b):
            out.append((*p, 0, 1, 0))
    return np.array(out, "f4")


def dome(seg=48, rings=14):
    def p(i, j):
        a, e = i / seg * 2 * np.pi, j / rings * np.pi / 2
        n = (np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e))
        return (n[0] * 0.5, n[1], n[2] * 0.5, n[0] * 0.5, n[1], n[2] * 0.5)
    out = []
    for i in range(seg):
        for j in range(rings):
            q = p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)
            out += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return np.array(out, "f4")


def perspective(eye, target, roll, fov, aspect):
    f = target - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    r, u = r * np.cos(roll) + u * np.sin(roll), u * np.cos(roll) - r * np.sin(roll)
    V = np.eye(4); V[0, :3] = r; V[1, :3] = u; V[2, :3] = -f
    V[:3, 3] = -V[:3, :3] @ eye
    t = 1 / np.tan(fov / 2); n, far = 0.3, 900.0
    P = np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (far + n) / (n - far), 2 * far * n / (n - far)], [0, 0, -1, 0]])
    return (P @ V).T.astype("f4"), r.astype("f4"), u.astype("f4"), f.astype("f4")


class Scene:
    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        rng = np.random.default_rng(11)
        box, rnd, tap, octa, dom, bush = [], [], [], [], [], []   # instances per mesh
        lamps, tops = [], []
        add = lambda lst, x, y, z, w, h, d, seed=None, kind=0: lst.append(
            (x, y, z, w, h, d, rng.random() if seed is None else seed, kind))
        PX, PZ = -20.0, -165.0                              # parliament square
        for gx in range(-30, 31):
            for gz in range(-62, 12):
                cx, cz = gx * 6.0 + 3, gz * 6.0 + 3
                off = abs(cx - riverx(cz))
                if off < 14 or np.hypot(cx - PX, cz - PZ) < 19 or abs(cz + 81) < 3:
                    continue
                core = np.exp(-(((cx + 8) / 45) ** 2 + ((cz + 150) / 90) ** 2))
                if rng.random() < 0.07 and core < 0.7:      # park block
                    for _ in range(38):
                        x, z = cx + rng.uniform(-2.3, 2.3), cz + rng.uniform(-2.3, 2.3)
                        d = rng.uniform(0.35, 0.8)
                        add(bush, x, 0.15, z, d, d * 0.8, d, kind=2)
                    lamps += [(cx + rng.uniform(-2, 2), 0.3, cz + rng.uniform(-2, 2)) for _ in range(5)]
                    continue
                for dx in (-1.25, 1.25):
                    for dz in (-1.25, 1.25):
                        if rng.random() < 0.18:
                            continue
                        x, z = cx + dx, cz + dz
                        h = rng.uniform(0.6, 2.6) + core * rng.uniform(0, 1) ** 1.6 * 24
                        if rng.random() < 0.012:
                            h *= 1.8
                        if abs(cx) < 28 and cz > -40:
                            h = min(h, 5.5)                 # keep the flight path clear
                        if -34 < cx < -6 and -150 < cz < -92:
                            h = min(h, 5.0)                 # open view onto the parliament
                        w, dp = rng.uniform(1.2, 2.1), rng.uniform(1.2, 2.1)
                        style = rng.random()
                        if h > 9:
                            if style < 0.30:                # round tower with a lit cap
                                add(rnd, x, 0, z, w, h, w)
                                add(dom, x, h, z, w, w * 0.45, w, kind=0)
                            elif style < 0.55:              # tapered tower
                                add(tap, x, 0, z, w * 1.15, h * 1.1, dp * 1.15)
                            elif style < 0.70:
                                add(octa, x, 0, z, w * 1.1, h, w * 1.1)
                                add(octa, x, h, z, w * 0.65, h * 0.18, w * 0.65)
                            else:                            # stepped tower
                                add(box, x, 0, z, w, h * 0.72, dp)
                                add(box, x, h * 0.72, z, w * 0.72, h * 0.2, dp * 0.72)
                                add(box, x, h * 0.92, z, w * 0.45, h * 0.12, dp * 0.45)
                            if h > 13 and rng.random() < 0.6:
                                add(box, x, h * 1.04, z, 0.07, h * 0.18, 0.07, kind=1)
                                tops.append((x, h * 1.22, z))
                        else:
                            add(box if style < 0.85 else rnd, x, 0, z, w, h, dp)
                            for _ in range(rng.integers(0, 3)):      # rooftop plant
                                add(box, x + rng.uniform(-.3, .3) * w, h, z + rng.uniform(-.3, .3) * dp,
                                    rng.uniform(.2, .45), rng.uniform(.1, .3), rng.uniform(.2, .45), kind=1)
        # world parliament: plaza, colonnade, dome, two towers behind
        add(rnd, PX, 0, PZ, 30, 0.5, 30, kind=1)
        add(rnd, PX, 0.5, PZ, 20, 1.0, 20, kind=1)
        for k in range(40):
            a_ = k / 40 * 2 * np.pi
            add(rnd, PX + np.sin(a_) * 9, 1.5, PZ + np.cos(a_) * 9, 0.45, 3.6, 0.45, kind=1)
        add(rnd, PX, 1.5, PZ, 14, 3.6, 14, seed=0.87)
        add(rnd, PX, 5.1, PZ, 19.4, 0.6, 19.4, kind=1)
        add(rnd, PX, 5.3, PZ, 19.0, 0.18, 19.0, seed=0.1, kind=5)
        add(rnd, PX, 5.7, PZ, 13, 2.2, 13, seed=0.87)
        add(dom, PX, 7.9, PZ, 12.4, 8.5, 12.4, kind=3)
        add(box, PX, 16.2, PZ, 0.18, 5, 0.18, kind=1)
        tops.append((PX, 21.2, PZ))
        for side in (-1, 1):
            add(tap, PX + side * 13, 0, PZ - 16, 4.5, 36, 4.5, seed=0.3 + 0.01 * side)
            add(box, PX + side * 13, 36, PZ - 16, 0.2, 7, 0.2, kind=1)
            tops.append((PX + side * 13, 43, PZ - 16))
        # bridges
        cables = []
        for bz, style in ((-22.0, 0), (-60.0, 1), (-112.0, 0)):
            bx = riverx(bz)
            add(box, bx, 1.15, bz, 18.5, 0.35, 2.4, kind=1)
            for side in (-1.15, 1.15):
                add(box, bx, 1.5, bz + side, 18.5, 0.05, 0.05, seed=0.2, kind=5)
                if style == 0:                               # arch
                    for i in range(46):
                        u = i / 45 * 2 - 1
                        add(box, bx + u * 7.2, 1.3 + 3.4 * (1 - u * u), bz + side, 0.42, 0.22, 0.14, kind=1)
                        if i % 5 == 0:
                            add(box, bx + u * 7.2, 1.3, bz + side, 0.08, 3.4 * (1 - u * u) + 0.05, 0.08, kind=1)
                        lamps.append((bx + u * 7.2, 1.55 + 3.4 * (1 - u * u), bz + side))
                else:                                        # cable-stayed
                    for px in (-4.0, 4.0):
                        add(tap, bx + px, 0, bz + side, 0.55, 7.5, 0.55, kind=1)
                        tops.append((bx + px, 7.5, bz + side))
                        for k in range(1, 7):
                            for dirn in (-1, 1):
                                for q in np.linspace(0, 1, 16):
                                    cables.append((bx + px + dirn * k * 0.75 * q, 7.3 - (7.3 - 1.5) * q, bz + side))
        self.cables = np.array(cables)
        # elevated railways: along the west bank and across the city
        for z in np.arange(-320, 60, 1.5):
            x = riverx(z) - 11.5
            add(box, x, 3.0, z, 1.5, 0.22, 1.56, kind=1)
            if int(z / 1.5) % 4 == 0:
                add(box, x, 0, z, 0.28, 3.0, 0.28, kind=1)
                lamps.append((x + 0.8, 3.15, z))
        for x in np.arange(-160, 160, 2.0):
            add(box, x, 4.0, -81, 2.06, 0.22, 1.5, kind=1)
            if int(x / 2) % 4 == 0:
                add(box, x, 0, -81, 0.3, 4.0, 0.3, kind=1)
                lamps.append((x, 4.15, -80.2))
        self.tops = np.array(tops)
        self.lamps = np.array(lamps)
        self.people = np.column_stack([rng.uniform(0, 2 * np.pi, 700), rng.uniform(9.8, 14.8, 700),
                                       rng.uniform(-0.05, 0.05, 700)])
        self.park_centre = (PX, PZ)

        self.box = r.program(BOX_VS, BOX_FS)

        def batch(mesh, rows, curved, reserve=None):
            vbo = ctx.buffer(np.array(rows, "f4").tobytes()) if reserve is None else ctx.buffer(reserve=reserve)
            vao = ctx.vertex_array(self.box, [(ctx.buffer(mesh.tobytes()), "3f 3f", "pos", "nrm"),
                                              (vbo, "3f 3f 1f 1f/i", "centre", "size", "seed", "kind")])
            return [vao, len(mesh), len(rows) if rows is not None else 0, curved, vbo]

        square = prism(4, turn=np.pi / 4)
        self.batches = [batch(square, box, 0), batch(prism(20), rnd, 1), batch(prism(4, 0.55, np.pi / 4), tap, 0),
                        batch(prism(8, turn=np.pi / 8), octa, 0), batch(dome(32, 10), dom, 1), batch(dome(7, 3), bush, 1)]
        self.trains = batch(square, None, 0, reserve=64 * 32)
        self.refl = ctx.texture((r.w // 2, r.h // 2), 4, dtype="f2")
        self.refl.repeat_x = self.refl.repeat_y = False
        self.refl_fbo = ctx.framebuffer([self.refl], ctx.depth_renderbuffer((r.w // 2, r.h // 2)))
        self.sky = r.program(FULLSCREEN_VS, SKY_FS)
        self.ground = r.program(GROUND_VS, GROUND_FS)
        g = np.array([-400, 0, -600, 400, 0, -600, -400, 0, 90, 400, 0, 90], "f4")
        self.gvao = ctx.vertex_array(self.ground, [(ctx.buffer(g.tobytes()), "3f", "pos")])
        self.sprite = r.program(SPRITE_VS, SPRITE_FS)

        n = 2600                                   # vehicles on the street grid + skyways
        self.v_axis = rng.integers(0, 2, n)
        self.v_line = np.where(self.v_axis == 0, rng.integers(-14, 15, n) * 6.0, rng.integers(-45, 8, n) * 6.0)
        self.v_off = rng.random(n)
        self.v_dir = rng.choice([-1.0, 1.0], n)
        self.v_speed = rng.uniform(5, 13, n)
        self.v_y = np.full(n, 0.18)
        sky = rng.random(n) < 0.07
        self.v_y[sky] = rng.choice([7.5, 12.0], sky.sum())
        self.v_sky = sky
        m = 1400                                   # drifting dust / fireflies near the lens
        self.dust = np.column_stack([rng.uniform(-30, 30, m), rng.uniform(0, 28, m), rng.uniform(-110, 40, m)])
        self.dust_s = rng.random(m)
        self.sbuf = ctx.buffer(reserve=200000 * 32)
        self.svao = ctx.vertex_array(self.sprite, [(self.sbuf, "3f 4f 1f", "pos", "col", "size")])

    def sprites(self, t):
        parts = []
        for k in range(5):                         # head + trail samples
            tt = t - k * 0.035
            s = (self.v_off * 180 + self.v_dir * self.v_speed * tt) % 180
            along = np.where(self.v_axis == 0, s - 165, s - 90)
            lane = self.v_line + self.v_dir * 0.35
            x = np.where(self.v_axis == 0, lane, along)
            z = np.where(self.v_axis == 0, along - 40, lane)
            keep = (np.abs(x - riverx(z)) > 7) | self.v_sky | (np.abs(z % 60) < 1.5)
            toward = (self.v_axis == 0) & (self.v_dir > 0)
            col = np.zeros((len(x), 4))
            col[:] = (1.0, 0.18, 0.06, 1.5)
            col[toward] = (1.0, 0.82, 0.55, 1.6)
            col[self.v_axis == 1] = (1.0, 0.45, 0.12, 1.2)
            col[self.v_sky] = (0.25, 0.6, 1.0, 1.8)
            col[:, 3] *= (1 - k / 5.5)
            parts.append(np.column_stack([x, self.v_y, z, col, np.where(self.v_sky, 0.45, 0.30) * (1 - k * 0.09) * np.ones(len(x))])[keep])
        for bank, direction in ((-8.6, 1.0), (-7.9, 1.0), (7.9, -1.0), (8.6, -1.0)):   # riverside expressways
            i = np.arange(90)
            head = (i * 4.1 + (i * i % 7) * 0.9 + direction * 16.0 * t + bank * 3) % 370 - 300
            for k in range(14):
                z = head - direction * k * 0.22
                col = np.tile((1.0, 0.86, 0.6, 1.7) if direction > 0 else (1.0, 0.16, 0.05, 1.9), (len(z), 1))
                col[:, 3] *= (1 - k / 15) ** 1.5
                parts.append(np.column_stack([riverx(z) + bank, np.full(len(z), 0.35), z, col, np.full(len(z), 0.3)]))
        d = self.dust.copy()
        d[:, 0] += np.sin(t * 0.7 + self.dust_s * 40) * 0.8
        d[:, 1] = (d[:, 1] + t * (0.3 + self.dust_s)) % 28
        parts.append(np.column_stack([d, np.tile((1.0, 0.62, 0.28, 0.55), (len(d), 1)), 0.025 + 0.03 * self.dust_s]))
        def dots(p, rgba, size):
            n = len(p)
            parts.append(np.column_stack([p, np.tile(rgba, (n, 1)), np.full(n, size)]))
        T = self.tops                              # blinking aviation beacons
        on = (np.sin(t * 4 + T[:, 0] * 3 + T[:, 2]) > 0.6)
        dots(T[on], (1.0, 0.1, 0.05, 2.2), 0.30)
        dots(self.lamps, (1.0, 0.68, 0.34, 1.1), 0.16)
        dots(self.cables, (0.45, 0.8, 1.0, 0.55), 0.07)
        ang = self.people[:, 0] + self.people[:, 2] * t / 2      # crowds circling the parliament plaza
        rad = self.people[:, 1]
        px, pz = self.park_centre
        dots(np.column_stack([px + np.sin(ang) * rad, np.full(len(ang), 0.75), pz + np.cos(ang) * rad]),
             (1.0, 0.85, 0.62, 0.8), 0.09)
        return np.concatenate(parts).astype("f4")

    def train_cars(self, t):
        rows = []
        for head, speed, n in ((12.0, -13.0, 7), (-190.0, 15.0, 7)):   # west-bank line
            for k in range(n):
                z = head + speed * t - np.sign(speed) * k * 2.35
                rows.append((riverx(z) - 11.5, 3.22, z, 0.95, 0.85, 2.2, 0.5, 4))
        for k in range(8):                                             # crossing line
            rows.append((-34 + 13 * t - k * 2.5, 4.22, -81, 2.35, 0.85, 0.95, 0.5, 4))
        return np.array(rows, "f4")

    def draw_solids(self, mvp, eye, t):
        ctx = self.r.ctx
        self.box["mvp"].write(mvp.tobytes())
        self.box["cam_pos"].value = tuple(eye)
        if "time" in self.box:
            self.box["time"].value = t
        self.box["rise"].value = self.rise_value
        cars = self.train_cars(t)
        self.trains[4].write(cars.tobytes())
        self.trains[2] = len(cars)
        for vao, verts, count, curved, _ in self.batches + [self.trains]:
            self.box["curved"].value = float(curved)
            vao.render(moderngl.TRIANGLES, vertices=verts, instances=count)

    def draw_sprites(self, mvp, eye, count):
        ctx = self.r.ctx
        ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.sprite["mvp"].write(mvp.tobytes())
        self.sprite["cam_pos"].value = tuple(eye)
        self.svao.render(moderngl.POINTS, vertices=count)
        ctx.disable(moderngl.BLEND)

    def render(self, t, p, dur):
        r, ctx = self.r, self.r.ctx
        u = t / dur
        row = keys(p["cam"], u)                   # [u, eye x y z, look x y z, fov]
        eye, look = np.array(row[:3], float), np.array(row[3:6], float)
        fov = np.radians(float(row[6]))
        roll = p.get("roll", 0.0) * (1 - ease(u, 0, 0.5))
        mvp, rt, up, f = perspective(eye, look, roll, fov, r.w / r.h)
        v = p.get("blackout_at")
        blackout = 0.0 if v is None else 0.88 * ease(u, v[0], v[1])
        v = p.get("alarm_at")
        alarm = p.get("alarm", 0.0) if v is None else ease(u, v[0], v[1])
        self.rise_value = ease(t, 0.0, 2.6) if p.get("rise") else 1.0
        self.blackout = blackout
        for prog in (self.sky, self.ground, self.box):
            if "alarm" in prog:
                prog["alarm"].value = alarm
        if "blackout" in self.box:
            self.box["blackout"].value = blackout

        def put(prog, **kw):
            for k, v in kw.items():
                if k in prog:
                    prog[k].value = v

        data = self.sprites(t)
        if blackout > 0:                          # traffic and street lights die with the grid
            data[:, 6] *= np.where((data[:, 3] > 0.9) & (data[:, 4] < 0.2), 1.0, 1.0 - 0.85 * blackout)
        self.sbuf.write(data.tobytes())

        # 1) mirrored city, used by the river
        mirror = (np.diag([1.0, -1.0, 1.0, 1.0]) @ mvp).astype("f4")
        self.refl_fbo.use()
        self.refl_fbo.depth_mask = True
        ctx.disable(moderngl.BLEND)
        ctx.enable(moderngl.DEPTH_TEST)
        self.refl_fbo.clear(0.0, 0.0, 0.0, 0.0, depth=1.0)
        self.draw_solids(mirror, eye, t)
        self.refl_fbo.depth_mask = False
        self.draw_sprites(mirror, eye, len(data))
        self.refl_fbo.depth_mask = True

        # 2) the visible frame
        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        r.scene_fbo.depth_mask = True
        r.scene_fbo.clear(depth=1.0)
        put(self.sky, cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f), tanf=float(np.tan(fov / 2)),
            aspect=r.w / r.h, cam_pos=tuple(eye), time=t)
        r.fullscreen(self.sky)
        ctx.enable(moderngl.DEPTH_TEST)
        self.ground["mvp"].write(mvp.tobytes())
        put(self.ground, cam_pos=tuple(eye), time=t, res=(float(r.w), float(r.h)), refl=0)
        self.refl.use(0)
        self.gvao.render(moderngl.TRIANGLE_STRIP)
        self.draw_solids(mvp, eye, t)
        r.scene_fbo.depth_mask = False
        self.draw_sprites(mvp, eye, len(data))
        r.scene_fbo.depth_mask = True
        return 0.0
