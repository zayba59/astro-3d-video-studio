"""Render daily videos and an offline gallery. Run from the repository root."""
import argparse
import datetime as dt
import json
import os
import re
import subprocess as sp
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

from art import SIGNS, PALETTE, GOLD, MONTHS, FPS, render, font, upper
from panel import build
from sound import make_audio

def load(path):
    data=json.loads(path.read_text(encoding='utf8'))
    if dt.date.fromisoformat(data['date']).isoformat()!=path.stem:
        raise ValueError('Bölüm tarihi ve dosya adı farklı')
    signs=data['signs']
    if [s['name'] for s in signs]!=SIGNS:
        raise ValueError('Zodyak sırasıyla 12 burç gerekli')
    seen=set()
    for sign in signs:
        if len(sign['lines'])!=10 or not 1<=len(sign['theme'])<=29:
            raise ValueError(sign['name']+' için kısa başlık ve 10 cümle gerekli')
        for line in [sign['theme'],sign['brief'],*sign['lines']]:
            if not line.strip() or len(line)>115 or any(c in line for c in '{}\\\n\r'):
                raise ValueError('Geçersiz metin '+repr(line))
        for line in [sign['brief'],*sign['lines']]:
            if line.casefold() in seen or len(line.split())>14:
                raise ValueError('Tekrar eden veya fazla uzun cümle '+line)
            seen.add(line.casefold())
    return data

