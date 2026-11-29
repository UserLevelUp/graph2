"""Deterministic scientific frames for the Graph2 zeta explainer.

consumer: graph.riemann.surface.outputdata
publish: graph.riemann.video.animation

The scientific shapes are evaluated-data meshes, not generative video. Camera
aspect ratios are stretched, and white traces / root markers are foreground
guides. Video mesh: existing t grid at step .25, sigma step .04 plus .5, and
all 29 independently refined root-height rows. Original data are not changed.
"""
from __future__ import annotations
import argparse, hashlib, json, math, subprocess, sys, time
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/'zeta-surface'
W,H=1920,1080
BG='#08111f'; PANEL='#111f31'; FG='#e5edf8'; MUTED='#a6bad2'
CYAN='#7edbd7'; PINK='#f394df'; AMBER='#ffbf73'; PURPLE='#c7a5ff'
ANCHORS=np.array([[int(c[i:i+2],16) for i in (1,3,5)] for c in ['#244e9b','#1c9ec0','#52c7b0','#f2d96b','#f69745','#d93435']])
D=json.loads((DATA/'surface-data.json').read_text(encoding='utf-8'))
OUT=json.loads((DATA/'output-data.json').read_text(encoding='utf-8'))
SIG=np.array(D['sigma']); T=np.array(D['t']); GMAX=float(np.max(D['gradient']))
G=np.array(D['gradient']); RE=np.array(D['re']); IM=np.array(D['im'])
COLS=sorted(set(list(range(0,len(SIG),2))+[25]))
PALETTE=np.stack([np.interp(np.linspace(0,1,256),np.linspace(0,1,len(ANCHORS)),ANCHORS[:,i]) for i in range(3)],axis=1)

@lru_cache(80)
def font(size=30,bold=False,math_symbols=False):
    if math_symbols:return ImageFont.truetype('C:/Windows/Fonts/DejaVuSans-Bold.ttf' if bold else 'C:/Windows/Fonts/DejaVuSans.ttf',size)
    return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',size)

def text(draw,xy,value,size=30,fill=FG,bold=False,anchor=None):
    draw.text(xy,str(value),font=font(size,bold,any(c in str(value) for c in '∇⇔⇒◆')),fill=fill,anchor=anchor)

def wrapped(draw,xy,value,width,size=30,fill=MUTED,line=1.38,bold=False):
    x,y=xy; words=str(value).split(); lines=[]; current=''
    for word in words:
        trial=(current+' '+word).strip()
        if draw.textlength(trial,font=font(size,bold))>width and current:
            lines.append(current);current=word
        else:current=trial
    if current:lines.append(current)
    for value in lines:text(draw,(x,y),value,size,fill,bold);y+=size*line
    return y

def color(g,mode='hue'):
    raw=np.asarray(g,dtype=float); idx=np.clip(np.rint(raw/GMAX*255).astype(int),0,255)
    rgb=PALETTE[idx]; brightness=.35+.65*2/np.pi*np.arctan(raw)
    if mode=='combined':rgb=rgb*brightness[...,None]
    elif mode=='gray':rgb=np.repeat((255*brightness)[...,None],3,axis=-1)
    return np.clip(np.rint(rgb),0,255).astype('uint8')

def base(title,chapter=1,total=10,tag='COMPUTED ZETA DATA'):
    im=Image.new('RGB',(W,H),BG);dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((42,35,1878,1045),28,outline='#233650',width=2)
    text(dr,(82,63),'GRAPH2  /  ZETA IN SPACE',23,CYAN,True)
    text(dr,(1838,63),f'{chapter:02d} / {total:02d}',23,MUTED,anchor='ra')
    text(dr,(82,103),title,44,FG,True)
    text(dr,(82,169),tag,20,MUTED)
    dr.line((82,207,1838,207),fill='#263a53',width=2)
    dr.rounded_rectangle((1250,243,1840,944),20,fill=PANEL)
    text(dr,(83,992),'Mark Noon  ·  Graph2  ·  AI-assisted exploration',22,MUTED)
    text(dr,(1838,992),'Reproducible data • scope disclosed',22,MUTED,anchor='ra')
    return im,dr

def panel(dr,heading,lines,formula=None):
    y=278;text(dr,(1284,y),heading,28,CYAN,True);y+=62
    if formula:
        for line in formula:
            text(dr,(1284,y),line,31,FG,True);y+=50
        y+=20
    for item in lines:
        if isinstance(item,tuple):value,fill=item
        else:value,fill=item,MUTED
        y=wrapped(dr,(1284,y),value,520,29,fill)+24

