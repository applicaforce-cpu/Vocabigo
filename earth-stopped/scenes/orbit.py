"""Scene: orbit diagram. A non-rotating Earth circles the Sun; a marked city faces the same stars all year.

params: year [a, b] in orbits, elev (camera elevation, degrees), dist, galaxy (0..1, pull-out).
"""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL
from engine.stage import camera
from scenes.globe import val

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform vec3 cam_pos, cam_r, cam_u, cam_f, epos; uniform float tanf, aspect, time, galaxy;
uniform sampler2D day;
""" + NOISE_GLSL + """
const float PI=3.14159265;
float sphere(vec3 ro, vec3 rd, vec3 c, float R){ vec3 oc=ro-c; float b=dot(oc,rd), q=b*b-dot(oc,oc)+R*R; return q>0.? -b-sqrt(q) : -1.; }
void main(){
  vec2 p=(uv*2.-1.)*vec2(aspect,1.)*tanf;
  vec3 rd=normalize(cam_f+p.x*cam_r+p.y*cam_u);
  vec3 col=vec3(0.001,0.002,0.008);
  for(int i=0;i<2;i++){ float s=150.+float(i)*170.; vec3 q=rd*s, c=floor(q); float h=hash(c+float(i)*5.);
    if(h>0.986) col+=vec3(0.8,0.86,1.)*smoothstep(0.24,0.,length(fract(q)-0.5))*(h-0.986)*55.; }
  if(galaxy>0.){                                         // the band of the Milky Way
    vec3 gn=normalize(vec3(0.3,0.8,0.5)); float d=dot(rd,gn);
    float band=exp(-d*d*22.), dust=fbm(rd*9.+3.);
    col+=galaxy*(vec3(0.10,0.09,0.13)*band*(0.3+1.4*fbm(rd*4.))*smoothstep(0.75,0.35,dust)+vec3(0.5,0.55,0.8)*band*smoothstep(0.78,0.9,noise(rd*260.))*0.5);
  }
  float ts=sphere(cam_pos,rd,vec3(0.),0.95), te=sphere(cam_pos,rd,epos,0.62);
  float closest=length(cross(cam_pos,rd));
  if(dot(-cam_pos,rd)>0.) col+=vec3(1.0,0.55,0.18)*(exp(-max(closest-0.95,0.)*3.2)*0.55+exp(-max(closest-0.95,0.)*0.7)*0.10);
  if(ts>0. && (te<0.||ts<te)){
    vec3 n=normalize(cam_pos+rd*ts); float g=fbm(n*9.+time*0.12);
    col=mix(vec3(2.6,0.85,0.12),vec3(4.5,3.0,1.3),smoothstep(0.35,0.75,g))*(0.55+0.45*dot(n,-rd));
  } else if(te>0.){
    vec3 n=normalize(cam_pos+rd*te-epos);
    vec2 st=vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI);
    vec3 dm=textureLod(day,st,3.).rgb; float sd=dot(n,normalize(-epos));
    col=pow(dm,vec3(1.4))*max(sd,0.)*2.3+pow(dm,vec3(1.3))*vec3(0.02,0.035,0.075)+vec3(0.08,0.25,0.75)*pow(1.-max(dot(n,-rd),0.),2.5)*(0.25+max(sd,0.));
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        from engine.stage import Stage
        from scenes.globe import HI
        self.r, self.stage = r, Stage(r)
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.day = r.image_texture(HI / "day_8k.jpg")

    def render(self, t, p, dur):
        r = self.r
        u = min(max(t / dur, 0), 1)
        g = lambda n, d: val(p, n, u, d)
        el, dist, az = np.radians(g("elev", 38)), g("dist", 17), np.radians(g("az", 0))
        eye = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]) * dist
        ang = g("year", 0) * 2 * np.pi
        epos = np.array([np.sin(ang), 0, np.cos(ang)]) * 5.4
        fwd = -eye / dist
        right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        fov = 42
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        pr = self.prog
        for k, v in dict(cam_pos=tuple(eye), cam_r=tuple(right), cam_u=tuple(up), cam_f=tuple(fwd), epos=tuple(epos),
                         tanf=float(np.tan(np.radians(fov) / 2)), aspect=r.w / r.h, time=t, galaxy=g("galaxy", 0)).items():
            if k in pr:
                pr[k].value = v
        self.day.use(0)
        pr["day"] = 0
        r.fullscreen(pr)
        r.ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        r.ctx.blend_func = moderngl.ONE, moderngl.ONE
        cam = camera(eye, (0, 0, 0), fov, r.w / r.h)
        a = np.linspace(0, 2 * np.pi, 361)
        ring = np.stack([np.sin(a) * 5.4, np.zeros_like(a), np.cos(a) * 5.4], 1)
        col = np.tile([0.25, 0.4, 0.8, 0.55], (360, 1))
        col[np.arange(360) > (ang % (2 * np.pi)) / (2 * np.pi) * 360, 3] = 0.22
        self.stage.lines(cam, ring[:-1], ring[1:], col, 3.0)
        # the city: one fixed direction on a non-rotating globe (it never turns to follow the Sun)
        d = np.array([0.55, 0.45, 0.70]); d /= np.linalg.norm(d)
        base, tip = epos + d * 0.63, epos + d * 1.25
        lit = np.dot(d, -epos / np.linalg.norm(epos)) > 0
        c = [2.2, 1.3, 0.3, 1.0] if lit else [0.3, 0.7, 2.0, 1.0]
        self.stage.lines(cam, np.array([base]), np.array([tip]), np.array([c]), 5.0)
        self.stage.points(cam, np.array([tip]), np.array([c]), 0.30, hard=0.6, maxsize=50)
        ax = np.array([[0, -1.05, 0], [0, 1.05, 0]]) + epos
        self.stage.lines(cam, ax[:1], ax[1:], np.array([[0.8, 0.85, 1.0, 0.5]]), 2.0)
        return 0.0
