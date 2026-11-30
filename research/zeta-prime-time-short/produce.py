"""Portrait short: computed zeta ribbons under explicitly defined height maps.

defines: graph.riemann.video.prime_time.production
consumer: graph.riemann.video.prime_time.data
consumer: graph.riemann.video.prime_time.validation.math
publish: graph.riemann.video.prime_time.short
"""
from __future__ import annotations
import argparse, asyncio, hashlib, json, math, re, subprocess, wave
from functools import lru_cache
from pathlib import Path
import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'release'; OUT.mkdir(exist_ok=True)
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
W,H,FPS=1080,1920,24
BG='#08111f'; PANEL='#101f31'; FG='#edf2ff'; MUTED='#a8bdd1'
PINK='#f394df'; GOLD='#ffce7b'; CYAN='#7edbd7'
D=json.loads((ROOT/'data.json').read_text(encoding='utf-8'))
S=json.loads((ROOT.parent/'zeta-surface/surface-data.json').read_text(encoding='utf-8'))
O=json.loads((ROOT.parent/'zeta-surface/output-data.json').read_text(encoding='utf-8'))
PR=np.array(D['primes']); ZEROS=np.array(D['zeros'])
XT=np.array(D['primeRankMap']['t']); XQ=np.array(D['primeRankMap']['q'])
ANCH=np.array([[int(c[i:i+2],16) for i in (1,3,5)] for c in
              ['#244e9b','#1c9ec0','#52c7b0','#f2d96b','#f69745','#d93435']])
GMAX=np.max(S['gradient'])
SCENES=[
 dict(title='Zeta on prime time?', sub='A coordinate experiment • heights 1–101',
      voice='What happens if we give the zeta ribbons a prime based height scale? Here, gold marks prime heights, and pink marks numerical zeta zeros. We keep the complex values unchanged.'),
 dict(title='Change the ruler', sub='Same values. Same colors. Different heights.',
      voice='First, map each prime height to its position in the prime list, with straight interpolation between primes. Wide prime gaps compress more. Watch the ribbons move vertically, while their colors stay attached.'),
 dict(title='Do prime heights hit zero?', sub='Test the original function before aligning it',
      voice='There are twenty six primes, but twenty nine zeros in this window. None of the prime height samples is zero. The closest is fifty three, with magnitude about zero point zero seven two two.'),
 dict(title='We can force a match', sub='A constructed alignment — not a discovery',
      voice='We can also stretch the first twenty six zero heights onto the twenty six primes. The dots line up because we defined the mapping that way. Three zeros remain unpaired in the original window.'),
 dict(title='A useful visual comparison', sub='Spacing changes; the zeta values do not',
      voice='The result compares prime gaps with zero spacing. The changed slopes come from the new ruler. This is a reproducible visualization experiment, not a prime predictor. The samples and maps were independently checked in Julia.'),
]

@lru_cache(64)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/DejaVuSans-Bold.ttf' if bold else 'C:/Windows/Fonts/DejaVuSans.ttf',size)

def txt(dr,xy,s,size=32,fill=FG,bold=False,anchor=None):
    dr.text(xy,str(s),font=font(size,bold),fill=fill,anchor=anchor)

def wrap(dr,xy,s,width=930,size=33,fill=FG,gap=12):
    x,y=xy; line=''
    for word in s.split():
        new=(line+' '+word).strip()
        if dr.textlength(new,font=font(size))>width and line:
            txt(dr,(x,y),line,size,fill); y+=size+gap; line=word
        else: line=new
    if line: txt(dr,(x,y),line,size,fill); y+=size+gap
    return y

def color(g):
    # One fixed transfer function for all scenes and both height maps.
    u=np.sqrt(np.clip(np.asarray(g)/GMAX,0,1))
    return np.stack([np.interp(u,np.linspace(0,1,len(ANCH)),ANCH[:,i]) for i in range(3)],axis=-1).astype('uint8')