def legend(dr,x=100,y=903,width=1080,mode='hue'):
    for i in range(width):
        c=tuple(color(i/(width-1)*GMAX,mode).tolist());dr.line((x+i,y,x+i,y+18),fill=c)
    text(dr,(x,y+27),'0  ·  slower local change',22,MUTED)
    text(dr,(x+width,y+27),f'{GMAX:.2f}  ·  faster local change',22,MUTED,anchor='ra')
    text(dr,(x,y-38),'Color = |ζ′(σ + it)|  ·  fixed scale in every scene',24,FG)

@lru_cache(16)
def rows(lo=1.,hi=101.,detail=False):
    stride=1 if detail else 5
    indices=np.flatnonzero((T>=lo)&(T<=hi))[::stride]
    merged={float(T[i]):(RE[i],IM[i],G[i]) for i in indices}
    for p in OUT['extraRows']:
        if lo<=p['t']<=hi:merged[p['t']]=(np.array(p['re']),np.array(p['im']),np.array(p['gradient']))
    ts=np.array(sorted(merged));rs=np.stack([merged[t][0] for t in ts]);ims=np.stack([merged[t][1] for t in ts]);gs=np.stack([merged[t][2] for t in ts])
    return ts,rs,ims,gs

def radial(re,im,scale='asinh'):
    r=np.hypot(re,im)
    f=np.divide(np.arcsinh(r),r,out=np.ones_like(r),where=r>0) if scale=='asinh' else np.ones_like(r)
    return re*f,im*f

def geometry(im,dr,p=0,lo=1,hi=101,scale='asinh',gmode='hue',sheet=True,neighbors=False,section=None):
    ts,re,iz,g=rows(float(lo),float(hi),hi-lo<10)
    xx,zz=radial(re,iz,scale);cols=COLS if sheet else [20,25,30]
    bound=max(.5,float(np.max(np.abs(xx[:,cols]))),float(np.max(np.abs(zz[:,cols]))))*1.05
    az=.6+2*np.pi*p;el=.13+.05*np.sin(2*np.pi*p)
    ca,sa=np.cos(az),np.sin(az);ce,se=np.cos(el),np.sin(el)
    def project(x,t,z):
        x=np.asarray(x)/bound*.82;z=np.asarray(z)/bound*.82;y=((np.asarray(t)-lo)/(hi-lo)*2-1)*1.18
        sx=ca*x+sa*z;depth=-sa*x+ca*z;sy=ce*y-se*depth;dz=se*y+ce*depth
        return np.stack((635+sx*350,552-sy*257,dz),axis=-1)
    # Perspective is orthographic with explicitly stretched t axis.
    if sheet:
        vx=xx[:,COLS];vz=zz[:,COLS];vt=np.broadcast_to(ts[:,None],vx.shape)
        pts=project(vx,vt,vz)
        quads=np.stack([pts[:-1,:-1],pts[1:,:-1],pts[1:,1:],pts[:-1,1:]],axis=2).reshape(-1,4,3)
        gg=(g[:-1,COLS[:-1]]+g[1:,COLS[:-1]]+g[1:,COLS[1:]]+g[:-1,COLS[1:]])/4
        rgb=color(gg,gmode).reshape(-1,3);order=np.argsort(quads[:,:,2].mean(axis=1))
        for k in order:dr.polygon([tuple(q) for q in quads[k,:,:2]],fill=tuple(rgb[k]))
        for j,c in [(0,'#ffcf7d'),(50,'#beafff')]:
            line=project(xx[:,j],ts,zz[:,j]);dr.line([tuple(q) for q in line[:,:2]],fill=c,width=2)
    axis=project(np.zeros(2),np.array([lo,hi]),np.zeros(2))
    for a in np.linspace(0,.96,25):
        v=axis[0,:2]*(1-a)+axis[1,:2]*a;u=axis[0,:2]*(1-a-.02)+axis[1,:2]*(a+.02);dr.line([tuple(v),tuple(u)],fill='#58728f',width=2)
    for j,c,width in [(25,'#ffffff',5)]+([(20,'#8be4f2',3),(30,'#e1a5f4',3)] if neighbors else []):
        line=project(xx[:,j],ts,zz[:,j]);dr.line([tuple(q) for q in line[:,:2]],fill=c,width=width)
    if section is not None:
        row=OUT['extraRows'][section];a,b=radial(np.array(row['re']),np.array(row['im']),scale);line=project(a,np.full(len(a),row['t']),b);dr.line([tuple(q) for q in line[:,:2]],fill='#ffe3ac',width=5)
    for root in OUT['roots']:
        if lo<=root['t']<=hi:
            a,b=radial(np.array(root['re']),np.array(root['im']),scale);q=project(a,root['t'],b);x,y=q[:2]
            dr.ellipse((x-7,y-7,x+7,y+7),fill=PINK,outline='#ffffff',width=2)
    # Simple readable axis labels and height ticks, without fabricated exact axes.
    dr.line((138,float(axis[0,1]),138,float(axis[1,1])),fill='#46647f',width=2)
    text(dr,(190,248),'t ↑',25,FG)
    for t in np.linspace(lo,hi,6):
        y=float(project(0,t,0)[1]);dr.line((131,y,145,y),fill=MUTED,width=2);text(dr,(121,y-12),f'{t:.1f}' if hi-lo<10 else f'{t:g}',22,MUTED,anchor='ra')
    text(dr,(190,807),'Re ζ →',23,MUTED);text(dr,(1070,807),'← Im ζ',23,MUTED,anchor='ra')
    text(dr,(190,837),'Radial asinh scale' if scale=='asinh' else 'Raw complex-output scale',22,CYAN)
    text(dr,(1180,837),'White: σ = ½',22,FG,anchor='ra')

