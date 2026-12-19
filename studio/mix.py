import subprocess as sp,sys,wave,json
import numpy as np
n=int(sys.argv[1])
sr=24000
audio=np.zeros(sr*5*n)
durations=[]
for i in range(n):
    name=f'{i}.mp3'
    duration=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',name]))
    ratio=max(.95,duration/4.65)
    data=sp.check_output(['ffmpeg','-loglevel','error','-i',name,'-af',f'atempo={ratio},highpass=f=80','-ac','1','-ar',str(sr),'-f','f32le','-'])
    voice=np.frombuffer(data,dtype='<f4')
    durations.append(len(voice)/sr)
    offset=int(sr*(i*5+.18))
    audio[offset:offset+len(voice)]+=voice*.78/max(.01,np.max(abs(voice)))
    t=np.arange(sr*5)/sr
    chord=[[146.83,220,349.23],[116.54,174.61,293.66],[130.81,196,329.63],[110,164.81,261.63]][i%4]
    music=sum(.022*np.sin(2*np.pi*f*t+.45*np.sin(t*3))*np.sin(np.pi*t/5) for f in chord)
    for j,f in enumerate(chord):
        u=np.maximum(0,t-j*.24)
        music+=.047*np.exp(-2*u)*np.sin(2*np.pi*f*4*u)
    audio[i*sr*5:(i+1)*sr*5]+=music
json.dump(durations,open('times.json','w'))
with wave.open('mix.wav','wb') as w:
    w.setparams((1,2,sr,0,'NONE',''))
    w.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
