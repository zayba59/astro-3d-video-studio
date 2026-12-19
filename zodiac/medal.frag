#version 330
uniform sampler2D face,sky,backside;
uniform float t;
uniform vec3 jewel;
in vec2 uv;
out vec4 pixel;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
const vec3 gold=vec3(1.,.686,.312),sun=vec3(1.,.9,.63);
vec3 glow(float d,float k){
    return gold*(.16*exp(-18.*d)+.34*exp(-85.*d))+sun*.57*exp(-480.*d)
            +k*(gold*.92*exp(-14.*d)+sun*1.3*exp(-140.*d));
}
void main(){
  vec2 p=(uv-.5)*3.62;
  float r=length(p),a=atan(p.y,p.x),b=6.283185*t;
  vec3 col=texture(sky,.5+rot(.035*sin(b))*p*.228).rgb;
  col+=jewel*(.22+.10*sin(b*2.))*exp(-2.*abs(r-1.));
  float gap=abs(r-1.55);
  if(gap<.085){
    float mark=abs(fract(72.*a/6.283185+.5)-.5);
    if(gap<.003 || (mark<.04 && gap<.033))col+=gold*.44;
  }
  col+=glow(abs(r-1.69),0.)*.27;
  float turn=.26*sin(2.*b)-.12*cos(b)+3.141593*(smoothstep(.39,.54,t)+smoothstep(.89,1.,t));
  float c=cos(turn),s=sin(turn);
  vec2 q=rot(.08*sin(b))*p/(1.024+.058*sin(2.*b));
  float z=-20.;
  if(abs(q.y)<1.){
    float w=sqrt(1.-q.y*q.y);
    float u=(q.x-.071*s*sign(c))/c;
    if(abs(u)<=w){
      z=.071*abs(c)-s*u;
      vec2 v=vec2(u*sign(c),q.y);
      float l=length(v);
      vec2 st=.5+.5*v;
      vec4 tx=c>0.?texture(face,st):texture(backside,st);
      float spec=pow(.5+.5*cos(atan(v.y,v.x)*4.+b*2.+s),7.);
      float stripe=exp(-45.*pow(abs(v.x+.38*v.y+.89*sin(b*2.)),2.));
      col=tx.rgb*(.88+.12*abs(c))+(tx.a*.58+.075)*stripe*sun;
      if(l>.95||abs(l-.756)<.012||abs(l-.915)<.004)
        col=gold*(.72+.24*cos(l*283.)+.6*spec+.42*stripe)+.066;
      col+=glow(1.-l,spec)*.42;
    }else if(abs(q.x)<w*abs(c)+.071*abs(s)){
      col=gold*(.44+.18*sin(300.*asin(q.y))+.46*w);
      z=w*abs(s);
    }
  }
  for(int i=0;i<2;i++){
    float j=float(i);
    float h=.56+.27*sin(b+j*2.6);
    vec2 f=rot((j-.5)*2.*b+.9*j+.26)*p;
    float radius=1.29+.105*j;
    vec2 m=vec2(f.x,f.y/h);
    float depth=m.y*sqrt(1.-h*h);
    if(depth>z){
      float d=abs(length(m)-radius)*sqrt(h);
      float k=pow(max(0.,cos(atan(m.y,m.x)+b*(j+2.)+j)),32.);
      col+=glow(d,k)*.89;
    }
    vec2 star=radius*vec2(cos(b*(j+2.)+j),-h*sin(b*(j+2.)+j));
    if(star.y*sqrt(1.-h*h)/h>z){
      vec2 x=abs(f-star);
      col+=sun*(exp(-length(x)*15.)+.67*exp(-min(x.x,x.y)*170.-length(x)*7.));
    }
  }
  pixel=vec4(col,1.);
}