def input_map(dr,box=(130,670,1160,858),lo=1,hi=101):
    x0,y0,x1,y1=box
    sub=np.flatnonzero((T>=lo)&(T<=hi))[::2];rgb=color(G[sub]);a=Image.fromarray(rgb[::-1]).resize((x1-x0,y1-y0),Image.Resampling.NEAREST)
    # Caller pastes the small color plane; explicit helper returns it.
    return a

def overview_frame(progress,phase,title='Zeta itself, winding through space',chapter=1,total=10):
    im,dr=base(title,chapter,total)
    geometry(im,dr,phase)
    panel(dr,'ONE FUNCTION. TWO OUTPUTS.',[('The surface comes from zeta itself.',FG),'Sampled across σ from 0 to 1.','White follows the critical line. Pink marks numerically checked zeros.','Radial compression reveals detail; raw coordinates remain available.'],['X = Re ζ(σ + it)','Y = t','Z = Im ζ(σ + it)'])
    legend(dr);return im

@lru_cache(1)
def history_assets():
    """Our computed examples of established views, not historical screenshots."""
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import hsv_to_rgb
    outputs=[]
    for kind in ('contours','phase','magnitude'):
        fig=Figure(figsize=(5.2,2.65),dpi=100,facecolor=BG);canvas=FigureCanvasAgg(fig)
        ax=fig.add_subplot(111,projection='3d' if kind=='magnitude' else None,facecolor=BG)
        if kind=='contours':
            ax.contour(SIG,T,RE,levels=[0],colors=[CYAN],linewidths=.8)
            ax.contour(SIG,T,IM,levels=[0],colors=[AMBER],linewidths=.8)
            ax.axvline(.5,color='white',linewidth=.8,linestyle='--')
            ax.set_xlim(0,1);ax.set_ylim(1,101)
        elif kind=='phase':
            phase=(np.angle(RE+1j*IM)+np.pi)/(2*np.pi)
            rgb=hsv_to_rgb(np.stack([phase,np.full_like(phase,.72),np.full_like(phase,.8)],axis=-1))
            ax.imshow(rgb,extent=[0,1,1,101],origin='lower',aspect='auto',interpolation='nearest')
            ax.axvline(.5,color='white',linewidth=.8,linestyle='--')
        else:
            ss,tt=np.meshgrid(SIG[::2],T[::10]);magnitude=np.hypot(RE[::10,::2],IM[::10,::2])
            ax.plot_surface(ss,tt,magnitude,cmap='magma',linewidth=0,antialiased=False,rcount=200,ccount=26)
            ax.set_zlabel('|ζ|',color=FG,labelpad=0);ax.view_init(25,-59);ax.set_box_aspect((1,2,1))
            for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:axis.pane.fill=False
        ax.set_xlabel('σ',color=FG,labelpad=0);ax.set_ylabel('t',color=FG,labelpad=0)
        ax.set_xticks([0,.5,1]);ax.set_yticks([1,51,101]);ax.tick_params(colors=MUTED,labelsize=9,pad=1)
        for spine in ax.spines.values():spine.set_color('#29405a')
        fig.subplots_adjust(left=.09,right=.97,bottom=.16,top=.98)
        canvas.draw();outputs.append(Image.fromarray(np.asarray(canvas.buffer_rgba())[:,:,:3].copy()))
    return tuple(outputs)

