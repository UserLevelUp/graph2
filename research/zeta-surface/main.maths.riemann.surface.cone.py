"""Chosen conical spiral with zeta-derived colors and zero-parameter markers.

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.shading
publish: graph.riemann.surface.cone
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
from mpl_toolkits.mplot3d.art3d import Line3DCollection

ROOT=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('surface_renderer',ROOT/'main.maths.riemann.surface.render.py')
SURFACE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(SURFACE)
BG,FG='#0b1220','#dce7f4'
RADIUS_RATE=.05
TURN_PERIOD=10.


def cone_coordinates(t):
    t=np.asarray(t,dtype=float)
    radius=RADIUS_RATE*(t-1)
    phase=2*np.pi*(t-1)/TURN_PERIOD
    return np.column_stack((.5+radius*np.cos(phase),t,radius*np.sin(phase)))


def samples(data):
    col=data['sigma'].index(.5)
    rows=[(t,data['gradient'][i][col]) for i,t in enumerate(data['t'])]
    rows.extend((p['t'],p['gradient']) for p in data['zeros'])
    a=np.array(sorted(rows,key=lambda p:p[0]))
    return cone_coordinates(a[:,0]),a[:,1]


def make_figure(data):
    fig=plt.figure(figsize=(14,10),facecolor=BG)
    ax=fig.add_axes([.025,.12,.72,.72],projection='3d',facecolor=BG,computed_zorder=False)
    points,g=samples(data)
    vmax=float(np.max(data['gradient']))
    norm=Normalize(0,vmax)
    cmap=LinearSegmentedColormap.from_list('cone_slope',SURFACE.slope_palettes(vmax)['combined'],N=4096)
    segments=np.stack((points[:-1],points[1:]),axis=1)
    outline=Line3DCollection(segments,colors='#b8cbe0',linewidths=4.2,alpha=.18,zorder=3)
    curve=Line3DCollection(segments,cmap=cmap,norm=norm,linewidths=2.9,zorder=4)
    curve.set_capstyle('round');curve.set_array((g[:-1]+g[1:])/2)
    ax.add_collection3d(outline);ax.add_collection3d(curve)
    phi=np.linspace(0,2*np.pi,200)
    for t in [21,41,61,81,101]:
        r=RADIUS_RATE*(t-1)
        ax.plot(.5+r*np.cos(phi),np.full(len(phi),t),r*np.sin(phi),color='#6c849d',alpha=.18,lw=.7,zorder=1)
    for phi in np.linspace(0,2*np.pi,5)[:-1]:
        ax.plot([.5,.5+5*np.cos(phi)],[1,101],[0,5*np.sin(phi)],color='#6c849d',alpha=.23,lw=.7,zorder=1)
    ax.plot([.5,.5],[1,101],[0,0],color='#b9ccdf',alpha=.5,lw=.7,linestyle='--',zorder=1)
    zp=cone_coordinates([p['t'] for p in data['zeros']])
    ax.scatter(zp[:,0],zp[:,1],zp[:,2],color='#ff8bdf',s=25,edgecolors='white',linewidths=.4,depthshade=False,zorder=5)
    ax.set(xlim=(-5,6),ylim=(1,101),zlim=(-5.5,5.5))
    ax.set_box_aspect((2.3,3.6,2.3))
    ax.set_xlabel('x = ½ + R cos φ',labelpad=10,color=FG)
    ax.set_ylabel('y = t  (upward)',labelpad=12,color=FG)
    ax.set_zlabel('z = R sin φ',labelpad=10,color=FG)
    ax.tick_params(colors='#a9bfd6',labelsize=9,pad=2)
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.set_pane_color((.04,.08,.14,.18));axis._axinfo['grid']['color']=(.22,.32,.45,.3)
    ax.view_init(elev=16,azim=42,vertical_axis='y')
    fig.text(.055,.95,'GRAPH2  /  ZETA ON A CHOSEN GEOMETRY',color='#76d4da',size=10,weight='bold')
    fig.text(.055,.906,'A widening spiral colored by zeta',color=FG,size=23,weight='bold')
    fig.text(.055,.87,'Chosen cone geometry · zeta-derived color',color='#a9c8dd',size=13)
    fig.text(.76,.76,'GEOMETRY',color=FG,size=12,weight='bold')
    fig.text(.76,.655,'R(t) = 0.05(t − 1)\nφ(t) = 2π(t − 1)/10\ny = t,  1 ≤ t ≤ 101',color='#b0c4da',size=11,linespacing=1.8)
    fig.text(.76,.565,'COLOR',color=FG,size=12,weight='bold')
    fig.text(.76,.495,'g(t) = |ζ′(½ + it)|\nHue × grayscale brightness',color='#b0c4da',size=11,linespacing=1.8)
    fig.text(.76,.40,'●  ζ zero at this parameter',color='#ff8bdf',size=11)
    fig.text(.76,.315,'29 zero heights marked on\nthe spiral, away from its axis.\nThe radius is prescribed.',color='#b0c4da',size=10,linespacing=1.8)
    cax=fig.add_axes([.77,.23,.17,.013])
    cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal')
    cb.set_ticks([0,5,10,vmax],labels=['0','5','10',f'{vmax:.1f}'])
    cb.ax.tick_params(colors=FG,labelsize=8);cb.outline.set_edgecolor('#48607a')
    fig.text(.76,.16,'Fixed global slope scale.\nTen turns; radius grows 0 to 5.',color='#a0b7ce',size=9,linespacing=1.5)
    fig.text(.055,.068,'The cone arranges the samples; zeta supplies their color. This is separate from the actual complex-output trajectory.',color=FG,size=10)
    fig.text(.055,.038,'Axes stretched for inspection. Δt = 0.05 plus refined zero parameters. Pink markers are foreground guides, not prime labels.',color='#93a9c2',size=9)
    return fig,ax


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--skip-video',action='store_true');args=parser.parse_args()
    source=ROOT/'surface-data.json';data=json.loads(source.read_text(encoding='utf-8'))
    fig,ax=make_figure(data);p=ROOT/'zeta-cone-perspective.png';fig.savefig(p,dpi=150,facecolor=BG);plt.close(fig)
    paths=[p];print('Rendered',p.name,flush=True)
    if not args.skip_video:
        import imageio_ffmpeg
        matplotlib.rcParams['animation.ffmpeg_path']=imageio_ffmpeg.get_ffmpeg_exe()
        fig,ax=make_figure(data);p=ROOT/'zeta-cone-rotation.mp4'
        writer=animation.FFMpegWriter(fps=12,codec='libx264',bitrate=2500,extra_args=['-pix_fmt','yuv420p','-movflags','+faststart'])
        with writer.saving(fig,str(p),dpi=100):
            for i in range(144):
                ax.view_init(elev=16+5*math.sin(2*math.pi*i/144),azim=42+360*i/144,vertical_axis='y')
                writer.grab_frame(facecolor=BG)
                if i%24==0:print('Cone video frame',i,'/144',flush=True)
        plt.close(fig);paths.append(p)
    points,g=samples(data)
    radius=np.hypot(points[:,0]-.5,points[:,2]);expected=RADIUS_RATE*(points[:,1]-1)
    assert np.all(np.diff(points[:,1])>0)
    assert np.max(abs(radius-expected))<1e-14
    record={'traceId':'graph.riemann.surface.cone','sourceDataSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'rendererSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'coordinates':{'x':'.5+R(t)*cos(phi(t))','y':'t','z':'R(t)*sin(phi(t))','R(t)':'.05*(t-1)','phi(t)':'2*pi*(t-1)/10','verticalAxis':'y'},
            'display':{'sampleDt':.05,'insertedZeroParameters':len(data['zeros']),'axesStretched':True,'zeroMarkersForeground':True,
                       'color':'shared slope hue multiplied by grayscale brightness','colorRange':[0,float(np.max(data['gradient']))]},
            'verification':{'nodes':len(points),'strictlyIncreasingHeight':True,'radiusIdentityMaxError':float(np.max(abs(radius-expected))),
                            'zeroMarkersOnSpiral':True,'chosenGeometryNotZetaOutput':True},
            'outputs':[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]}
    if not args.skip_video:
        frames=imageio_ffmpeg.read_frames(str(ROOT/'zeta-cone-rotation.mp4'));meta=next(frames);count=sum(1 for _ in frames)
        assert count==144 and meta['fps']==12
        record['verification'].update(videoFramesDecoded=count,videoFps=meta['fps'],videoSize=list(meta['size']),videoDuration=meta['duration'])
    (ROOT/'cone-media.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
