"""Scene: relief map in perspective; the ocean redistributes as the rotational bulge is removed.

params: flood [0..1], tilt, zoom, panx, pany (numbers or [u, v] keys).
"""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL
from scenes.globe import Scene as Globe, val

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D day, elev;
uniform float flood, sealevel, tilt, zoom, aspect, time; uniform vec2 pan;
""" + NOISE_GLSL + """
const float PI=3.14159265, D=21385.0;
void main(){
  vec2 q=(uv*2.-1.)*vec2(aspect,1.);
  vec3 ro=vec3(pan.x, pan.y-sin(tilt)*3.0/zoom, cos(tilt)*3.0/zoom);
  vec3 f=normalize(vec3(0., sin(tilt), -cos(tilt)));
  vec3 r=vec3(1.,0.,0.), u=cross(r,f);
  vec3 rd=normalize(f+(q.x*r+q.y*u)*0.36);
  vec3 col=vec3(0.002,0.004,0.012)+vec3(0.01,0.02,0.05)*(1.-length(q)*0.4);
  float t=-ro.z/rd.z;
  vec2 P=(ro+rd*t).xy;
  if(t>0. && abs(P.x)<PI*0.62 && abs(P.y)<PI*0.31){
    vec2 st=vec2(P.x/(PI*1.24)+0.5, 0.5-P.y/(PI*0.62));
    float lat=(0.5-st.y)*PI, c=cos(lat);
    float raw=texture(elev,st).r, h=raw+flood*D*c*c-sealevel;
    float e=1./float(textureSize(elev,0).x);
    float sh=clamp(0.5+(texture(elev,st+vec2(-e,-e)).r-texture(elev,st+vec2(e,e)).r)*0.00028,0.,1.3);
    vec3 dm=texture(day,st).rgb;
    vec3 ground=dm;
    if(raw<0.){ vec3 bed=mix(vec3(0.22,0.16,0.11), vec3(0.50,0.40,0.27), smoothstep(-5500.,-200.,raw)+0.3*(fbm(vec3(st*180.,1.))-0.5));
      ground=mix(dm,bed,smoothstep(5.,-60.,raw)); }
    ground=pow(ground,vec3(1.35))*(0.45+1.25*sh);
    ground*=1.-0.34*smoothstep(0.55,0.95,dot(ground,vec3(0.3,0.55,0.15)));
    float water=flood<0.001 ? smoothstep(20.,-20.,raw) : smoothstep(30.,-30.,h);
    float depth=flood<0.001 ? -raw : -h;
    vec3 sea=mix(vec3(0.02,0.17,0.25), vec3(0.004,0.022,0.085), smoothstep(0.,6000.,depth));
    sea+=0.006*noise(vec3(st*vec2(900.,450.),time*0.6));
    col=mix(ground,sea,water);
    float coast=exp(-abs(flood<0.001?raw:h)/130.);
    col+=vec3(0.25,0.75,0.95)*coast*0.28;
    if(flood>0.001 && raw<0. && water<0.5) col+=vec3(0.30,0.14,0.02)*0.18;       // newly emerged ground
    if(flood>0.001 && raw>0. && water>0.5) col+=vec3(0.02,0.12,0.22)*0.35;       // drowned land
    vec2 g=abs(fract(vec2(P.x/(PI*1.24)*12.,(0.5-st.y)*6.)+0.5)-0.5);
    col+=vec3(0.10,0.16,0.3)*smoothstep(0.006,0.,min(g.x,g.y))*0.35;
    col+=vec3(1.0,0.6,0.2)*smoothstep(0.0045,0.,abs(P.y))*0.45;                   // equator
    col*=1.-0.6*smoothstep(0.85,1.0,abs(P.x)/(PI*0.62));
  }
  o=vec4(col,1.);
}
"""


class Scene:
    def __init__(self, r):
        self.r = r
        g = Globe(r)
        self.day, self.elev, self.sea = g.day, g.elev, g.sea
        self.prog = r.program(FULLSCREEN_VS, FS)

    def render(self, t, p, dur):
        r = self.r
        u = min(max(t / dur, 0), 1)
        g = lambda n, d: val(p, n, u, d)
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        flood = g("flood", 0)
        pr = self.prog
        for k, v in dict(flood=flood, sealevel=float(np.interp(flood, self.sea[:, 0], self.sea[:, 1])),
                         tilt=np.radians(g("tilt", 30)), zoom=g("zoom", 1.0), aspect=r.w / r.h, time=t,
                         pan=(g("panx", 0), g("pany", 0))).items():
            if k in pr:
                pr[k].value = v
        self.day.use(0)
        self.elev.use(1)
        pr["day"], pr["elev"] = 0, 1
        r.fullscreen(pr)
        return 0.0