def history_frame(progress,phase,title='Earlier views, connected in a new instrument',chapter=2,total=11):
    im,dr=base(title,chapter,total,tag='ESTABLISHED VISUAL METHODS • FRESHLY COMPUTED EXAMPLES')
    assets=history_assets();boxes=[(97,256),(668,256),(97,585),(668,585)]
    names=['Component zero contours','Phase colors in the input plane','Height = |ζ| over (σ, t)','Output view: (Re ζ, t, Im ζ)']
    for i,((x,y),name) in enumerate(zip(boxes,names)):
        active=min(3,int(progress*4))==i
        dr.rounded_rectangle((x-7,y-8,x+526,y+315),12,outline=CYAN if active else '#29405a',width=2)
        text(dr,(x+7,y+3),name,23,FG,True)
        if i==0:
            text(dr,(x+25,y+31),'Re ζ = 0',17,CYAN,True);text(dr,(x+215,y+31),'Im ζ = 0',17,AMBER,True)
            im.paste(assets[i].resize((520,250),Image.Resampling.LANCZOS),(x,y+58))
        elif i<3:im.paste(assets[i],(x,y+43))
        else:
            inset=Image.new('RGB',(W,H),BG);di=ImageDraw.Draw(inset);geometry(inset,di,phase)
            crop=inset.crop((270,218,1010,829)).resize((325,267),Image.Resampling.LANCZOS)
            im.paste(crop,(x+92,y+36))
    panel(dr,'BUILDING ON PRIOR WORK',[('Contours separate real and imaginary conditions.',FG),'Phase color reveals the argument of a complex value.','Magnitude surfaces retain size, while output geometry retains both components.','Sources: NIST DLMF §25.3; Wegert (2010); Stopple, UCSB.','These are comparisons, not claims of historical priority.'])
    text(dr,(100,939),'Same sampled domain: 0 ≤ σ ≤ 1, 1 ≤ t ≤ 101',23,MUTED)
    return im

def geometry_frame(progress,phase,title='From a complex value to a spatial point',chapter=2,total=10):
    im,dr=base(title,chapter,total)
    geometry(im,dr,phase,scale='raw' if progress<.5 else 'asinh')
    panel(dr,'INPUTS AND OUTPUTS',[('σ and t locate the input.',FG),'Ribbons join neighboring σ curves; they are not individual prime strands.','Re ζ and Im ζ form the two radial coordinates.','The ½ is an input coordinate, not a constant output value.'],['s = σ + it','ζ(s) = u + iv','Point = (u, t, v)'])
    legend(dr);return im

def coloring_frame(progress,phase,title='Color measures how quickly zeta changes',chapter=3,total=10):
    mode='hue' if progress<.56 else 'gray' if progress<.75 else 'combined'
    im,dr=base(title,chapter,total,tag='ANALYTIC DERIVATIVES • SHARED SCALE')
    geometry(im,dr,phase,gmode=mode)
    labels={'hue':'HUE','gray':'GRAYSCALE','combined':'HUE × GRAYSCALE'}
    panel(dr,labels[mode],[('Cool colors: smaller |ζ′|.',FG),('Warm colors: larger |ζ′|.',FG),'Brightness b = 0.35 + 0.65 × (2/π) atan(|ζ′|).','Colors use original input coordinates. Compression does not change them.'],['ζ′ = a + ib','∇ Im ζ = (b, a)','|∇ Im ζ| = |ζ′|'])
    legend(dr,mode=mode);return im

def zeros_frame(progress,phase,title='Inspect the critical line, one zero at a time',chapter=4,total=10):
    index=[0,4,14,28][min(3,int(progress*4))];root=OUT['roots'][index]
    lo=max(1,root['t']-2.5);hi=min(101,root['t']+2.5)
    im,dr=base(title,chapter,total,tag='INDEPENDENT ROOT REFINEMENT • FINITE NUMERICAL EVIDENCE')
    geometry(im,dr,phase,lo,hi,scale='raw',neighbors=True,section=index)
    h=root['hardy']
    panel(dr,f'ZERO {index+1} OF 29',[f"t ≈ {root['t']:.10f}",f"Re ζ ≈ {root['re']:.2e}",f"Im ζ ≈ {root['im']:.2e}",'Hardy Z changes sign on the two sides in this numerical check.','This is not an interval certificate.'],[f"σ ≈ {root['sigma']:.16f}",f"|ζ| ≈ {root['residual']:.2e}"])
    legend(dr);return im

