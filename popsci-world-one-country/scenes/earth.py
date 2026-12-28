"""Scene: night-side Earth from space, camera approach, borders igniting and breaking apart."""
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS, NOISE_GLSL, ease
from engine.stage import keys

ORIGIN = (29.0, 41.0)  # lon, lat where the border wave starts

PLANET_FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D night, marble, water;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, sun;
uniform float tanf, aspect, time, unity, cloud_boost;
""" + NOISE_GLSL + """
const float PI=3.14159265;
vec3 stars(vec3 d){
  vec3 col=vec3(0.);
  for(int i=0;i<3;i++){
    float s=140.+float(i)*130.; vec3 p=d*s, c=floor(p);
    float h=hash(c+float(i)*7.);
    if(h>0.985){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5;
      float r=length(fract(p)-0.5-j*0.5);
      float tw=0.8+0.2*sin(time*2.+h*900.);
      col+=vec3(0.8,0.86,1.0)*smoothstep(0.22,0.0,r)*(h-0.985)*70.*tw/(1.+float(i)); }
  }
  float neb=fbm(d*2.5); col+=vec3(0.010,0.016,0.035)*neb*neb*2.;
  return col;
}
float lod_base;   // explicit mip level: screen derivatives are undefined at the limb
vec4 tex(sampler2D s, vec2 t){
  return textureLod(s,t,max(0.,lod_base+log2(float(textureSize(s,0).x))));
}
float clouds(vec3 n){
  float a=time*0.008; n.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*n.xz;
  vec3 w=vec3(fbm(n*3.+time*0.015),fbm(n*3.+5.),fbm(n*3.+9.));
  float c=fbm(n*4.5+w*2.2);
  c+=0.25*(fbm(n*19.+w*4.)-0.5);
  return smoothstep(0.50,0.78,c);
}
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  float b=dot(cam_pos,rd), c=dot(cam_pos,cam_pos)-1.0, disc=b*b-c;
  float closest=length(cam_pos-rd*b);
  vec3 col;
  if(disc>0. && b<0.){
    float t=-b-sqrt(disc); vec3 n=normalize(cam_pos+rd*t);
    vec2 st=vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI);
    lod_base=log2(2.*tanf/1080.*t/max(dot(n,-rd),0.25)/(2.*PI));
    vec3 nt=tex(night,st).rgb, dm=tex(marble,st).rgb; float w=tex(water,st).r;
    float land=1.-w;
    float sd=dot(n,sun);
    float day=smoothstep(-0.08,0.35,sd);
    // night side: moonlit terrain plus city lights
    vec3 base=pow(dm,vec3(1.6))*vec3(0.13,0.19,0.34)*(0.35+0.65*land)+vec3(0.0022,0.0050,0.014);
    float lum=max(nt.r-nt.b*0.55-0.045,0.);
    vec3 lights=vec3(1.0,0.52,0.17)*pow(lum,1.25)*4.2;
    lights*=0.92+0.16*noise(n*420.+vec3(time*3.));
    col=base+lights*(1.-day);
    float close=smoothstep(0.9,0.25,length(cam_pos)-1.);
    float grain=smoothstep(0.62,0.90,noise(n*1400.))*(0.4+1.6*noise(n*310.));
    col+=vec3(1.0,0.55,0.18)*grain*smoothstep(0.02,0.25,lum)*close*1.4*(1.-day);
    col*=1.+close*0.30*(fbm(n*260.)-0.5);
    col+=vec3(0.55,0.20,0.04)*unity*land*(0.020+0.02*noise(n*60.-time));
    col+=pow(dm,vec3(1.3))*vec3(1.1,0.98,0.9)*day*max(sd,0.)*1.5;
    vec3 rf=reflect(rd,n); col+=vec3(1.0,0.55,0.25)*w*pow(max(dot(rf,sun),0.),140.)*0.45*smoothstep(-0.1,0.2,sd);
    // drifting cloud layer with soft shadow and parallax
    vec3 cn=normalize(cam_pos+rd*(-b-sqrt(max(b*b-(dot(cam_pos,cam_pos)-1.012*1.012),0.))));
    float cl=clouds(cn), sh=clouds(normalize(n+sun*0.008));
    col*=1.-0.45*sh;
    vec3 cloudcol=vec3(0.010,0.016,0.032)+vec3(1.0,0.93,0.86)*max(sd+0.05,0.)*1.3+lights*0.10;
    col=mix(col,cloudcol,cl*0.62*(1.+cloud_boost));
    float fres=pow(1.-max(dot(n,-rd),0.),3.0);
    vec3 atm=mix(vec3(0.05,0.17,0.55),vec3(1.3,0.45,0.14),smoothstep(0.35,0.0,abs(sd))*0.8);
    col+=atm*fres*(0.85+0.9*day);
  } else {
    col=stars(rd);
    float h=max(closest-1.0,0.);
    if(b<0.){
      vec3 n=normalize(cam_pos-rd*b); float sd=dot(n,sun);
      vec3 atm=mix(vec3(0.04,0.15,0.55),vec3(1.5,0.5,0.14),smoothstep(0.45,0.0,abs(sd))*0.8);
      float g=exp(-h*55.)*0.75+exp(-h*11.)*0.16;
      col+=atm*g*(1.1+1.0*smoothstep(-0.3,0.4,sd));
    }
    float sg=max(dot(rd,sun),0.);
    col+=vec3(1.0,0.62,0.3)*(pow(sg,900.)*3.+pow(sg,40.)*0.12);
  }
  o=vec4(col,1.);
}
"""

# thick anti-aliased lines: each segment is an instanced quad
LINE_VS = """
#version 410
in vec2 corner;            // x: 0..1 along, y: -1..1 across
in vec3 a, b; in float seed; in float wave;
uniform vec3 cam_pos, cam_r, cam_u, cam_f;
uniform float tanf, aspect, width, reveal, dissolve, radius, time, limb;
uniform vec2 res;
out float side; out float vis; out float hot;
vec4 proj(vec3 p){ vec3 q=p-cam_pos; float z=dot(q,cam_f);
  return vec4(dot(q,cam_r)/(tanf*aspect), dot(q,cam_u)/tanf, 0.0, z); }