@lru_cache(3)
def mesh(forced=False):
    rows={float(S['t'][i]):(S['re'][i],S['im'][i],S['gradient'][i]) for i in range(0,len(S['t']),5)}
    for r in O['extraRows']:
        rows[r['t']]=(r['re'],r['im'],r['gradient'] if 'gradient' in r else r['grad'])
    ts=np.array(sorted(t for t in rows if not forced or ZEROS[0]<=t<=ZEROS[25]))
    r,iz,g=[np.array([rows[t][j] for t in ts]) for j in range(3)]
    radius=np.hypot(r,iz); factor=np.divide(np.arcsinh(radius),radius,out=np.ones_like(radius),where=radius>0)
    return ts,r*factor,iz*factor,g

def ease(a): return (1-math.cos(math.pi*np.clip(a,0,1)))/2

def ribbon(dr,box,progress,mode='raw',blend=1,forced=False,primes=True):
    x0,y0,x1,y1=box; cx=(x0+x1)/2; cy=(y0+y1)/2
    ts,x,z,g=mesh(forced)
    lo,hi=(ZEROS[0],ZEROS[25]) if forced else (1,101)
    az=.6+progress*1.5; ca,sa=math.cos(az),math.sin(az)
    bound=3.25
    def ht(t):
        raw=(np.asarray(t)-lo)/(hi-lo)
        if mode=='q': target=np.interp(t,XT,XQ)/26
        elif mode=='forced': target=(np.interp(t,ZEROS[:26],PR)-2)/99
        else: target=raw
        return raw*(1-blend)+target*blend
    def project(a,t,b):
        xx=ca*a+sa*b; depth=-sa*a+ca*b
        return np.stack((cx+xx/bound*(x1-x0)*.43,
                         y1-35-ht(t)*(y1-y0-70)+depth/bound*24,depth),axis=-1)
    cols=np.array(sorted(set(range(0,51,4))|{25,50}))
    pts=project(x[:,cols],ts[:,None],z[:,cols])
    quads=np.stack([pts[:-1,:-1],pts[1:,:-1],pts[1:,1:],pts[:-1,1:]],axis=2).reshape(-1,4,3)
    gg=(g[:-1,cols[:-1]]+g[1:,cols[:-1]]+g[1:,cols[1:]]+g[:-1,cols[1:]])/4
    rgb=color(gg).reshape(-1,3)
    # Pillow's native rasterizer must receive builtin numbers, not NumPy scalars.
    # Integer polygon coordinates also avoid near-degenerate fractional edges.
    polygon_points=np.rint(quads[:,:,:2]).astype(int).tolist()
    polygon_colors=rgb.tolist()
    for k in np.argsort(quads[:,:,2].mean(axis=1)).tolist():
        dr.polygon([tuple(v) for v in polygon_points[k]],fill=tuple(polygon_colors[k]))
    for j,cc,ww in [(0,'#c09e66',1),(50,'#ac99d9',1),(25,'#f7faff',3)]:
        pp=project(x[:,j],ts,z[:,j]); dr.line([tuple(v) for v in pp[:,:2].tolist()],fill=cc,width=ww)
    axis=project(np.zeros(2),np.array([lo,hi]),np.zeros(2))
    dr.line([tuple(v) for v in axis[:,:2].tolist()],fill='#526780',width=2)
    roots=ZEROS[:26] if forced else ZEROS
    for t in roots:
        px,py,_=project(0,t,0).tolist()
        dr.ellipse((px-5,py-5,px+5,py+5),fill=PINK)
    if primes and not forced:
        for row in D['primeSamples']:
            rr=math.hypot(row['re'],row['im']); ff=math.asinh(rr)/rr
            px,py,_=project(row['re']*ff,row['t'],row['im']*ff).tolist()
            dr.ellipse((px-5,py-5,px+5,py+5),outline=GOLD,width=2)
    # The ruler describes the final displayed coordinate only when fully mapped.
    ticks=[(lo,f'{lo:.1f}' if forced else '1'),(hi,f'{hi:.1f}' if forced else '101')]
    if mode=='q' and blend>.999: ticks=[(1,'0'),(PR[12],'13'),(101,'26')]
    elif mode=='forced' and blend>.999: ticks=[(lo,'2'),(ZEROS[12],'41'),(hi,'101')]
    elif not forced: ticks=[(1,'1'),(51,'51'),(101,'101')]
    for t,label in ticks:
        py=float(project(0,t,0)[1]); dr.line((x0+7,py,x0+18,py),fill=MUTED,width=2)
        txt(dr,(x0+35,py-13),label,23,MUTED)
    return project

