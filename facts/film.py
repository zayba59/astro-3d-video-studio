from data import *
from model import *
from PIL import ImageDraw,ImageFont
import subprocess as sp,sys,math,os,json,base64,urllib.request,wave
from functools import lru_cache
k=int(sys.argv[1])
W=int(sys.argv[2])
H=W*16//9
fps=24
title,unit,hook,rows=episode(k)
custom=len(sys.argv)>3
if custom:
    item=json.load(open(sys.argv[3]))
    title,unit,hook,rows=[item[x] for x in ("title","unit","hook","rows")]
    assert 6<=len(rows)<=10 and all(0<r[1]<=rows[-1][1] for r in rows)
scenes=[('Geri sayım',0,'',hook,rows[-1][-1])]+rows
rate=24000
sound=np.zeros(rate*60)
def stamp(t):
    return f'00:00:{int(t):02d},{int(t%1*1000):03d}' if t<60 else '00:01:00,000'
def narrate(line,limit):
    key=os.getenv('GOOGLE_TTS_KEY')
    if not key:return limit-.52
    payload={'input':{'text':line},'voice':{'languageCode':'tr-TR','name':os.getenv('VOICE','tr-TR-Wavenet-A')},'audioConfig':{'audioEncoding':'LINEAR16','sampleRateHertz':rate,'speakingRate':1.05}}
    req=urllib.request.Request('https://texttospeech.googleapis.com/v1/text:synthesize',json.dumps(payload).encode(),{'X-Goog-Api-Key':key,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=45) as res: raw=base64.b64decode(json.load(res)['audioContent'])
    pcm=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i','pipe:0','-f','f32le','-'],input=raw),'<f4')
    if len(pcm)>rate*(limit-.32):
        pcm=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i','pipe:0','-af',f'atempo={len(pcm)/rate/(limit-.36)}','-f','f32le','-'],input=raw),'<f4')
    start=int(rate*(a+.15))
    sound[start:start+len(pcm)]+=pcm*.72/max(.01,max(abs(pcm)))
    return len(pcm)/rate
@lru_cache(None)
def font(s):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',round(s*W/720))
def label(d,x,y,text,s,c,anchor='mm',maxw=606):
    while d.textlength(text,font(s))>maxw*W/720:s-=1
    d.text((x*W/720,y*W/720),text,c,font(s),anchor=anchor)
def up(s):return s.translate(str.maketrans('iı','İI')).upper()
def fmt(v):return f'{v:,}'.translate(str.maketrans(',.','.,'))
def box(d,xy,c):d.rectangle(tuple(round(v*W/720) for v in xy),c)
Y,X=np.mgrid[-1:1:complex(H),-1:1:complex(W)]
out=sp.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {fps} -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v.mp4'.split(),stdin=sp.PIPE)
subs=open('film.srt','w')
num=0
rng=np.random.default_rng(12)
for i,(name,val,desc,line,color) in enumerate(scenes):
    a=0 if i==0 else 5+(i-1)*55/len(rows)
    b=5 if i==0 else 5+i*55/len(rows)
    length=narrate(line,b-a)
    words=line.split()
    cuts=[0]+[round(j*len(words)/math.ceil(len(words)/4)) for j in range(1,math.ceil(len(words)/4)+1)]
    cues=[]
    for l,r in zip(cuts,cuts[1:]):
        start=a+.15+length*l/len(words)
        end=a+.15+length*r/len(words)
        phrase=' '.join(words[l:r])
        num+=1
        subs.write(f'{num}\n{stamp(start)} --> {stamp(end)}\n{phrase}\n\n')
        cues.append((start,phrase))
    t=np.arange(round(b*rate)-round(a*rate))/rate
    hz=[110,130.813,98,146.83][i%4]
    bed=sum(.028*np.sin(2*np.pi*hz*v*t+.45*np.sin(2*t))*np.minimum(1,t*3)*np.minimum(1,(b-a-t)*3) for v in (1,1.5,2.01))
    bed+=.14*np.sin(2*np.pi*(50*t-3*np.exp(-32*t)))*np.exp(-6*t)
    bed+=.046*np.sin(2*np.pi*hz*6*t)*np.exp(-3*t)
    beat=t%.55
    bed+=.05*np.sin(2*np.pi*hz*2*beat)*np.exp(-13*beat)
    bed+=.05*np.convolve(rng.normal(size=len(t)),np.ones(6)/3,'same')*np.exp(-((b-a-t-.14)/.1)**2)
    sound[round(a*rate):round(b*rate)]+=bed
    accent='#ffca65' if not k else '#83e7ff'
    rgb=np.array(list(bytes.fromhex(color)))
    bg=Image.fromarray((np.array([6,13,26])+rgb*.32*np.exp(-2.9*(X*X+2*(Y+.18)**2))[...,None]).astype('uint8'))
    d=ImageDraw.Draw(bg)
    for j in range(300):
        x,y=rng.random(2)*[W,H]
        d.point((x,y),'#829ca8')
    for radius in (232,261,310):
        d.ellipse(tuple(v*W/720 for v in [360-radius,520-radius,360+radius,520+radius]),outline='#355164')
    label(d,60,96,'ZAYBA   /   ATLAS',23,accent,'lm')
    label(d,650,96,'VERİ' if custom else 'UZAY' if k else 'COĞRAFYA',20,'#c6d3de','rm')
    label(d,360,177,up(title),39,'white')
    rank=len(rows)-i+1
    if not k and i==3: rank=7
    label(d,360,265,('№  %02d'%rank) if i else '60 SANİYE',49,accent)
    label(d,360,787,up(name) if i else 'HAZIR MISIN?',70,'white')
    label(d,360,913,desc if i else ('Yan zirveler dahil' if not k else 'Yaklaşık değerler'),25,'#bfd1dc')
    label(d,60,1146,'TEMSİLİ  3D',17,'#95afc2','lm')
    label(d,650,1146,'ATLAS   /   %02d'%(k+1),17,'#95afc2','rm')
    draw=mesh((val or rows[-1][1])/rows[-1][1],i,color,'chart',round(.78*W)) if custom else mesh(name if i else rows[-1][0],i,color,k==0,round(.78*W))
    for frame in range(round(a*fps),round(b*fps)):
        sec=frame/fps
        u=sec-a
        im=bg.copy()
        obj=draw(u)
        im.paste(obj,(round(.11*W),round(.337*W)),obj)
        d=ImageDraw.Draw(im)
        if i:
            value=val if u>=.65 else round(val*(1-(1-u/.65)**3))
            label(d,360,858,fmt(value)+' '+unit,46,accent)
        phrase=next((p for start,p in reversed(cues) if sec>=start),'')
        label(d,350,1032,phrase,37,'white',maxw=580)
        box(d,[60,1102,650,1106],'#35445b')
        box(d,[60,1102,60+590*sec/60,1106],accent)
        if u<.25:box(d,[0,0,720*(1-u*4)**3,1280],accent)
        out.stdin.write(im.tobytes())
out.stdin.close()
assert out.wait()==0
with wave.open('audio.wav','wb') as f:
    f.setparams((1,2,rate,0,'NONE',''))
    f.writeframes((np.clip(sound,-.99,.99)*32767).astype('<i2').tobytes())
sp.run('ffmpeg -y -loglevel error -i v.mp4 -i audio.wav -c:v copy -c:a aac -b:a 160k -movflags +faststart film.mp4'.split(),check=True)