def compression_frame(progress,phase,title='Reveal detail without moving the zeros',chapter=5,total=10):
    raw=progress<.45
    im,dr=base(title,chapter,total,tag='REVERSIBLE RADIAL DISPLAY TRANSFORM')
    geometry(im,dr,phase,scale='raw' if raw else 'asinh')
    panel(dr,'RAW RADIUS' if raw else 'COMPRESSED RADIUS',[('The phase stays the same.',FG),'Large radii shrink more than small ones.','The map is reversible and preserves zero locations.','Lengths and visual slopes change. Colors still use the original |ζ′|.'],['r = |ζ|','r_display = asinh(r)','r = sinh(r_display)'])
    legend(dr);return im

def proof_frame(progress,phase,title='What can we prove about this picture?',chapter=6,total=10):
    im,dr=base(title,chapter,total,tag='ELEMENTARY IDENTITIES • NOT A NEW NUMBER-THEORETIC PROOF')
    if progress>.38:
        text(dr,(112,259),'EXTERNAL FORMAL RESULT',26,CYAN,True)
        text(dr,(112,308),'Nontrivial ζ(s) = 0  ⇒  Re(s) = ½',38,FG,True)
        entries=[('20 November 2026','Levent Alpöge + Claude','Proof announcement: alpo.ge/remark.pdf'),('21 November 2026','Lean community and Mathlib','Formal certification statement'),('Independent verification','Andrew Sutherland · MIT','math.mit.edu/~drew/grh/')]
        for i,(date,who,what) in enumerate(entries):
            y=389+i*151;dr.rounded_rectangle((103,y,1192,y+131),14,fill='#111f31',outline='#29405a',width=2);text(dr,(127,y+15),date,24,CYAN,True);text(dr,(127,y+49),who,29,FG,True);text(dr,(127,y+90),what,23,MUTED)
        panel(dr,'ATTRIBUTION AND SCOPE',[('The external proof constrains the locations of nontrivial zeros.',FG),'We have not rebuilt its formal proof locally.','Our mesh is computed independently. The theorem does not prescribe its colors.','Full source links and provenance accompany this video.'])
        text(dr,(103,903),'leanprover-community.github.io/blog/posts/riemann-hypothesis/',24,MUTED)
        return im
    statements=[('1  Output geometry','ζ = u + iv','r² = u² + v²','r = 0  ⇔  u = v = 0  ⇔  ζ = 0'),('2  Compression','r_display = asinh(r)','asinh is strictly increasing','r_display = 0  ⇔  r = 0'),('3  Derivative color','ζ′ = a + ib','∂σ Im ζ = b,   ∂t Im ζ = a','|∇ Im ζ| = √(a² + b²) = |ζ′|')]
    active=min(2,int(progress*3))
    for i,(head,a,b,c) in enumerate(statements):
        top=257+i*203;dr.rounded_rectangle((95,top,1194,top+178),16,fill='#142b3b' if i==active else '#101d2d',outline=CYAN if i==active else '#263b51',width=2)
        text(dr,(122,top+17),head,27,CYAN,True);text(dr,(122,top+60),a,31,FG,True);text(dr,(122,top+104),b,29,FG);text(dr,(122,top+143),c,25,MUTED)
    panel(dr,'WHAT THESE PROOFS DO',[('They justify the display mapping.',FG),'They do not establish an exhaustive zero count.','They do not turn a finite prime approximation into an exact detector.','The external RH theorem is a separate mathematical result.'])
    text(dr,(100,912),'Valid wherever ζ is analytic; the displayed domain avoids its pole.',25,MUTED)
    return im

def external_frame(progress,phase,title='How the external theorem enters the display',chapter=7,total=10):
    im,dr=base(title,chapter,total,tag='SOURCE ATTRIBUTION • THEOREM CONSEQUENCE')
    geometry(im,dr,phase)
    panel(dr,'THE LOGICAL CONNECTION',[('The external RH result restricts nontrivial zeros to σ = ½.',FG),'Our surface illustrates that conclusion using independently computed values.','The proof supplies no new color rule and no one-to-one zero–prime labels.','The pinned Lean source is documented; this video is not a local rerun of its proof kernel.'],['ζ(s) = 0','⇒ Re(s) = ½'])
    text(dr,(100,910),'Source provenance and validation remain separate from the rendering.',24,MUTED)
    return im

def xy(dr,x,y,rect,xr,yr):
    x0,y0,x1,y1=rect
    return x0+(np.asarray(x)-xr[0])/(xr[1]-xr[0])*(x1-x0),y1-(np.asarray(y)-yr[0])/(yr[1]-yr[0])*(y1-y0)

