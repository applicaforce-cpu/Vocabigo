"""GLSL shared by the 3D scenes: noise, stars and the Moon's surface."""
from core import NOISE_GLSL

COMMON = NOISE_GLSL + """
const float PI=3.14159265;
float vnoise2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  float a=hash(vec3(i,1.)), b=hash(vec3(i+vec2(1,0),1.)), c=hash(vec3(i+vec2(0,1),1.)), d=hash(vec3(i+1.,1.));
  return mix(mix(a,b,f.x),mix(c,d,f.x),f.y); }

vec3 stars(vec3 d, float time, float amount){
  vec3 col=vec3(0.);
  for(int i=0;i<3;i++){
    float s=170.+float(i)*150.; vec3 p=d*s, c=floor(p);
    float h=hash(c+float(i)*7.);
    if(h>0.984){ vec3 j=vec3(hash(c+1.),hash(c+2.),hash(c+3.))-0.5;
      float r=length(fract(p)-0.5-j*0.5);
      float tw=0.82+0.18*sin(time*3.+h*900.);
      vec3 tint=mix(vec3(0.72,0.82,1.0),vec3(1.0,0.86,0.68),hash(c+4.));
      col+=tint*smoothstep(0.24,0.0,r)*(h-0.984)*62.*tw/(1.+float(i)*0.7); }
  }
  return col*amount;
}
/* The Milky Way: a tilted band with dust lanes and dense faint stars. */
vec3 milkyway(vec3 d, vec3 axis){
  vec3 w=d+0.10*(vec3(fbm(d*4.),fbm(d*4.+7.),fbm(d*4.+13.))-0.5);
  float lat=dot(w,axis);
  float band=exp(-lat*lat*55.), core=exp(-lat*lat*260.);
  float n=fbm(w*9.0), fine=fbm(w*31.);
  float dust=smoothstep(0.44,0.66,fbm(w*14.0+3.))*exp(-lat*lat*180.);
  vec3 col=mix(vec3(0.016,0.024,0.058),vec3(0.085,0.064,0.050),smoothstep(0.42,0.70,n))*(band*0.55+core*0.8)*pow(n*1.6,2.)*(0.5+fine);
  col*=1.-0.92*dust;
  for(int i=0;i<2;i++){
    vec3 p=d*(430.+float(i)*260.), c=floor(p); float h=hash(c+float(i)*3.);
    float thr=0.955-0.085*band;
    if(h>thr) col+=vec3(0.62,0.70,0.9)*smoothstep(0.36,0.,length(fract(p)-0.5))*(h-thr)*(1.6+5.*band)*(1.-0.7*dust);
  }
  return col;
}

/* albedo and relief-shaded radiance of the Moon at surface direction n (body frame).
   map: LRO colour in rgb, measured elevation in a; relief is exaggerated about 2x. */
vec2 moonUV(vec3 n){ return vec2(atan(n.x,n.z)/(2.*PI)+0.5, 0.5-asin(clamp(n.y,-1.,1.))/PI); }
vec3 moonShade(sampler2D map, vec3 n, vec3 L, float earthshine){
  const float LOD=2.6, K=0.030;
  vec4 m=textureLod(map,moonUV(n),LOD);
  vec3 t=normalize(cross(vec3(0,1,0),n)), b=cross(n,t);
  float e=0.0095;
  float dt=textureLod(map,moonUV(normalize(n+t*e)),LOD).a-textureLod(map,moonUV(normalize(n-t*e)),LOD).a;
  float db=textureLod(map,moonUV(normalize(n+b*e)),LOD).a-textureLod(map,moonUV(normalize(n-b*e)),LOD).a;
  vec3 nn=normalize(n - (t*dt+b*db)*K/(2.*e));
  vec3 a=mix(vec3(dot(m.rgb,vec3(.299,.587,.114))),m.rgb,0.7);
  a=pow(a,vec3(1.45))*1.05;
  float ndl=max(dot(nn,L),0.)*smoothstep(-0.06,0.12,dot(n,L));
  return a*(ndl*1.25+earthshine);
}
"""
