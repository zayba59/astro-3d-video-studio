import numpy as np, moderngl as gl
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
prog=ctx.program(vertex_shader="""#version 330
in vec3 pt,normal,tint;
uniform float angle,zoom;
out vec3 rgb;
void main(){
 float c=cos(angle),s=sin(angle);
 mat3 spin=mat3(c,0,s,0,1,0,-s,0,c);
 vec3 p=spin*pt,n=normalize(spin*normal);
 mat3 tilt=mat3(1,0,0,0,.962,.273,0,-.273,.962);
 p=tilt*p;n=tilt*n;
 float z=3.8-p.z;
 gl_Position=vec4(p.xy*zoom,p.z*(-.46),z);
 float light=max(0.,dot(n,normalize(vec3(-.8,.65,.48))));
 rgb=tint*(.19+1.1*light)+vec3(.045,.095,.18)*(1.-light)+vec3(.16,.4,.51)*pow(1.-abs(n.z),4.);
}""",fragment_shader="""#version 330
in vec3 rgb; out vec4 color;
void main(){color=vec4(rgb,1);}
""")
def mesh(name,i,color,mountain,w):
    f=ctx.simple_framebuffer((w,w),components=4)
    f.use()
    ctx.enable(gl.DEPTH_TEST)
    n=136
    y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)]
    rng=np.random.default_rng(i+27)
    noise=sum(np.array(Image.fromarray(rng.random((k,k)).astype('f')-.5).resize((n,n),3))*(5/k)**.87 for k in (5,10,20,40,80))
    base=np.array(list(bytes.fromhex(color)))/255
    if mountain=="chart":
        h=1.35*float(name)
        a=x*np.pi
        r=.65/np.maximum(abs(np.cos(a)),abs(np.sin(a)))
        r[0,:]=r[-1,:]=0
        pos=np.stack([r*np.cos(a),-.73+h*(y+1)*.5,r*np.sin(a)],2)
        norm=np.cross(np.gradient(pos,axis=0),np.gradient(pos,axis=1))
        tint=np.broadcast_to(base,pos.shape).copy()*(.68+.28*y[...,None])
        tint[-2:]=1
        tint[::13]*=1.55
    elif mountain:
        r=np.hypot(x,y)
        h=np.maximum(0,1-r+.19*noise+.075*np.sin((6+i%4)*np.arctan2(y,x)+noise*3)*np.sin(np.pi*np.minimum(r,1)))
        h*=1.42+.024*i
        pos=np.stack([x,h-.59,y],2)
        norm=np.cross(np.gradient(pos,axis=0),np.gradient(pos,axis=1))
        tint=np.where((h-noise*.24>.86+.12*np.sin(i))[...,None],np.array([.94,.98,1]),np.array([.25,.45,.54])*(1+noise[...,None]*.56))
        tint[np.abs(h*14%1-.5)<.05]*=1.45
    else:
        lat=y*1.57079
        pos=np.stack([np.cos(lat)*np.cos(x*np.pi),np.sin(lat),np.cos(lat)*np.sin(x*np.pi)],2)
        norm=pos
        tex=noise*.42+(.22*np.sin(lat*42+noise*2)+.12*np.sin(lat*90) if name in ['Jüpiter','Satürn','Venüs'] else 0)
        tint=base*(.96+tex[...,None])
        if name=='Dünya':
            tint[noise>.16]=[.32,.64,.41]
            tint[(np.abs(y)>.78)|(abs(noise)<.035)]=.95
        if name=='Satürn':
            radius=1.23+(y+1)*.32
            ring=np.stack([radius*np.cos(x*np.pi),radius*0,radius*np.sin(x*np.pi)],2)
            pos=np.vstack((pos,ring))
            norm=np.vstack((norm,np.ones_like(ring)*[0,1,0]))
            tint=np.vstack((tint,base*(.84+.26*np.cos(radius[...,None]*110))))
    idx=np.arange(n*n).reshape(n,n)[:-1,:-1].ravel()[:,None]+[0,1,n,1,n,n+1]
    if name=='Satürn':idx=np.vstack([idx,idx+n*n])
    buf=ctx.buffer(np.dstack([pos,norm,tint]).astype('f').tobytes())
    ib=ctx.buffer(idx.astype('i').tobytes())
    vao=ctx.vertex_array(prog,[(buf,'3f 3f 3f','pt','normal','tint')],ib)
    def draw(t):
        f.clear()
        prog['angle']=i+.68*t
        prog['zoom']=(2.33 if mountain else 1.98 if name=='Satürn' else 3.02)*min(1,.73+t*1.6)*(1+.018*t)
        vao.render()
        return Image.frombytes('RGBA',(w,w),f.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return draw

