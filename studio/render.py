import json, sys, subprocess as sp, random, math, os
from functools import lru_cache
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

times=json.load(open('times.json'))
N=int(sys.argv[1])
W=int(sys.argv[2])
size=(W,W*16//9)
rows=json.load(open('studio/story.json'))[:N]
gold='#ffdb89'
@lru_cache(None)
def font(n,style='Sans-Bold'):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+style+'.ttf',n)

def dial(symbol):
    im=Image.new('RGB',(1024,1024),'#300c65')
    d=ImageDraw.Draw(im)
    def circle(x,y,r,color):
        d.ellipse((x-r,y-r,x+r,y+r),color)
    for r in range(482,0,-1):
        circle(512,512,r,(55+int(24*math.sin(r/30)),17,109+int(34*math.sin(r/30))))
    for i in range(120):
        a=i*math.pi/60
        d.line([(512+r*math.cos(a),512+r*math.sin(a)) for r in (455 if i%5 else 444,473)],gold,3)
    title='K Â H İ N   Z A Y B A   ✦   '*3
    for j,ch in enumerate(title):
        a=j*2*math.pi/len(title)
        tile=Image.new('RGBA',(62,62))
        ImageDraw.Draw(tile).text((31,31),ch,gold,font(29),anchor='mm')
        tile=tile.rotate(-math.degrees(a),resample=2)
        im.paste(tile,(int(481+412*math.sin(a)),int(481-412*math.cos(a))),tile)
    for r in range(370,0,-1):
        circle(512,512,r,(255,249-int(33*(r/370)**3),219-int(57*(r/370)**3)))
    for i in range(60):
        a=math.pi*i/30
        d.line([(512+r*math.cos(a),592+r*math.sin(a)) for r in (130,220+i%3*22)],'#e8cb8c',2)
    d.text((512,337),symbol,'#edb641',font(198,'Sans'),anchor='mm',stroke_width=3,stroke_fill='#986121')
    for sign in [-1,1]:
        d.line([(512+x,603+sign*107*math.cos(x*math.pi/492)) for x in range(-246,247)],'#b88224',11)
    circle(512,603,107,'#330953')
    for j in range(320):
        a=j*math.pi/160
        d.line([(512+r*math.cos(a),603+r*math.sin(a)) for r in (45,103)],(random.randint(80,190),37,212),2)
    circle(512,603,54,'#160724')
    circle(476,561,18,'white')
    circle(535,630,7,'#fff7db')
    return im

def sky():
    random.seed(7)
    rng=np.random.default_rng(3)
    y,x=np.mgrid[-1:1:1600j,-1:1:900j]
    noise=sum(np.asarray(Image.fromarray(rng.random((k*2,k)).astype('f')).resize((900,1600),3))*(7/k)**.38 for k in [7,14,28,56,112,224])
    neb=np.maximum(noise-1.1,0)**2*np.exp(-2*y*y)
    rgb=np.stack([14+86*neb,5+23*neb,27+64*neb+28*(x+1)*neb],2)
    im=Image.fromarray(np.minimum(255,rgb).astype('uint8'))
    stars=Image.new('RGB',im.size)
    d=ImageDraw.Draw(stars)
    for i in range(2400):
        a,b=random.randrange(900),random.randrange(1600)
        r=1+random.random()**12*5
        d.ellipse((a-r,b-r,a+r,b+r),random.choice([gold,'#946044','#ffeebe']))
        if i%58==0:
            d.line((a-9,b,a+9,b),gold,2)
            d.line((a,b-13,a,b+13),gold,2)
    return Image.fromarray(np.minimum(255,np.array(im,float)+np.array(stars)+np.array(stars.filter(ImageFilter.GaussianBlur(6)))*2).astype('uint8'))

def labels(row,index):
    title,_,tag,line=row
    im=Image.new('RGBA',(1080,1920))
    d=ImageDraw.Draw(im)
    def center(y,txt,n,color,style='Sans-Bold'):
        while d.textlength(txt,font(n,style))>982:n-=1
        d.text((540,y),txt,color,font(n,style),anchor='mm',stroke_width=3,stroke_fill='#190921')
    d.rounded_rectangle((275,99,805,173),37,'#391461',gold,2)
    center(134,'✦  K Â H İ N   Z A Y B A  ✦',33,gold)
    center(212,'O Ğ L A K    /    G Ü N L Ü K',25,'white')
    center(1265,title,111,gold,'Serif-Bold')
    d.rounded_rectangle((260,1370,820,1440),17,gold)
    d.text((540,1404),tag,'#270e39',font(34),anchor='mm')
    words=line.translate(str.maketrans('iı','İI')).upper().split()
    start=index//4*4
    lines=[[]]
    f=font(51)
    for i in range(start,min(start+4,len(words))):
        if len(lines[-1])==2 or d.textlength(' '.join(words[k] for k in lines[-1]+[i]),f)>980: lines.append([])
        lines[-1].append(i)
    for j,ids in enumerate(lines):
        x=540-d.textlength(' '.join(words[k] for k in ids),f)/2
        for k in ids:
            d.text((x,1580+76*j),words[k],gold if k==index else 'white',f,anchor='lm',stroke_width=5,stroke_fill='#12051b')
            x+=d.textlength(words[k]+' ',f)
    return im.resize(size,1)

ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer(size,components=3)
fb.use()
prog=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2:0,gl_VertexID==2?2:0);gl_Position=vec4(uv*2.-1.,0.,1.);}
""",fragment_shader=open('studio/scene.frag').read())
quad=ctx.vertex_array(prog,[])
textures={}
def upload(name,img,unit):
    if name in textures:textures[name].release()
    tex=ctx.texture(img.size,len(img.getbands()),img.tobytes())
    textures[name]=tex
    tex.use(unit)
    prog[name]=unit
upload('sky',sky(),1)
out=sp.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s {W}x{size[1]} -r 30 -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p visual.mp4'.split(),stdin=sp.PIPE)
for i,row in enumerate(rows):
    upload('face',dial(row[1]),0)
    weights=np.cumsum([len(w)+1 for w in row[-1].split()])
    last=-1
    for frame in range(150):
        local=frame/30
        idx=min(len(weights)-1,int(np.searchsorted(weights,weights[-1]*max(0,local-.2)/times[i])))
        if idx!=last:upload('hud',labels(row,idx),2)
        last=idx
        prog['t']=i*5+local
        prog['phase']=local
        quad.render(vertices=3)
        out.stdin.write(fb.read(alignment=1))
out.stdin.close()
if out.wait():raise RuntimeError('ffmpeg')