void main(){
  float d=clamp((dissolve-wave)*2.2-seed*0.25,0.,1.);          // 0 intact .. 1 gone
  float r=clamp((reveal-wave)*4.0,0.,1.);
  vec3 m=normalize(a+b);
  vec3 jitter=normalize(vec3(fract(seed*13.1)-.5,fract(seed*71.7)-.5,fract(seed*37.3)-.5));
  vec3 off=(m*0.055+jitter*0.03)*d*d;
  vec3 pa=a*radius+off, pb=mix(a,b,(1.-d*0.8)*r)*radius+off;
  vec4 A=proj(pa), B=proj(pb);
  vec2 sa=A.xy/A.w*res*0.5, sb=B.xy/B.w*res*0.5;
  vec2 dir=sb-sa; dir=length(dir)>1e-4?normalize(dir):vec2(1,0);
  vec2 nrm=vec2(-dir.y,dir.x);
  vec4 P=mix(A,B,corner.x);
  P.xy+=(nrm*corner.y*width + dir*(corner.x*2.-1.)*width*0.35)/(res*0.5)*P.w;
  gl_Position=P;
  side=corner.y;
  float facing=dot(m,normalize(cam_pos-m));
  vis=smoothstep(0.0,0.22,facing)*mix(1.0,0.12+0.88*smoothstep(0.05,0.60,facing),limb)*r*(1.-d*d)*step(0.05,A.w);
  float front=exp(-pow((reveal-wave)*14.,2.))+exp(-pow((dissolve-wave-0.08)*9.,2.))*step(0.001,dissolve);
  hot=front;
}
"""
LINE_FS = """
#version 410
in float side; in float vis; in float hot; out vec4 o;
uniform vec3 color; uniform float gain;
void main(){
  float a=exp(-side*side*4.5);
  o=vec4((color*gain+vec3(1.0,0.75,0.45)*hot*1.6)*a*vis,1.);
}
"""

POINT_VS = """
#version 410
in vec3 a; in float size; in float seed; in float wave;
uniform vec3 cam_pos, cam_r, cam_u, cam_f;
uniform float tanf, aspect, dissolve, time, mode, amount, pscale;
out float vis; out float hot;
void main(){
  vec3 m=normalize(a); vec3 p=a; vis=1.; hot=0.; float s=size;
  if(mode>0.5){          // debris from broken borders
    float d=clamp((dissolve-wave)*1.3-seed*0.2,0.,1.);
    vec3 j=vec3(fract(seed*13.1),fract(seed*71.7),fract(seed*37.3))-.5;
    vec3 tang=normalize(cross(m,j));
    p=m*(1.004+d*(0.02+0.09*seed))+tang*d*(0.025+0.03*fract(seed*5.))+j*d*0.03;
    vis=step(0.001,d)*(1.-d)*(1.-d)*2.2;
    hot=1.-d;
  } else {               // population centres sparkling
    vis=amount*(0.65+0.35*sin(time*3.+seed*80.));
  }
  vec3 q=p-cam_pos; float z=dot(q,cam_f);
  gl_Position=vec4(dot(q,cam_r)/(tanf*aspect), dot(q,cam_u)/tanf, 0.0, z);
  vis*=smoothstep(0.0,0.2,dot(m,normalize(cam_pos-m)))*step(0.05,z);
  gl_PointSize=max(1.0,s*pscale*clamp(1.6/z,0.6,3.0));
}
"""
POINT_FS = """
#version 410
in float vis; in float hot; out vec4 o; uniform vec3 color;
void main(){
  vec2 q=gl_PointCoord*2.-1.; float a=exp(-dot(q,q)*3.5);
  o=vec4(mix(color,vec3(1.0,0.85,0.6),hot*0.6)*a*vis,1.);
}
"""


def xyz(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1).astype("f4")


class Scene:
    def __init__(self, r):
        self.r = r
        ctx = r.ctx
        self.planet = r.program(FULLSCREEN_VS, PLANET_FS)
        hi = ROOT / "assets/earth/hires"
        pick = lambda big, small: hi / big if (hi / big).exists() else ROOT / "assets/earth" / small
        self.night = r.image_texture(pick("BlackMarble_2016_3km.jpg", "earth-night.jpg"))
        self.marble = r.image_texture(pick("day_16k.jpg", "earth-blue-marble.jpg"))
        self.water = r.image_texture(pick("water_16k.png", "earth-water.png"))
        self.line = r.program(LINE_VS, LINE_FS)
        self.point = r.program(POINT_VS, POINT_FS)
        corner = ctx.buffer(np.array([0, -1, 1, -1, 0, 1, 1, 1], "f4").tobytes())
        rng = np.random.default_rng(7)
        origin = xyz(*ORIGIN)

        def wave_of(p):
            return (np.arccos(np.clip(p @ origin, -1, 1)) / np.pi).astype("f4")

        def segments(name, max_len):
            z = np.load(ROOT / f"assets/geo/{name}.npz")
            A, B, start = [], [], 0
            allpts = z["pts"]
            for n in z["lens"]:
                pts = allpts[start:start + n]
                start += n
                keep = [0]
                for i in range(1, n):            # thin out dense vertices
                    if np.abs(pts[i] - pts[keep[-1]]).sum() > max_len or i == n - 1:
                        keep.append(i)
                v = xyz(pts[keep, 0], pts[keep, 1])
                A.append(v[:-1]); B.append(v[1:])
            A, B = np.concatenate(A), np.concatenate(B)
            data = np.column_stack([A, B, rng.random(len(A)), wave_of(A)]).astype("f4")
            vbo = ctx.buffer(data.tobytes())
            vao = ctx.vertex_array(self.line, [(corner, "2f", "corner"), (vbo, "3f 3f 1f 1f/i", "a", "b", "seed", "wave")])
            return vao, len(A), A, B

        self.coast = segments("coast", 0.18)
        self.border = segments("borders", 0.10)

        _, _, A, B = self.border
        pick = rng.integers(0, len(A), 26000)
        u = rng.random((len(pick), 1))
        P = A[pick] * (1 - u) + B[pick] * u
        data = np.column_stack([P, rng.uniform(1.5, 4.2, len(P)), rng.random(len(P)), wave_of(P)]).astype("f4")
        self.debris = (ctx.vertex_array(self.point, [(ctx.buffer(data.tobytes()), "3f 1f 1f 1f", "a", "size", "seed", "wave")]), len(P))

        c = np.load(ROOT / "assets/geo/cities.npz")["c"]
        P = xyz(c[:, 0], c[:, 1]) * 1.002
        self.city_xyz = P[np.argsort(-c[:, 2])][:700]
        size = 1.0 + 5.0 * np.sqrt(c[:, 2] / c[:, 2].max())
        data = np.column_stack([P, size, rng.random(len(P)), wave_of(P)]).astype("f4")
        self.cities = (ctx.vertex_array(self.point, [(ctx.buffer(data.tobytes()), "3f 1f 1f 1f", "a", "size", "seed", "wave")]), len(P))

        def arcs():
            hubs = [(29, 41), (-74, 40.7), (139.7, 35.7), (77.2, 28.6), (3.4, 6.5), (-46.6, -23.5), (116.4, 39.9),
                    (-0.1, 51.5), (55.3, 25.2), (31.2, 30), (37.6, 55.7), (103.8, 1.35), (28, -26.2), (-99, 19.4)]
            pairs = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 12), (7, 1), (7, 9), (8, 11), (8, 4), (5, 4), (13, 7),
                     (10, 6), (3, 11), (9, 12), (1, 5), (6, 2), (0, 8), (0, 10)]
            A, B, S, W = [], [], [], []
            for k, (i, j) in enumerate(pairs):
                p, q = xyz(*hubs[i]), xyz(*hubs[j])
                om = np.arccos(np.clip(p @ q, -1, 1))
                s = np.linspace(0, 1, 121)[:, None]
                v = (np.sin((1 - s) * om) * p + np.sin(s * om) * q) / np.sin(om)
                v = (v * (1 + 0.16 * om / np.pi * 2 * np.sin(np.pi * s))).astype("f4")
                A.append(v[:-1]); B.append(v[1:])
                S.append(np.full(120, rng.random()))
                W.append(k / len(pairs) * 0.55 + s[:-1, 0] * 0.45)
            data = np.column_stack([np.concatenate(A), np.concatenate(B), np.concatenate(S), np.concatenate(W)]).astype("f4")
            vbo = ctx.buffer(data.tobytes())
            vao = ctx.vertex_array(self.line, [(corner, "2f", "corner"), (vbo, "3f 3f 1f 1f/i", "a", "b", "seed", "wave")])
            return vao, len(data), data

        self.arcs = arcs()
        d = self.arcs[2]
        self.pulse_a = d[:, :3].reshape(-1, 120, 3)
        self.pulse_vbo = ctx.buffer(reserve=len(self.pulse_a) * 8 * 24)
        self.pulse_vao = ctx.vertex_array(self.point, [(self.pulse_vbo, "3f 1f 1f 1f", "a", "size", "seed", "wave")])

    def camera(self, u, p):
        """p["cam"] rows: [u, lat, lon, altitude, aim-up, roll]; altitude is in Earth radii."""
        table = np.array(p["cam"], float)
        table[:, 3] = np.log(table[:, 3])
        lat, lon, alt, tilt, roll = keys(table, u)
        pos = xyz(float(lon), float(lat)) * (1 + float(np.exp(alt)))
        up = np.array([0, 1, 0], "f4")
        f = -pos / np.linalg.norm(pos)
        rt = np.cross(f, up); rt /= np.linalg.norm(rt)
        uu = np.cross(rt, f)
        f = uu * float(tilt) * 2.0 - pos; f /= np.linalg.norm(f)
        rt = np.cross(f, up); rt /= np.linalg.norm(rt)
        uu = np.cross(rt, f)
        a = float(roll)
        rt, uu = rt * np.cos(a) + uu * np.sin(a), uu * np.cos(a) - rt * np.sin(a)
        return pos.astype("f4"), rt.astype("f4"), uu.astype("f4"), f.astype("f4"), float(lon)

    def render(self, t, p, dur):
        r, ctx = self.r, self.r.ctx
        u = t / dur
        pos, rt, up, f, lon = self.camera(u, p)
        tanf = float(np.tan(np.radians(38) / 2))
        cam = dict(cam_pos=tuple(pos), cam_r=tuple(rt), cam_u=tuple(up), cam_f=tuple(f), tanf=tanf, aspect=r.w / r.h)

        def ramp(name, default=0.0):
            v = p.get(name)
            return default if v is None else ease(u, v[0], v[1])

        def put(prog, **kw):
            for k, v in kw.items():
                if k in prog:
                    prog[k].value = v

        mode = p.get("borders", "none")          # none | static | ignite | dissolve | gone
        dissolve = ramp("dissolve_at") * 1.25 if mode == "dissolve" else 0.0
        unity = ramp("unity_at", p.get("unity", 0.0))
        sun = xyz(lon + p.get("sun", -112.0) + 6 * u, 12)
        r.scene_fbo.use()
        ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        put(self.planet, **cam, sun=tuple(sun), time=t, unity=unity, cloud_boost=ramp("cloud_at") * 0.6)
        self.night.use(0); self.marble.use(1); self.water.use(2)
        put(self.planet, night=0, marble=1, water=2)
        r.fullscreen(self.planet)

        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.ONE, moderngl.ONE
        fade_near = 1 - ramp("cloud_at")
        put(self.line, **cam, res=(float(r.w), float(r.h)), time=t)

        coast_on = ramp("coast_at", 1.0) * p.get("coast", 1.0)
        put(self.line, limb=1.0, color=(1.0, 0.36, 0.07), gain=(0.30 + 0.6 * unity) * fade_near * coast_on,
            width=1.6 + 0.9 * unity, reveal=1.3, dissolve=0.0, radius=1.0015)
        self.coast[0].render(moderngl.TRIANGLE_STRIP, instances=self.coast[1])
        if mode in ("static", "ignite", "dissolve"):
            put(self.line, color=(1.0, 0.62, 0.30), gain=0.95 * fade_near, width=1.9,
                reveal=ramp("ignite_at") * 1.2 if mode == "ignite" else 1.3, dissolve=dissolve, radius=1.0025)
            self.border[0].render(moderngl.TRIANGLE_STRIP, instances=self.border[1])

        arc_reveal = ramp("arcs_at") * 1.05
        if arc_reveal > 0:
            put(self.line, limb=0.0, color=(0.16, 0.42, 1.0), gain=0.85 * fade_near, width=1.7,
                reveal=arc_reveal, dissolve=0.0, radius=1.0)
            self.arcs[0].render(moderngl.TRIANGLE_STRIP, instances=self.arcs[1])

        ctx.enable(moderngl.PROGRAM_POINT_SIZE)
        put(self.point, **cam, time=t, dissolve=dissolve, pscale=1.0)
        put(self.point, mode=0.0, amount=(p.get("heat", 0.3) + 0.45 * unity) * fade_near, color=(1.0, 0.55, 0.18))
        self.cities[0].render(moderngl.POINTS, vertices=self.cities[1])
        if dissolve > 0:
            put(self.point, mode=1.0, color=(1.0, 0.42, 0.10))
            self.debris[0].render(moderngl.POINTS, vertices=self.debris[1])
        if arc_reveal > 0:
            rows = []
            for k, path in enumerate(self.pulse_a):
                born = k / len(self.pulse_a) * 0.55
                if arc_reveal < born + 0.45:
                    continue
                head = ((t * 0.45 + k * 0.137) % 1.0) * 119
                for j in range(8):
                    i = max(int(head) - j * 2, 0)
                    rows.append((*path[i], 9.0 - j, 0.3, 0.0))
            if rows:
                self.pulse_vbo.write(np.array(rows, "f4").tobytes())
                put(self.point, mode=0.0, amount=1.3 * fade_near, color=(0.45, 0.7, 1.0))
                self.pulse_vao.render(moderngl.POINTS, vertices=len(rows))

        if p.get("flares"):                      # unrest breaking out inside a single state
            rows, rng = [], np.random.default_rng(12)
            picks = self.city_xyz[rng.choice(len(self.city_xyz), 46, replace=False)]
            for k, c in enumerate(picks):
                born = 0.08 + 0.8 * k / len(picks)
                if u > born:
                    age = (u - born) * dur
                    ring = (age * 0.8) % 1.0
                    rows.append((*c, 17.0, 0.3, 0.0))
                    rows.append((*c, 24.0 + 80 * ring, 0.3, 0.0))
            if rows:
                arr = np.array(rows, "f4")
                self.pulse_vbo.write(arr[::2].tobytes())
                put(self.point, mode=0.0, amount=3.2, color=(1.0, 0.07, 0.02))
                self.pulse_vao.render(moderngl.POINTS, vertices=len(arr[::2]))
                self.pulse_vbo.write(arr[1::2].tobytes())
                put(self.point, amount=0.55)
                self.pulse_vao.render(moderngl.POINTS, vertices=len(arr[1::2]))
        return 0.0