def chart_axes(dr,rect,xr,yr,xticks,yticks,xlabel,ylabel):
    x0,y0,x1,y1=rect;dr.rectangle(rect,fill='#0c1727')
    for x in xticks:
        a,_=xy(dr,x,0,rect,xr,yr);dr.line((a,y0,a,y1),fill='#263e56',width=1);text(dr,(a,y1+15),f'{x:g}',21,MUTED,anchor='ma')
    for y in yticks:
        _,b=xy(dr,0,y,rect,xr,yr);dr.line((x0,b,x1,b),fill='#263e56',width=1);text(dr,(x0-13,b),f'{y:g}',21,MUTED,anchor='rm')
    text(dr,((x0+x1)/2,y1+49),xlabel,24,MUTED,anchor='ma');text(dr,(x0,y0-47),ylabel,26,FG,True)

def primes_frame(progress,phase,title='Zeros contribute to the prime-power staircase',chapter=8,total=10):
    im,dr=base(title,chapter,total,tag='CLASSICAL EXPLICIT FORMULA • A FINITE APPROXIMATION')
    p=OUT['primes'];k=[0,5,10,29][min(3,int(progress*4))];detail=progress>.82
    xr=(90,100) if detail else (2,100);yr=(88,96) if detail else (-8.4,3.2)
    rect=(155,300,1190,730);chart_axes(dr,rect,xr,yr,list(range(90,101,2)) if detail else [2,20,40,60,80,100],[88,90,92,94,96] if detail else [-8,-6,-4,-2,0,2],'Arithmetic cutoff x  (not zero height t)','Weighted count ψ' if detail else 'ψ(x) − x: subtract x to reveal oscillations')
    xx=[0];yy=[0.]
    for n in range(1,101):xx.extend([n,n]);yy.extend([p['integerPsi'][n-1],p['integerPsi'][n]])
    xx=np.array(xx);yy=np.array(yy)-(0 if detail else xx);mask=(xx>=xr[0])&(xx<=xr[1]);a,b=xy(dr,xx[mask],yy[mask],rect,xr,yr);dr.line(list(zip(a,b)),fill=CYAN,width=3)
    x=np.array(p['x']);v=np.array(p['approximations'][str(k)])-(0 if detail else x);mask=(x>=xr[0])&(x<=xr[1]);a,b=xy(dr,x[mask],v[mask],rect,xr,yr);dr.line(list(zip(a,b)),fill=PURPLE,width=4)
    for j in p['jumps']:
        if xr[0]<=j['n']<=xr[1]:
            a,b=xy(dr,j['n'],j['atPsi0']-(0 if detail else j['n']),rect,xr,yr)
            if j['exponent']==1:dr.ellipse((a-6,b-6,a+6,b+6),fill=PINK)
            else:dr.polygon([(a,b-8),(a+8,b),(a,b+8),(a-8,b)],fill=AMBER)
    text(dr,(170,817),'—  Exact ψ',24,CYAN);text(dr,(420,817),f'—  {k} zero pairs',24,PURPLE);text(dr,(775,817),'●  Prime',24,PINK);dr.polygon([(984,824),(992,832),(984,840),(976,832)],fill=AMBER);text(dr,(1005,817),'Higher power',24,AMBER)
    error=next(e for e in p['errors'] if e['pairs']==k)
    panel(dr,f'{k} CONJUGATE ZERO PAIRS',[('25 primes and 10 higher prime powers through 100.',FG),'Each pᵏ contributes log(p). ψ₀ takes the midpoint at a jump.',f"Measured RMS error: {error['halfIntegerRmse']:.4f} at 98 half-integers.",'A finite sum can ring and overshoot. It is not an instant prime test.'],['ψ₀(x) ≈ baseline','− 2 Re Σ x^ρ / ρ'])
    text(dr,(100,875),'baseline = x − log(2π) − ½ log(1 − x⁻²)',24,FG)
    text(dr,(100,915),'Prime locations: independent integer sieve. Zero sum: no fit to those locations.',23,MUTED)
    return im