def legend(dr,scene):
    dr.line((64,1395,1016,1395),fill='#2b415a',width=2)
    if scene==2:
        txt(dr,(64,1416),'INDEPENDENT NUMERICAL CHECK',27,CYAN)
        txt(dr,(64,1462),'101 integer samples • 50-digit mpmath + Julia',25,FG)
        txt(dr,(64,1500),'Agreement within 4.1 × 10⁻¹⁴ • finite floating-point evidence',23,MUTED)
        return
    txt(dr,(64,1416),'COLOR = original |ζ′(s)|',27,CYAN)
    for i in range(320):
        cc=color(GMAX*(i/319)**2)
        dr.line((640+i,1420,640+i,1442),fill=tuple(cc.tolist()))
    txt(dr,(640,1450),'low',22,MUTED); txt(dr,(962,1450),'high',22,MUTED,anchor='ra')
    txt(dr,(64,1462),'White: σ = ½    Pink: zeros    Gold: '+('target primes' if scene==3 else 'prime t'),25,FG)
    txt(dr,(64,1500),'Radial asinh scale • 0 ≤ σ ≤ 1 • '+('γ₁ ≤ t ≤ γ₂₆ in this view' if scene==3 else 't from 1 to 101'),23,MUTED)

def frame(scene,p,subtitle=''):
    im=Image.new('RGB',(W,H),BG); dr=ImageDraw.Draw(im)
    txt(dr,(64,58),'GRAPH2   /   PRIME-TIME EXPERIMENT',25,CYAN,True)
    txt(dr,(64,116),SCENES[scene]['title'],49,FG,True)
    txt(dr,(64,190),SCENES[scene]['sub'],28,MUTED)
    dr.rounded_rectangle((40,265,1040,1370),radius=28,fill=PANEL)
    if scene==0:
        txt(dr,(540,300),'(Re ζ(s), t, Im ζ(s))',35,FG,anchor='ma')
        ribbon(dr,(75,380,1005,1330),p)
        dr.rounded_rectangle((710,365,992,465),radius=16,fill='#20334a')
        txt(dr,(735,385),'26 primes',30,GOLD,True)
        txt(dr,(735,425),'29 zeros',30,PINK,True)
    elif scene in (1,4):
        txt(dr,(280,300),'ORIGINAL t',30,FG,True,anchor='ma')
        txt(dr,(800,300),'PRIME RANK q(t)',30,CYAN,True,anchor='ma')
        alpha=ease((p-.1)/.5) if scene==1 else 1
        ribbon(dr,(60,385,510,1295),p)
        ribbon(dr,(570,385,1020,1295),p,mode='q',blend=alpha)
        dr.line((540,350,540,1290),fill='#2b415a',width=2)
        txt(dr,(540,1310),'q(1) = 0; q(pₖ) = k; interpolate between anchors',26,CYAN,anchor='ma')
    elif scene==2:
        txt(dr,(540,300),'|ζ(½ + it)| at integer heights',34,FG,True,anchor='ma')
        xx0,xx1,yy0,yy1=145,980,440,1080
        vals=D['integerSamples']; ymax=5
        def pt(t,v): return (xx0+(t-1)/100*(xx1-xx0),yy1-v/ymax*(yy1-yy0))
        for v in range(6):
            yy=pt(1,v)[1]; dr.line((xx0,yy,xx1,yy),fill='#2a3c53',width=1)
            txt(dr,(xx0-20,yy),v,26,MUTED,anchor='rm')
        for t in [1,25,50,75,101]:
            px=pt(t,0)[0]; txt(dr,(px,1115),t,26,MUTED,anchor='ma')
        for row in vals:
            if row['t']>1+100*min(1,p*1.6): continue
            px,py=pt(row['t'],row['magnitude']); rad=7 if row['isPrime'] else 4
            dr.ellipse((px-rad,py-rad,px+rad,py+rad),fill=GOLD if row['isPrime'] else '#698096')
        # Numerical zeros are on the baseline, not at integer prime markers.
        for t in ZEROS:
            px,py=pt(t,0); dr.line((px,py-7,px,py+7),fill=PINK,width=3)
        px,py=pt(53,D['findings']['minimumPrimeSample']['magnitude'])
        dr.ellipse((px-15,py-15,px+15,py+15),outline=FG,width=2)
        dr.line((px,py-18,px+110,py-130),fill=FG,width=2)
        txt(dr,(px+25,py-190),'t = 53',31,GOLD,True)
        txt(dr,(px+25,py-145),'|ζ| ≈ 0.0722',29,FG)
        txt(dr,(540,1190),'Gold: primes   Gray: other integers',28,GOLD,anchor='ma')
        txt(dr,(540,1240),'Pink ticks: the 29 numerical zero heights',27,PINK,anchor='ma')
        txt(dr,(540,1300),'No prime-height sample is zero (tolerance 10⁻¹⁰).',26,FG,anchor='ma')
    else:
        txt(dr,(540,300),'Force h(γₖ) = pₖ for k = 1…26',34,FG,True,anchor='ma')
        alpha=ease((p-.05)/.5)
        project=ribbon(dr,(120,385,880,1285),p,mode='forced',blend=alpha,forced=True,primes=False)
        last_label=1300
        for k in range(26):
            yy=float(1250-(PR[k]-2)/99*830)
            label_y=min(yy,last_label-25);last_label=label_y
            # Same vertical bounds as ribbon (385+35 .. 1285-35).
            dr.line((920,yy,937,yy,950,label_y),fill=GOLD,width=2)
            txt(dr,(963,label_y),PR[k],20,GOLD,anchor='lm')
            if alpha>.999:
                a,b,_=project(0,ZEROS[k],0).tolist()
                dr.line((a+7,b,913,yy),fill='#544557',width=1)
        txt(dr,(540,1320),'Cropped to γ₁…γ₂₆. The last 3 zeros are unpaired.',24,PINK,anchor='ma')
    legend(dr,scene)
    dr.rounded_rectangle((40,1565,1040,1805),radius=24,fill='#14283b')
    wrap(dr,(75,1600),subtitle,920,34,FG,14)
    txt(dr,(64,1852),'NUMERICAL EXPLORATION • NOT A PRIME PREDICTOR',22,MUTED)
    txt(dr,(1015,1852),f'{scene+1:02d} / 05',23,CYAN,anchor='ra')
    dr.rectangle((0,1908,int(W*(scene+p)/5),1919),fill=CYAN)
    return im