def frame(item,day,idx,w):
    # Transparent square over the medallion. Titles stay in the social safe area.
    h=w*16//9
    y=np.arange(h)*1280/h
    bg=np.array([14,7,28])+np.exp(-((y-695)/167)**2)[:,None]*np.asarray(list(bytes.fromhex(PALETTE[idx])))*.23
    alpha=np.clip(np.maximum((246-y)/145,(y-634)/153),0,1)
    px=np.column_stack((bg,alpha*255)).astype('uint8')
    im=Image.fromarray(np.repeat(px[:,None,:],w,axis=1))
    d=ImageDraw.Draw(im)
    def text(y,s,pt,fill=GOLD,style='Sans-Bold',limit=576):
        while d.textlength(s,font(round(pt*w/720),style))>limit*w/720:pt-=1
        d.text((w//2,round(y*w/720)),s,fill,font(round(pt*w/720),style),anchor='mm')
    def rule(x1,x2,y):
        d.line([(x1*w/720,y*w/720),(x2*w/720,y*w/720)],'#a68258',max(1,w//620))
    rule(85,165,89)
    rule(555,635,89)
    text(89,'✦   K Â H İ N   Z A Y B A   ✦',23)
    text(141,f'{day.day} {upper(MONTHS[day.month-1])} {day.year}    /    GÜNLÜK BURÇ',21,'#fff3e2')
    text(774,upper(item['name']),82,'#ffdf9d','Serif-Bold')
    text(854,upper(item['theme']),29,'#ffecd2')
    rule(260,332,908)
    rule(388,460,908)
    text(908,'✦',26)
    text(1160,'Eğlence amaçlıdır',18,'#b79ab6','Sans')
    return im

ASS='''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Words,DejaVu Sans,43,&H0095DAFF,&H00FFFFFF,&H001C0814,&H88140414,-1,0,0,0,100,100,0,0,1,1.2,1,5,15,15,0,1
Style: Mark,DejaVu Sans,18,&H0095DAFF,&H00382646,&H0,&H0,0,0,0,0,100,100,2,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''

def clock(t,ass=False):
    q=100 if ass else 1000
    ms=round(t*q)
    base=f'{ms//(60*q):02}:{ms//q%60:02}'
    return f'0:{base}.{ms%q:02}' if ass else f'00:{base},{ms%q:03}'

def captions(lines,durations,sec,assfile,srtfile):
    events=[ASS]
    subs=[]
    for j,(line,duration) in enumerate(zip(lines,durations)):
        start=j*sec
        marks='  '.join(('◆' if j==i else '·') for i in range(len(lines)))
        events.append(f'Dialogue: 1,{clock(start,True)},{clock(start+sec,True)},Mark,,0,0,0,,{{\\pos(360,1112)}}{marks}\n')
        words=line.split()
        weight=np.array([max(3,len(token)) for token in words],float)
        ticks=np.r_[0,np.cumsum(weight)]/weight.sum()
        # Balance phrase widths and avoid single-word screens.
        mid=min(range(2,len(words)-1),key=lambda k:abs(ticks[k]-.5)) if len(words)>=5 else None
        cuts=[0,mid,len(words)] if mid else [0,len(words)]
        for left,right in zip(cuts,cuts[1:]):
            begin=start+.12+ticks[left]*duration
            end=start+.12+ticks[right]*duration if right<len(words) else start+sec-.035
            group=words[left:right]
            width=lambda phrase:font(38,'Sans-Bold').getlength(' '.join(phrase))
            split=min(range(1,len(group)),key=lambda k:max(width(group[:k]),width(group[k:]))) if width(group)>562 else None
            longest=max(width(group[:split]),width(group[split:])) if split else width(group)
            pt=min(44,int(44*574/max(longest,1)))
            pieces=[]
            for i in range(left,right):
                if i>left: pieces.append(r'\N' if i-left==split else ' ')
                cs=round(100*(ticks[i+1]-ticks[i])*duration)
                pieces.append(r'{\k'+str(cs)+'}'+words[i])
            tags=r'{\an5\pos(350,1002)\fad(80,50)\fs'+str(pt)+'}'
            events.append(f'Dialogue: 0,{clock(begin,True)},{clock(end,True)},Words,,0,0,0,,{tags}{"".join(pieces)}\n')
            subs.append(f'{len(subs)+1}\n{clock(begin)} --> {clock(end)}\n{" ".join(group)}\n\n')
    assfile.write_text(''.join(events),encoding='utf8')
    srtfile.write_text(''.join(subs),encoding='utf8')

def ff(*args,cwd=None):
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],cwd=cwd,check=True)

def prepare(folder,medals,data,w,i):
    item=data['signs'][i]
    base=medals/f'{i+1:02}.mp4'
    if not base.exists():
        render(i,w,base)
    layer=frame(item,dt.date.fromisoformat(data['date']),i,w)
    layer.save(folder/'frame.png')
    # A clean 11-second loop; the first five seconds also form a recap cut.
    h=w*16//9
    offset=round(.125*w)
    ff('-i',base,'-i','frame.png','-filter_complex',
       f'[0]pad={w}:{h}:0:{offset}[m];[m][1]overlay=0:0:format=yuv420',
       '-c:v','libx264','-crf','16','-preset','veryfast','-threads','2','-bf','0','-g',5*FPS,
       f'{i+1:02}.mp4',cwd=folder)

def encode(folder,output,data,i):
    summary=i==0
    sec=5 if summary else 5.5
    lines=[s['name']+'. '+s['brief'] for s in data['signs']] if summary else data['signs'][i-1]['lines']
    durations=make_audio(lines,sec,12 if summary else i-1,folder/'bed.wav')
    captions(lines,durations,sec,folder/'sub.ass',output/f'{i:02}.srt')
    files=''.join(f"file '{j:02}.mp4'\noutpoint 5.0\nduration 5.0\n" for j in range(1,13)) if summary else f"file '{i:02}.mp4'\n"*5
    (folder/'input.txt').write_text(files)
    target=output/f'{i:02}.mp4'
    total=round(sec*len(lines))
    ff('-f','concat','-i','input.txt','-i','bed.wav','-vf',f'ass=sub.ass,fade=out:st={total-.28}:d=0.28',
       '-t',total,'-c:v','libx264','-threads','2','-preset','veryfast','-crf','20',
       '-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',target,cwd=folder)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))
    streams={s['codec_type']:s for s in info['streams']}
    if int(streams['video']['nb_frames'])!=total*FPS or abs(float(streams['audio']['duration'])-total)>.1:
        raise RuntimeError('Beklenmeyen video/ses süresi')
    ff('-ss','1','-i',target,'-frames:v','1','-q:v','2','-vf','scale=360:640',output/f'{i:02}.jpg')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('episode',type=Path)
    p.add_argument('--width',type=int,choices=[720,1080],default=720)
    p.add_argument('--output',type=Path,default=Path('gallery'))
    p.add_argument('--medals',type=Path)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    data=load(args.episode)
    if args.check:return
    out=args.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        medals=args.medals.resolve() if args.medals else tmp/'medals'
        medals.mkdir(exist_ok=True,parents=True)
        for idx,sign in enumerate(data['signs']):
            print(sign['name'],flush=True)
            prepare(tmp,medals,data,args.width,idx)
        for idx in range(13):
            print(f'MP4 {idx:02}',flush=True)
            encode(tmp,out,data,idx)
        build(data,out,bool(os.getenv('GOOGLE_TTS_KEY','').strip()))

if __name__=='__main__':main()
