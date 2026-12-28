"""Scene: the view from the ground on a non-rotating Earth. The Sun rises in the west, once a year.

params: day [u, phase] where phase 0 = sunrise (west), 0.25 = noon, 0.5 = sunset (east), 0.75 = midnight.
The camera looks south: west is on the right.
"""
import numpy as np
import moderngl
from engine.core import FULLSCREEN_VS, NOISE_GLSL
from scenes.globe import val

FS = """
#version 410
in vec2 uv; out vec4 o;
uniform float phase, aspect, time, pan;
""" + NOISE_GLSL + """
const float PI=3.14159265;
float ridge(float x,float s,float a){ float v=0.,k=1.; for(int i=0;i<6;i++){ v+=k*noise(vec3(x*s,float(i)*7.,a)); s*=2.1; k*=0.48;} return v/1.9; }
void main(){
  vec2 q=(uv*2.-1.)*vec2(aspect,1.);
  float yaw=q.x*0.82+pan+time*0.012, alt=(q.y+0.42)*0.62;
  float a=phase*2.*PI;
  // sun: rises on the right (west), culminates ahead (south), sets on the left (east)
  vec2 sp=vec2(cos(a)*1.20, sin(a)*0.78);
  float sh=sin(a);
  float day=smoothstep(-0.12,0.35,sh), dusk=exp(-sh*sh*22.);
  vec3 zen=mix(vec3(0.008,0.020,0.070), vec3(0.04,0.16,0.50), day);
  vec3 hor=mix(vec3(0.085,0.150,0.310), vec3(0.35,0.55,0.85), day);
  hor=mix(hor, vec3(1.25,0.36,0.07), dusk*0.9);
  vec3 col=mix(hor,zen,smoothstep(0.0,0.62,alt));
  vec2 dv=vec2(yaw-sp.x, alt-sp.y); float d=length(dv);
  col+=vec3(1.0,0.62,0.28)*exp(-d*7.)*0.55*smoothstep(-0.25,0.05,sh)+vec3(1.0,0.45,0.12)*exp(-abs(dv.x)*1.6-abs(alt)*9.)*dusk*0.8;
  col+=vec3(1.0,0.86,0.62)*smoothstep(0.036,0.030,d)*6.;
  // stars drift with the season
  vec2 st=vec2(yaw+phase*0.8, alt)*140.; float h=hash(vec3(floor(st),9.));
  if(h>0.975) col+=vec3(0.8,0.85,1.)*smoothstep(0.3,0.,length(fract(st)-0.5))*(h-0.975)*90.*(1.-day)*(0.7+0.3*sin(time*2.+h*700.))*(1.-dusk);
  float mw=exp(-pow((alt-0.34-0.28*sin(yaw*1.3+1.0))*6.,2.)); col+=vec3(0.035,0.035,0.06)*mw*fbm(vec3(yaw*7.,alt*14.,2.))*(1.-day)*(1.-dusk);
  float cl=fbm(vec3(yaw*1.6+time*0.11, alt*11.+time*0.012, 4.)); float cm=smoothstep(0.52,0.82,cl)*smoothstep(0.02,0.12,alt)*smoothstep(0.55,0.25,alt);
  vec3 cc=mix(vec3(0.060,0.085,0.170), vec3(0.85,0.85,0.9), day); cc=mix(cc, vec3(1.4,0.45,0.18), dusk*0.85);
  col=mix(col,cc,cm*0.75);
  // layered mountains with aerial perspective
  for(int i=0;i<4;i++){
    float fi=float(i);
    float base=0.075-fi*0.055, amp=0.20-fi*0.02;
    float y=base+(ridge(yaw+fi*3.7+pan*fi*0.25, 1.7+fi*0.5, fi)-0.45)*amp;
    if(alt<y){
      float depth=1.-fi/3.3;
      vec3 rock=mix(vec3(0.018,0.030,0.062), vec3(0.055,0.050,0.038), day)*(0.6+0.7*fbm(vec3(yaw*30.,alt*60.,fi)));
      rock=mix(rock, vec3(0.62,0.70,0.82)*(0.05+0.8*day), (1.-day)*0.0+smoothstep(0.02,0.0,y-alt)*0.04);
      rock+=vec3(0.45,0.16,0.04)*dusk*exp(-(y-alt)*38.)*0.6;
      if(sh<-0.3) rock=mix(rock, vec3(0.20,0.29,0.46), smoothstep(-0.3,-0.9,sh)*smoothstep(0.35,0.95,fbm(vec3(yaw*5.,alt*16.,fi*5.)))*0.6); // frost
      col=mix(rock, hor, depth*0.55);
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
        u = min(max(t / dur, 0), 1)
        r.scene_fbo.use()
        r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        for k, v in dict(phase=val(p, "day", u, 0.1), aspect=r.w / r.h, time=t, pan=val(p, "pan", u, 0)).items():
            if k in self.prog:
                self.prog[k].value = v
        r.fullscreen(self.prog)
        return 0.0