async def prepare_audio():
    audio=OUT/'audio'; audio.mkdir(exist_ok=True)
    timeline=[]; chunks=[]; cursor=0
    for i,s in enumerate(SCENES):
        path=audio/f'{i+1:02d}.mp3'
        if not path.exists():
            await edge_tts.Communicate(s['voice'],voice='en-US-AvaNeural',rate='-4%').save(str(path))
        pcm=subprocess.check_output([FFMPEG,'-v','error','-i',str(path),'-f','f32le','-ac','1','-ar','48000','-'])
        a=np.frombuffer(pcm,dtype='<f4').copy()
        a*=min(2.0,.72/max(.01,float(np.max(abs(a)))))
        duration=math.ceil((len(a)/48000+1.4)*FPS)/FPS
        buff=np.zeros(round(duration*48000),np.float32); start=round(.7*48000);buff[start:start+len(a)]=a
        # Original quiet airy cue in the leading pause, never under narration.
        rng=np.random.default_rng(170+i); length=round(.5*48000)
        noise=rng.standard_normal(length); noise=np.convolve(noise,np.ones(23)/23,mode='same')
        cue=noise*np.sin(np.pi*np.linspace(0,1,length))**2
        cue*=.012/max(abs(cue));buff[:length]+=cue
        timeline.append(dict(index=i,start=cursor,duration=duration,voiceStart=cursor+.7,voiceDuration=len(a)/48000,**s))
        cursor+=duration;chunks.append(buff)
    merged=np.concatenate(chunks)
    with wave.open(str(OUT/'narration.wav'),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(merged,-1,1)*32767).astype('<i2').tobytes())
    caps=[]
    for s in timeline:
        sentences=re.split(r'(?<=[.!?])\s+',s['voice'])
        words=sum(len(x.split()) for x in sentences); now=s['voiceStart']
        for sentence in sentences:
            dt=s['voiceDuration']*len(sentence.split())/words
            caps.append(dict(start=now,end=now+dt,text=sentence,scene=s['index']));now+=dt
    (OUT/'timeline.json').write_text(json.dumps(dict(scenes=timeline,captions=caps,captionMethod='Approximate sentence timing weighted by word count'),indent=2)+'\n',encoding='utf-8')
    def stamp(x):
        ms=round(x*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    (OUT/'captions.en.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}' for i,c in enumerate(caps))+'\n',encoding='utf-8')
    print(json.dumps(dict(duration=cursor,scenes=len(timeline))),flush=True)

