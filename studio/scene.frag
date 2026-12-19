#version 330
uniform sampler2D face,sky,hud;
uniform float t,phase;
in vec2 uv;
out vec4 pixel;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 gold=vec3(1,.72,.32);
vec3 glow(float d){return gold*(.48*exp(-17.*d)+.8*exp(-150.*d))+vec3(1,.91,.68)*exp(-470.*d);}
void main(){
 vec2 p=(uv-vec2(.5,.383))*vec2(3.,5.333);
 float r=length(p),a=atan(p.y,p.x);
 vec3 col=texture(sky,.5+rot(.025*t)*(uv-.5)*.88).rgb;
 col+=gold*.16*exp(-3.*abs(r-1.)) + glow(abs(r-1.39))*.23;
 float turn=6.283*smoothstep(0.,1.25,phase)+.22*sin(t*1.65);
 float c=cos(turn),s=sin(turn);
 vec2 q=rot(.09*sin(t))*p/(.94+.04*sin(t*1.8));
 // Orthographic ray intersection with a capped cylinder rotating about Y
 float z=-10.;
 if(abs(q.y)<1.){
  float w=sqrt(1.-q.y*q.y);
  float u=(q.x-.075*s*sign(c))/c;
  if(abs(u)<=w){
   z=.075*abs(c)-s*u;
   vec2 v=vec2(u*sign(c),q.y);
   float l=length(v);
   col=texture(face,.5+.5*v).rgb*(.73+.27*abs(c));
   float spec=pow(max(0.,cos(atan(v.y,v.x)*3.+t*2.)),8.);
   if(l>.947||abs(l-.736)<.012)col=gold*(.6+.55*cos(l*290.)+.87*spec)+.15;
   col+=glow(1.-l)*(.25+spec)+vec3(1,.83,.49)*.33*exp(-70.*pow(abs(v.x+.42*v.y+.8*sin(t)),2.));
  }else if(abs(q.x)<w*abs(c)+.075*abs(s)){
   z=w*abs(s);
   col=gold*(.56+.3*sin(280.*asin(q.y))+.5*w);
  }
 }
 for(int i=0;i<3;i++){
  float b=float(i),h=.53+.33*sin(t*.63+b*2.);
  vec2 f=rot(t*(.32+.13*b)+b*2.)*p;
  float radius=1.19+.052*b;
  vec2 m=vec2(f.x,f.y/h);
  float depth=m.y*sqrt(1.-h*h);
  if(depth>z){
   float d=abs(length(m)-radius)*sqrt(h);
   float k=pow(max(0.,cos(atan(m.y,m.x)+t*(1.4+b*.4)+b)),25.);
   col+=glow(d)*(.39+1.6*k)+gold*k*.7*exp(-8.*d);
  }
 }
 vec4 label=texture(hud,uv);
 pixel=vec4(mix(col,label.rgb,label.a),1.);
}
