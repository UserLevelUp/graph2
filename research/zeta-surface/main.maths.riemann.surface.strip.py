"""Embed the full sampled critical strip as a conical helicoid.

The embedding preserves input sigma and t; neither horizontal coordinate is a
literal real/imaginary zeta output. Original complex outputs remain in the data.

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.shading
publish: graph.riemann.surface.strip
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.colors import LinearSegmentedColormap, Normalize

ROOT=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('surface_renderer',ROOT/'main.maths.riemann.surface.render.py')
SURFACE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(SURFACE)
BG,FG='#0b1220','#dce7f4'


def embed(sigma,t):
    """Return X,Y,Z for broadcast-compatible parameter arrays."""
    sigma,t=np.broadcast_arrays(np.asarray(sigma,dtype=float),np.asarray(t,dtype=float))
    u=sigma-.5
    radius=t/20
    phase=2*np.pi*(t-1)/10
    signed_radius=2*radius*u
    return signed_radius*np.cos(phase),t,signed_radius*np.sin(phase)


def make_figure(data,lo=1,hi=101,stride=2,detail=False,size=(14,10)):
    fig=plt.figure(figsize=size,facecolor=BG)
    ax=fig.add_axes([.015,.12,.73,.73],projection='3d',facecolor=BG,computed_zorder=False)
    sigma=np.array(data['sigma']);t=np.array(data['t'])
    rows=np.flatnonzero((t>=lo)&(t<=hi))[::stride]
    ss,tt=np.meshgrid(sigma,t[rows])
    xx,yy,zz=embed(ss,tt)
    g=np.array(data['gradient'])[rows]
    vmax=float(np.max(data['gradient']));norm=Normalize(0,vmax)
    cmap=LinearSegmentedColormap.from_list('strip_slope',SURFACE.slope_palettes(vmax)['combined'],N=4096)
    ax.plot_surface(xx,yy,zz,facecolors=cmap(norm(g)),rstride=1,cstride=1,linewidth=0,
                    antialiased=False,shade=False,zorder=1)
    # The original contour coordinates supply sigma,t; their original height
    # Im(zeta) is deliberately not reused in this different embedding.
    colors={'imaginary-zero':'#ffffff','real-zero':'#78efd6'}
    for contour in data['contours']:
        if contour['kind'] not in colors:continue
        p=np.array(contour['points']);mask=(p[:,1]>=lo)&(p[:,1]<=hi)
        x,y,z=embed(p[:,0],p[:,1]);x=np.where(mask,x,np.nan);y=np.where(mask,y,np.nan);z=np.where(mask,z,np.nan)
        ax.plot(x,y,z,color=colors[contour['kind']],lw=.55 if not detail else .9,alpha=.85,zorder=3)
    for sig,color in [(0,'#839cb6'),(1,'#b1c4d9')]:
        x,y,z=embed(np.full(len(rows),sig),t[rows]);ax.plot(x,y,z,color=color,lw=.6,alpha=.6,zorder=2)
    ax.plot([0,0],[lo,hi],[0,0],color='#bdc9ff',lw=1.0,linestyle='--',alpha=.85,zorder=4)
    zeros=[p for p in data['zeros'] if lo<=p['t']<=hi]
    ax.scatter([0]*len(zeros),[p['t'] for p in zeros],[0]*len(zeros),color='#ff8bdf',s=20 if not detail else 35,
               edgecolors='white',linewidths=.4,depthshade=False,zorder=5)
    extent=hi/20*1.1
    ax.set(xlim=(-extent,extent),ylim=(lo,hi),zlim=(-extent,extent))
    ax.set_box_aspect((2.3,3.6 if not detail else 3.0,2.3))
    ax.set_xlabel('X = 2R(σ − ½) cos φ',labelpad=12,color=FG)
    ax.set_ylabel('Y = t  (upward)',labelpad=12,color=FG)
    ax.set_zlabel('Z = 2R(σ − ½) sin φ',labelpad=12,color=FG)
    ax.tick_params(colors='#a9bfd6',labelsize=9,pad=2)
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.set_pane_color((.04,.08,.14,.18));axis._axinfo['grid']['color']=(.22,.32,.45,.3)
    ax.view_init(elev=17,azim=42,vertical_axis='y')
    fig.text(.055,.95,'GRAPH2  /  FULL CRITICAL STRIP',color='#76d4da',size=10,weight='bold')
    fig.text(.055,.906,'The full strip, wrapped around its critical line',color=FG,size=21,weight='bold')
    fig.text(.055,.87,f'Chosen spiral embedding · every σ ∈ [0, 1] retained · t ∈ [{lo:g}, {hi:g}]',color='#a9c8dd',size=12)
    fig.text(.76,.76,'PRESERVED INPUTS',color=FG,size=11,weight='bold')
    fig.text(.76,.665,'Across each diameter: σ = 0 → 1\nAt its center: σ = ½\nUpward: Y = t',color='#b0c4da',size=10,linespacing=1.8)
    fig.text(.76,.575,'R(t) = t/20 > 0\nφ(t) = 2π(t − 1)/10',color='#b0c4da',size=10,linespacing=1.8)
    fig.text(.76,.49,'●  Refined ζ zero',color='#ff8bdf',size=11)
    fig.text(.76,.45,'—  Im ζ = 0 contours',color='#ffffff',size=10)
    fig.text(.76,.415,'—  Re ζ = 0 contours',color='#78efd6',size=10)
    fig.text(.76,.335,'The center is the entire critical\nline; only marked heights are\nidentified here as ζ zeros.',color='#b0c4da',size=10,linespacing=1.8)
    cax=fig.add_axes([.77,.23,.17,.013])
    cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal')
    cb.set_ticks([0,5,10,vmax],labels=['0','5','10',f'{vmax:.1f}'])
    cb.ax.tick_params(colors=FG,labelsize=8);cb.outline.set_edgecolor('#48607a')
    fig.text(.76,.265,'|ζ′| slope hue × grayscale',color=FG,size=10)
    fig.text(.76,.16,'Complex outputs stay in the data.\nX and Z display input geometry,\nnot literal ζ output components.',color='#a0b7ce',size=9,linespacing=1.5)
    fig.text(.055,.068,'The strip fills a rotating diameter, with σ = 0 and σ = 1 tracing opposite edges. X = 0 alone is not a zero test.',color=FG,size=10)
    fig.text(.055,.038,f'Axes stretched. Display Δt = {stride*.05:g}; Δσ = 0.02. Contours and markers are foreground guides. This chosen shape is not a proof.',color='#93a9c2',size=9)
    return fig,ax


def verify_embedding(data):
    ss,tt=np.meshgrid(np.array(data['sigma']),np.array(data['t']))
    x,y,z=embed(ss,tt)
    phase=2*np.pi*(tt-1)/10
    recovered=.5+(x*np.cos(phase)+z*np.sin(phase))/(tt/10)
    err=float(np.max(abs(ss-recovered)))
    assert err<1e-14
    assert np.max(abs(x[:,25]))==0 and np.max(abs(z[:,25]))==0
    assert np.min(tt/20)>0
    assert len(data['sigma'])==51 and len(data['t'])==2001
    return {'fullGridPoints':int(ss.size),'sigmaRecoveryMaxError':err,
            'criticalLineMapsToCenter':True,'radiusStrictlyPositiveOnDomain':True,
            'embeddingUsesInputsNotComplexOutputHeight':True}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--skip-video',action='store_true');args=parser.parse_args()
    source=ROOT/'surface-data.json';data=json.loads(source.read_text(encoding='utf-8'))
    paths=[]
    for name,lo,hi,stride,detail in [('perspective',1,101,2,False),('detail',12,28,1,True)]:
        fig,ax=make_figure(data,lo,hi,stride,detail)
        p=ROOT/f'zeta-strip-{name}.png';fig.savefig(p,dpi=150,facecolor=BG);plt.close(fig);paths.append(p)
        print('Rendered',p.name,flush=True)
    verification=verify_embedding(data)
    if not args.skip_video:
        import imageio_ffmpeg
        matplotlib.rcParams['animation.ffmpeg_path']=imageio_ffmpeg.get_ffmpeg_exe()
        fig,ax=make_figure(data,stride=5);p=ROOT/'zeta-strip-rotation.mp4'
        writer=animation.FFMpegWriter(fps=12,codec='libx264',bitrate=3000,extra_args=['-pix_fmt','yuv420p','-movflags','+faststart'])
        with writer.saving(fig,str(p),dpi=100):
            for i in range(144):
                ax.view_init(elev=17+5*math.sin(2*math.pi*i/144),azim=42+360*i/144,vertical_axis='y')
                writer.grab_frame(facecolor=BG)
                if i%24==0:print('Strip video frame',i,'/144',flush=True)
        plt.close(fig);paths.append(p)
        frames=imageio_ffmpeg.read_frames(str(p));meta=next(frames);count=sum(1 for _ in frames)
        assert count==144 and meta['fps']==12
        verification.update(videoFramesDecoded=count,videoFps=meta['fps'],videoSize=list(meta['size']),videoDuration=meta['duration'])
    record={'traceId':'graph.riemann.surface.strip','sourceDataSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'rendererSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'embedding':{'u':'sigma-.5','R':'t/20','phi':'2*pi*(t-1)/10','X':'2*R*u*cos(phi)','Y':'t','Z':'2*R*u*sin(phi)','verticalAxis':'y'},
            'display':{'staticDt':.1,'detailDt':.05,'videoDt':.25,'sigmaStep':.02,'axesStretched':True,
                       'markersAndContoursForeground':True,'color':'full-strip derivative-magnitude hue times grayscale brightness',
                       'colorRange':[0,float(np.max(data['gradient']))]},
            'verification':verification,
            'outputs':[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]}
    (ROOT/'strip-media.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