def render(stills=False):
    tl=json.loads((OUT/'timeline.json').read_text(encoding='utf-8')); scenes=tl['scenes']; caps=tl['captions']
    if stills:
        for i in range(5):
            c=[c for c in caps if c['scene']==i][1 if i!=4 else 0]
            frame(i,.75,c['text']).save(OUT/f'review-{i+1:02}.png')
        sheet=Image.new('RGB',(1080,768),BG)
        for i in range(5):
            thumb=Image.open(OUT/f'review-{i+1:02}.png').resize((216,384))
            sheet.paste(thumb,(i*216,0))
        sheet.crop((0,0,1080,384)).save(OUT/'contact-sheet.png')
        return
    duration=sum(s['duration'] for s in scenes); count=round(duration*FPS)
    cmd=[FFMPEG,'-y','-v','warning','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-i',str(OUT/'narration.wav'),'-vf','format=yuv420p',
         '-c:v','libx264','-preset','fast','-crf','21','-threads','6',
         '-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-b:a','192k','-ar','48000',
         '-movflags','+faststart','-t',str(duration),str(OUT/'graph2-zeta-prime-time-short.mp4')]
    with (OUT/'render.log').open('w') as log:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log)
        try:
            for n in range(count):
                t=n/FPS;s=next(s for s in reversed(scenes) if t>=s['start']-1e-6)
                p=(t-s['start'])/s['duration']; cap=next((c['text'] for c in caps if c['start']<=t<c['end']),s['sub'])
                proc.stdin.write(frame(s['index'],p,cap).tobytes())
                if n%(FPS*10)==0:print(f'Rendered {n/FPS:.0f}/{duration:.1f} seconds',flush=True)
        finally:proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('ffmpeg failed; see render.log')
    print('Render complete',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['audio','stills','render']);args=parser.parse_args()
    if args.action=='audio':asyncio.run(prepare_audio())
    else:render(args.action=='stills')
