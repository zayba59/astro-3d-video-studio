"""The zodiac medallion turns once per eleven-second cycle. Its two faces
are drawn as gold engravings on coloured enamel, with independent orbital lights."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, subprocess as sp, sys
from functools import lru_cache
import numpy as np
import moderngl

SIGNS='Koç Boğa İkizler Yengeç Aslan Başak Terazi Akrep Yay Oğlak Kova Balık'.split()
PALETTE='dc5141 309a72 4e85e6 4e78d4 ec8930 539446 9965ce 8a46c4 c64a74 278d90 4572c9 3a90ac'.split()
MONTHS='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split()
FPS=24
GOLD='#ffda90'

@lru_cache(None)
def font(px,style='Sans'):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+style+'.ttf',px)

def upper(s):
    return s.translate(str.maketrans('iı','İI')).upper()

def dial(index,reverse=False):
    n=896
    cy=n//2
    rng=np.random.default_rng(120+index)
    y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)]
    r=np.hypot(x,y)
    ang=np.arctan2(y,x)
    palette=np.array(list(bytes.fromhex(PALETTE[index])))
    neb=(.04+.58*r*r+.09*np.cos(6*ang+8*r)+.065*np.sin(12*ang-10*r))*(r<.75)
    bg=np.array([17,10,37])+neb[...,None]*palette+rng.normal(0,2,(n,n,1))
    im=Image.fromarray(np.uint8(np.clip(bg,0,255)))
    d=ImageDraw.Draw(im)
    def ring(rad,color,w):
        d.ellipse((cy-rad,cy-rad,cy+rad,cy+rad),outline=color,width=w)
    def pt(a,r):
        return (cy+r*math.sin(a),cy-r*math.cos(a))
    ring(308,'#d9a552',3)
    ring(297,'#826242',1)
    for j in range(144):
        a=math.tau*j/144
        d.line([pt(a,317),pt(a,330 if j%3 else 336)],GOLD,2)
    for j in range(12):
        a=math.tau*j/12
        symbol=Image.new('RGBA',(72,72))
        ImageDraw.Draw(symbol).text((36,34),chr(9800+(index+j)%12),GOLD,font(46),anchor='mm')
        symbol=symbol.rotate(-360*j/12,resample=2)
        im.paste(symbol,tuple(int(v-36) for v in pt(a,374)),symbol)
        d.ellipse(tuple(v-3 for v in pt(a+math.pi/12,374))+tuple(v+3 for v in pt(a+math.pi/12,374)),GOLD)
    for j in range(158):
        a=rng.random()*math.tau
        xx,yy=pt(a,rng.uniform(177,286))
        radius=1+2*rng.random()**4
        d.ellipse((xx-radius,yy-radius,xx+radius,yy+radius),GOLD)
    for j in range(8):
        a=math.tau*j/8
        d.polygon([pt(a,291),pt(a-.036,261),pt(a,219 if not j%2 else 240),pt(a+.036,261)],GOLD)
    mask=Image.new('L',(n,n))
    md=ImageDraw.Draw(mask)
    glyph=chr(9800+index)
    f=font(395 if not reverse else 138)
    bx,by,ex,ey=md.textbbox((0,0),glyph,font=f)
    md.text((cy-(bx+ex)/2,cy-(by+ey)/2-(151 if reverse else 0)),glyph,255,f,stroke_width=3)
    if reverse:
        for sign in (1,-1):
            md.line([(cy+v,cy+40+sign*102*math.cos(v*math.pi/427)) for v in range(-212,213)],255,12)
        md.ellipse((350,390,546,586),outline=255,width=9)
        for j in range(176):
            a=j*math.tau/176
            d.line([(cy+v*math.cos(a),488+v*math.sin(a)) for v in (43,91)],(int(rng.integers(80,210)),70,218),4)
        d.ellipse((403,443,493,533),'#12091a')
        d.ellipse((412,450,440,478),'#fff7df')
        d.ellipse((456,504,466,514),'#fff7df')
        md.ellipse((438,626,458,646),255)
    # Relief from the engraved mask, with warm bevel and a moving specular layer.
    height=np.array(mask.filter(ImageFilter.GaussianBlur(4)),float)/255
    vy,vx=np.gradient(height)
    gold=.89+2.9*(vx+vy)+.18*np.cos(y*13+x*6)+.045*np.sin(y*98)
    metal=Image.fromarray(np.uint8(np.clip(gold[...,None]*[277,218,126],0,255)))
    im.paste('#1e0a17',(6,10,n+6,n+10),mask)
    im.paste(metal,(0,0),mask)
    im.putalpha(mask)
    return im

def sky(index):
    size=896
    y,x=np.mgrid[-1:1:complex(size),-1:1:complex(size)]
    rng=np.random.default_rng(97+index)
    rr=random.Random(index)
    r=np.hypot(x,y)
    density=sum(np.asarray(Image.fromarray(rng.random((k,k)).astype('f')-.5).resize((size,size),3))*(6/k)**.44 for k in [6,12,24,48,96,192])
    clouds=np.clip((density+1.25)**2*np.exp(-((r-.62)*4)**2)*.18,0,1.1)
    rgb=np.array([12,6,28])+clouds[...,None]*np.array(list(bytes.fromhex(PALETTE[index])))
    stars=Image.new('RGB',(size,size))
    d=ImageDraw.Draw(stars)
    for i in range(1900):
        x,y=rr.randrange(size),rr.randrange(size)
        rad=rr.random()**7*2+.3
        d.ellipse((x-rad,y-rad,x+rad,y+rad),rr.choice([GOLD,'#ac7157','#fff7de','#876878']))
        if i%75==0:
            d.line((x-6,y,x+6,y),GOLD)
            d.line((x,y-8,x,y+8),GOLD)
    return Image.fromarray(np.minimum(255,rgb+np.array(stars)+np.array(stars.filter(ImageFilter.GaussianBlur(3)))*2).astype('uint8'))

def render(index,w,target):
    ctx=moderngl.create_standalone_context(backend='egl')
    fb=ctx.simple_framebuffer((w,w),components=3)
    fb.use()
    prog=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2:0,gl_VertexID==2?2:0);gl_Position=vec4(uv*2.-1.,0.,1.);}
""",fragment_shader=Path(__file__).with_name('medal.frag').read_text())
    quad=ctx.vertex_array(prog,[])
    tex=[]
    for unit,(name,image) in enumerate([('face',dial(index)),('backside',dial(index,True)),('sky',sky(index))]):
        t=ctx.texture(image.size,len(image.getbands()),image.tobytes())
        t.build_mipmaps()
        t.use(unit)
        prog[name]=unit
        tex.append(t)
    prog['jewel']=tuple(v/255 for v in bytes.fromhex(PALETTE[index]))
    out=sp.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -s {w}x{w} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -threads 2'.split()+[str(target)],stdin=sp.PIPE)
    try:
        for frame in range(11*FPS):
            prog['t']=frame/(11*FPS)
            quad.render(vertices=3)
            out.stdin.write(fb.read(alignment=1))
    finally:
        out.stdin.close()
        status=out.wait()
        ctx.release()
    if status: raise RuntimeError('Medallion render failed')

if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    for idx in range(12):
        print(SIGNS[idx],flush=True)
        render(idx,int(sys.argv[2]),folder/f'{idx+1:02d}.mp4')