def scale_frame(progress,phase,title='What survives at higher scales?',chapter=9,total=10):
    im,dr=base(title,chapter,total,tag='EXACT GEOMETRY • ACCURACY MUST BE REVALIDATED')
    scale_path=ROOT/'math'/'scale-check.json'
    if scale_path.exists() and progress>.13:
        evidence=json.loads(scale_path.read_text(encoding='utf-8'))
        groups=evidence['groups'];rect=(153,319,1180,738);xr=(2,4.02);yr=(-14,26)
        chart_axes(dr,rect,xr,yr,[math.log10(g['t']) for g in groups],[-12,-6,0,6,12,18,24],'Height t (logarithmic spacing)','Maximum |computed ζ − reference ζ|')
        # Replace numeric log-coordinate tick labels with actual tested heights.
        dr.rectangle((100,742,1220,781),fill=BG)
        for g in groups:
            x,_=xy(dr,math.log10(g['t']),0,rect,xr,yr);text(dr,(x,751),f"{g['t']:,.0f}",22,MUTED,anchor='ma')
        dr.rectangle((85,299,142,749),fill=BG)
        for e in [-12,-6,0,6,12,18,24]:
            _,y=xy(dr,2,e,rect,xr,yr);text(dr,(141,y),f'10^{e}',20,MUTED,anchor='rm')
        for method,c in [('fixed128',PINK),('doubled',CYAN)]:
            values=np.array([g['methods'][method]['errors']['zeta']['maxAbsoluteError'] for g in groups]);xs=np.array([math.log10(g['t']) for g in groups]);a,b=xy(dr,xs,np.log10(values),rect,xr,yr);dr.line(list(zip(a,b)),fill=c,width=4)
            for u,v in zip(a,b):dr.ellipse((u-7,v-7,u+7,v+7),fill=c)
        text(dr,(170,833),'—  Fixed N = 128',25,PINK);text(dr,(587,833),'—  Increased N at higher t',25,CYAN)
        panel(dr,'SPARSE PROBES, NOT A SURVEY',[('Five σ values at each tested height.',FG),'σ = 0, ¼, ½, ¾, 1','Compared with 50-digit reference calculations.','At t = 10,000 and N = 5,064: max |ζ error| = 4.56 × 10⁻¹⁰.','The mesh and zero count at higher heights remain unvalidated.'])
        text(dr,(100,914),'20 points total · finite empirical errors, not certified bounds',25,MUTED)
        return im
    cards=[('Geometry','r = |ζ| and the zero-preserving compression remain exact identities.','EXACT'),('Numerical evaluation','Increase precision and series terms; compare independent evaluations.','MEASURE'),('Sampling','Smaller features need finer sampling. A coarse mesh can miss a crossing.','RESOLVE'),('Prime reconstruction','Higher zero cutoffs add finer oscillations. Finite tails still matter.','BOUND')]
    active=min(3,int(progress*4))
    for i,(title_,body,label) in enumerate(cards):
        y=255+i*153;dr.rounded_rectangle((100,y,1195,y+132),14,fill='#143042' if i==active else '#101d2c',outline=CYAN if i==active else '#29405a',width=2);text(dr,(125,y+16),title_,27,FG,True);wrapped(dr,(125,y+57),body,800,25,MUTED);text(dr,(1165,y+22),label,22,CYAN,True,anchor='ra')
    panel(dr,'PROMISE AND LIMIT',[('The equations extend; a fixed rendering budget does not.',FG),'A larger-height sample check is evidence at those points only.','No image excludes every unseen off-line zero.','Test evaluation, step size and omitted tails separately.'])
    return im

def novelty_frame(progress,phase,title='What this project adds',chapter=10,total=10):
    im,dr=base(title,chapter,total,tag='REPRODUCIBLE VISUAL INTEGRATION • NO CLAIM OF A NEW THEOREM')
    geometry(im,dr,phase)
    panel(dr,'THE CONTRIBUTION',[('Linked output geometry, input coordinates and numerical evidence.',FG),'Inspect a root, then see its contribution to the arithmetic comparison.','Fixed derivative colors make views comparable.','Zeta, domain coloring and explicit formulas are established mathematics.'])
    text(dr,(100,911),'Useful for teaching, inspection and generating questions—not replacing proof.',24,MUTED)
    return im

def outro_frame(progress,phase,title='Explore, reproduce, and challenge the picture',chapter=11,total=11):
    im,dr=base(title,chapter,total,tag='OPEN PROJECT • REPRODUCIBLE EVIDENCE')
    geometry(im,dr,phase)
    panel(dr,'CONTINUE THE EXPLORATION',[('github.com/UserLevelUp/graph2',FG),'Launch Graph2 → Zeta 3D surface.','Mark Noon — human co-creator and research direction.','AI tools assisted implementation, analysis and production.','Inspect the data, residuals, references and limitations.'],['git remote -v'])
    text(dr,(100,911),'Graph2  ·  graph/zeta-spiral-versions-20261129',24,MUTED)
    return im

SCENES={'overview':overview_frame,'history':history_frame,'geometry':geometry_frame,'coloring':coloring_frame,'zeros':zeros_frame,'compression':compression_frame,'proof':proof_frame,'external':external_frame,'primes':primes_frame,'scale':scale_frame,'novelty':novelty_frame,'outro':outro_frame}

