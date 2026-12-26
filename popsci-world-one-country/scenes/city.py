"""Scene: a hypothetical world capital at night, seen by a flying camera."""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL, Track, ease

FOG = """
uniform vec3 cam_pos; uniform float time;
vec3 fogcol(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(0.075,0.052,0.060), vec3(0.004,0.009,0.028), smoothstep(0.0,0.28,h));
  c+=vec3(0.36,0.13,0.035)*exp(-h*14.)*(0.35+0.65*pow(max(dot(normalize(vec3(d.x,0,d.z)),vec3(0,0,-1)),0.),3.));
  return c;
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
    if(along>0.) c+=vec3(0.16,0.28,0.55)*exp(-pow(across/(0.004+along*0.035),2.))*exp(-along*3.4)*0.55;
  }
  o=vec4(c,1.);
}
"""

BOX_VS = """
#version 410
in vec3 pos; in vec3 nrm;
in vec3 centre; in vec3 size; in float seed;
uniform mat4 mvp; uniform float rise;
out vec3 wp; out vec3 n; out vec3 local; out vec3 dim; out float sd;
void main(){
  float g=clamp(rise*1.6-fract(seed*7.3)*0.6,0.,1.); g=1.-pow(1.-g,3.);
  vec3 s=size; s.y*=mix(0.55,1.0,g);
  wp=centre+pos*s; n=nrm; local=pos*s; dim=s; sd=seed;
  gl_Position=mvp*vec4(wp,1.);
}
"""
BOX_FS = """
#version 410
in vec3 wp; in vec3 n; in vec3 local; in vec3 dim; in float sd; out vec4 o;
""" + FOG + NOISE_GLSL + """
void main(){
  vec3 c=vec3(0.010,0.015,0.028)*(0.7+0.6*max(dot(n,normalize(vec3(-0.5,0.3,-0.6))),0.));
  c+=vec3(0.10,0.045,0.015)*exp(-wp.y*0.5);                        // street glow
  vec3 v=normalize(wp-cam_pos);
  c+=fogcol(reflect(v,n))*0.35*pow(1.-abs(dot(v,n)),2.);              // glass
  if(abs(n.y)<0.5){
    float u=abs(n.x)>0.5?local.z:local.x, w=abs(n.x)>0.5?dim.z:dim.x;
    vec2 cell=vec2((u+w*0.5)/0.34, local.y/0.46);
    vec2 id=floor(cell), f=fract(cell);
    vec2 aa=fwidth(cell)*0.8;
    float win=(smoothstep(0.18-aa.x,0.18+aa.x,f.x)-smoothstep(0.82-aa.x,0.82+aa.x,f.x))
             *(smoothstep(0.28-aa.y,0.28+aa.y,f.y)-smoothstep(0.78-aa.y,0.78+aa.y,f.y));
    float h=hash(vec3(id,sd*97.+n.x*3.+n.z*11.));
    float floorlit=hash(vec3(id.y*0.37,sd*31.,2.));
    float on=step(0.74-0.22*step(0.82,floorlit),h);
    on*=step(0.015,fract(h*19.+time*0.02));
    vec3 wc=mix(vec3(1.0,0.60,0.26),vec3(0.55,0.75,1.0),step(0.78,fract(sd*13.7)));
    float far=clamp(max(aa.x,aa.y)*1.6,0.,1.);
    c+=wc*mix(win*on*(0.35+1.1*fract(h*7.)), 0.075, far);
    // crown light
    float crown=step(0.86,fract(sd*5.3))*smoothstep(0.14,0.0,abs(local.y-dim.y+0.16));
    c+=mix(vec3(1.0,0.5,0.15),vec3(0.2,0.55,1.0),step(0.5,fract(sd*9.)))*crown*2.2;
    float edge=step(0.93,fract(sd*3.1))*smoothstep(0.07,0.02,w*0.5-abs(u));
    c+=vec3(0.25,0.55,1.0)*edge*1.3;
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
    c=fogcol(r)*1.3+vec3(0.003,0.008,0.016);
    float streak=noise(vec3(wp.x*0.9+(a-0.5)*2.,0.,wp.z*0.06));
    float glit=smoothstep(0.55,0.9,b)*smoothstep(0.55,0.85,streak);
    c+=vec3(1.0,0.5,0.16)*glit*0.9*smoothstep(1.0,6.5,river);
    c+=vec3(1.0,0.55,0.2)*smoothstep(0.16,0.0,abs(river-6.85))*1.4;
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
  gl_PointSize=clamp(size*900.0/max(p.w,0.5),1.0,40.0);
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


def cube():
    out = []
    for axis in range(3):
        for s in (-1, 1):
            if axis == 1 and s < 0:
                continue
            n = np.zeros(3); n[axis] = s
            u = np.zeros(3); u[(axis + 1) % 3] = 1
            v = np.cross(n, u)
            q = [n * 0.5 + u * a * 0.5 + v * b * 0.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1))]
            for p in q:
                p = p.copy(); p[1] += 0.5
                out.append((*p, *n))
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


class CityScene:
    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        rng = np.random.default_rng(11)
        rows = []
        for gx in range(-30, 31):
            for gz in range(-62, 12):
                cx, cz = gx * 6.0 + 3, gz * 6.0 + 3
                if abs(cx - riverx(cz)) < 10:
                    continue
                core = np.exp(-(((cx + 8) / 45) ** 2 + ((cz + 150) / 90) ** 2))
                for dx in (-1.25, 1.25):
                    for dz in (-1.25, 1.25):
                        if rng.random() < 0.18:
                            continue
                        h = rng.uniform(0.6, 2.6) + core * rng.uniform(0, 1) ** 1.6 * 24
                        if rng.random() < 0.012:
                            h *= 1.8
                        if abs(cx) < 22 and cz > -40:
                            h = min(h, 5.5)     # keep the flight path clear
                        w = rng.uniform(1.2, 2.1)
                        rows.append((cx + dx, 0, cz + dz, w, h, rng.uniform(1.2, 2.1), rng.random()))
                        if h > 11:              # stepped tower top and spire
                            rows.append((cx + dx, h, cz + dz, w * 0.62, h * 0.22, w * 0.62, rng.random()))
                            rows.append((cx + dx, h * 1.22, cz + dz, 0.09, h * 0.2, 0.09, rng.random()))
        # central world-parliament tower
        for y, w, h in ((0, 9, 14), (14, 6.5, 12), (26, 4.4, 10), (36, 2.4, 8), (44, 0.25, 9)):
            rows.append((-9, y, -165, w, h, w, 0.87 + y * 0.0001))
        inst = np.array(rows, "f4")
        self.tops = inst[(inst[:, 3] < 0.1) | ((inst[:, 4] > 17) & (inst[:, 3] < 3))]
        self.box = r.program(BOX_VS, BOX_FS)
        cb = cube()
        self.ncube = len(cb)
        self.boxes = (ctx.vertex_array(self.box, [(ctx.buffer(cb.tobytes()), "3f 3f", "pos", "nrm"),
                                                  (ctx.buffer(inst.tobytes()), "3f 3f 1f/i", "centre", "size", "seed")]), len(inst))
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

        self.eye = Track([(0, (4, 30, 46)), (2.2, (2, 17, 6)), (4.4, (1, 10.5, -34)), (6.5, (-1, 13, -68))])
        self.look = Track([(0, (-4, 7, -60)), (2.2, (-5, 10, -90)), (4.4, (-7, 17, -130)), (6.5, (-9, 27, -165))])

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
        T = self.tops                              # blinking aviation beacons
        blink = (np.sin(t * 4 + T[:, 6] * 60) > 0.6).astype(float)
        parts.append(np.column_stack([T[:, 0], T[:, 1] + T[:, 4], T[:, 2], np.tile((1.0, 0.1, 0.05), (len(T), 1)),
                                      blink * 2.2, np.full(len(T), 0.3)]))
        return np.concatenate(parts).astype("f4")

    def render(self, t):
        """t is local scene time in seconds."""
        r, ctx = self.r, self.r.ctx
        eye = np.array(self.eye(t), float)
        look = np.array(self.look(t), float)
        fov = np.radians(56 - 8 * ease(t, 0, 6))
        roll = 0.07 * (1 - ease(t, 0, 3.5))
        mvp, rt, up, f = perspective(eye, look, roll, fov, r.w / r.h)

        def put(prog, **kw):
            for k, v in kw.items():
                if k in prog:
                    prog[k].value = v

        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        r.scene_fbo.depth_mask = True
        r.scene_fbo.clear(depth=1.0)
        put(self.sky, cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f), tanf=float(np.tan(fov / 2)),
            aspect=r.w / r.h, cam_pos=tuple(eye), time=t)
        r.fullscreen(self.sky)
        ctx.enable(moderngl.DEPTH_TEST)
        for prog in (self.box, self.ground):
            prog["mvp"].write(mvp.tobytes())
            put(prog, cam_pos=tuple(eye), time=t)
        self.gvao.render(moderngl.TRIANGLE_STRIP)
        put(self.box, rise=ease(t, 0.0, 2.6))
        self.boxes[0].render(moderngl.TRIANGLES, vertices=self.ncube, instances=self.boxes[1])

        data = self.sprites(t)
        self.sbuf.write(data.tobytes())
        ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        ctx.blend_func = moderngl.ONE, moderngl.ONE
        r.scene_fbo.depth_mask = False
        self.sprite["mvp"].write(mvp.tobytes())
        put(self.sprite, cam_pos=tuple(eye))
        self.svao.render(moderngl.POINTS, vertices=len(data))
        r.scene_fbo.depth_mask = True
        return 0.0