def chapter_config(identifier,script=None):
    if script and script.exists():
        raw=json.loads(script.read_text(encoding='utf-8'));chapters=raw.get('chapters',raw) if isinstance(raw,dict) else raw
        for i,c in enumerate(chapters):
            if str(c.get('id'))==identifier:return c,i+1,len(chapters)
    return {'id':identifier,'visualkind':identifier},list(SCENES).index(identifier)+1 if identifier in SCENES else 1,len(SCENES)

def render_frame(kind,p,phase,title=None,chapter=1,total=11):
    fn=SCENES.get(kind,overview_frame);kw={'chapter':chapter,'total':total}
    if title:kw['title']=title
    return fn(p,phase,**kw)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--chapter',default='overview');ap.add_argument('--kind');ap.add_argument('--duration',type=float,default=12);ap.add_argument('--fps',type=int,default=24);ap.add_argument('--out');ap.add_argument('--script',default=str(ROOT/'script.json'));ap.add_argument('--stills',action='store_true');ap.add_argument('--preview',action='store_true');args=ap.parse_args()
    ROOT.joinpath('renders').mkdir(exist_ok=True,parents=True)
    c,index,total=chapter_config(args.chapter,Path(args.script));kind=args.kind or c.get('visual_kind',c.get('visualkind',c.get('visualKind',c.get('visual','overview'))));title=c.get('title');duration=args.duration
    if args.stills:
        results=[]
        script=Path(args.script)
        if script.exists():
            chapters=json.loads(script.read_text(encoding='utf-8'))['chapters']
            for i,ch in enumerate(chapters):
                k=ch['visual_kind'];p=ROOT/'renders'/f'preview-{k}.png';render_frame(k,.56,.08,ch.get('title'),chapter=i+1,total=len(chapters)).save(p);results.append(str(p))
        else:
            for k in SCENES:
                p=ROOT/'renders'/f'preview-{k}.png';render_frame(k,.56,.08,chapter=list(SCENES).index(k)+1,total=len(SCENES)).save(p);results.append(str(p))
        print(json.dumps({'stills':results}));return
    out=Path(args.out) if args.out else ROOT/'renders'/f'{args.chapter}.mp4';out.parent.mkdir(exist_ok=True,parents=True)
    if args.preview:
        render_frame(kind,.4,.1,title,index,total).save(out.with_suffix('.png'));print(out.with_suffix('.png'));return
    exe=imageio_ffmpeg.get_ffmpeg_exe();cmd=[exe,'-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(args.fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
    log=out.with_suffix('.ffmpeg.log');start=time.monotonic();frames=round(duration*args.fps)
    # Scientific geometry updates at 12 fps; repeated frames preserve all exact
    # scene coordinates instead of using synthetic intermediate geometry.
    last_key=None;last_bytes=None
    with log.open('wb') as stderr:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=stderr,stdout=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for i in range(frames):
                progress=i/max(1,frames-1);step=int(i/args.fps*12);phase=(step%144)/144
                # Hold only one uncompressed frame; a full 1080p orbit cache
                # would need about a gigabyte per concurrent worker.
                key=step
                if key!=last_key:
                    last_bytes=render_frame(kind,progress,phase,title,index,total).tobytes();last_key=key
                proc.stdin.write(last_bytes)
                if i%max(1,args.fps*5)==0:print(f'{args.chapter}: {i}/{frames} frames, {time.monotonic()-start:.1f}s',flush=True)
        finally:proc.stdin.close()
        code=proc.wait()
    if code:raise RuntimeError(f'ffmpeg failed ({code}); see {log}')
    metadata={'traceId':'graph.riemann.video.animation','chapter':args.chapter,'kind':kind,'frames':frames,'fps':args.fps,'duration':frames/args.fps,'size':[W,H],'renderSeconds':time.monotonic()-start,'sourceHashes':{n:hashlib.sha256((DATA/n).read_bytes()).hexdigest() for n in ['surface-data.json','output-data.json']},'rendererSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'output':{'path':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},'display':{'geometryFramesPerSecond':12,'tMeshStep':.25,'sigmaMeshStep':.04,'criticalSigmaRetained':True,'refinedRootRows':29,'projection':'orthographic; aspect ratios stretched','markersAndCriticalTrace':'foreground guides','source':'computed zeta samples, not generated mathematical evidence'}}
    out.with_suffix('.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8');print(json.dumps(metadata,indent=2))

if __name__=='__main__':main()
