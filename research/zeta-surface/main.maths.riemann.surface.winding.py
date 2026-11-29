"""Render the actual lifted critical-line zeta trajectory, not a fitted helix.

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.shading
publish: graph.riemann.surface.winding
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
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib import animation
from mpl_toolkits.mplot3d.art3d import Line3DCollection

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('surface_renderer', ROOT/'main.maths.riemann.surface.render.py')
SURFACE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SURFACE)
BG, FG = '#0b1220', '#dce7f4'


def trajectory(data, lo=1, hi=101):
    """Sampled polyline plus independently refined root coordinates.

    Root residuals are retained in the curve rather than rounded to zero.
    The pink ideal-location markers are on the central axis by definition.
    """
    col = data['sigma'].index(.5)
    points = [(t, data['re'][i][col], data['im'][i][col], data['gradient'][i][col])
              for i, t in enumerate(data['t']) if lo <= t <= hi]
    points += [(p['t'], p['re'], p['im'], p['gradient']) for p in data['zeros'] if lo <= p['t'] <= hi]
    a = np.array(sorted(points, key=lambda p: p[0]))
    return np.column_stack((.5+a[:, 1], a[:, 0], a[:, 2])), a[:, 3]


def make_figure(data, lo=1, hi=101, detail=False, size=(14, 10)):
    fig = plt.figure(figsize=size, facecolor=BG)
    ax = fig.add_axes([.025, .12, .72, .72], projection='3d', facecolor=BG, computed_zorder=False)
    points, gradient = trajectory(data, lo, hi)
    gmax = float(np.max(data['gradient']))
    norm = Normalize(0, gmax)
    cmap = LinearSegmentedColormap.from_list('slope_combined', SURFACE.slope_palettes(gmax)['combined'], N=4096)
    segments = np.stack((points[:-1], points[1:]), axis=1)
    # A subdued backdrop keeps low-slope dark colors visible on a dark canvas.
    outline = Line3DCollection(segments, colors='#b8cbe0', linewidths=4.0, alpha=.23, zorder=3)
    curve = Line3DCollection(segments, cmap=cmap, norm=norm, linewidths=2.7, zorder=4)
    curve.set_capstyle('round')
    curve.set_array((gradient[:-1] + gradient[1:])/2)
    ax.add_collection3d(outline)
    ax.add_collection3d(curve)
    ax.plot([.5, .5], [lo, hi], [0, 0], color='#d2dfeb', linewidth=1.0, linestyle='--', alpha=.75, zorder=2)
    zeros = [p for p in data['zeros'] if lo <= p['t'] <= hi]
    ax.scatter([.5]*len(zeros), [p['t'] for p in zeros], [0]*len(zeros), c='#ff8bdf', s=32 if detail else 14,
               edgecolors='#fff', linewidths=.35, depthshade=False, zorder=5)
    all_points, _ = trajectory(data)
    xr = [float(all_points[:, 0].min())-.45, float(all_points[:, 0].max())+.45]
    zr = [float(all_points[:, 2].min())-.4, float(all_points[:, 2].max())+.4]
    if detail:
        xr = [float(points[:, 0].min())-.25, float(points[:, 0].max())+.25]
        zr = [float(points[:, 2].min())-.25, float(points[:, 2].max())+.25]
    ax.set(xlim=xr, ylim=(lo, hi), zlim=zr)
    ax.set_box_aspect((1.65, 3.9 if not detail else 3.15, 1.8))
    ax.set_xlabel('x = ½ + Re ζ(½ + it)', labelpad=12, color=FG)
    ax.set_ylabel('y = t  (upward)', labelpad=13, color=FG)
    ax.set_zlabel('z = Im ζ(½ + it)', labelpad=10, color=FG)
    ax.tick_params(colors='#a9bfd6', labelsize=9, pad=2)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_pane_color((.04, .08, .14, .18))
        axis._axinfo['grid']['color'] = (.22, .32, .45, .35)
    ax.view_init(elev=16, azim=42, vertical_axis='y')
    title = 'Lifted zeta trajectory' if not detail else 'Three returns to the zero axis'
    fig.text(.055, .95, 'GRAPH2  /  CRITICAL-LINE GEOMETRY', color='#76d4da', size=10, weight='bold')
    fig.text(.055, .906, title, color=FG, size=23, weight='bold')
    fig.text(.055, .87, f'x = ½ + Re ζ(½ + it)     y = t     z = Im ζ(½ + it)       t ∈ [{lo:g}, {hi:g}]',
             color='#a9c8dd', size=12)
    fig.text(.76, .76, 'THE ZERO AXIS', color='#f0f6ff', size=12, weight='bold')
    fig.text(.76, .695, 'x = ½, z = 0\nHeight records t.', color='#b0c4da', size=11, linespacing=1.8)
    fig.text(.76, .61, '●  Zeta zero', color='#ff8bdf', size=12)
    fig.text(.76, .54, f'{len(zeros)} refined zeros shown.\nThese are not prime labels.', color='#b0c4da', size=10, linespacing=1.8)
    if detail:
        fig.text(.76, .40, '\n'.join(f't{p["index"]} = {p["t"]:.6f}' for p in zeros),
                 color='#dce7f4', size=10, linespacing=1.8)
    else:
        fig.text(.76, .40, 'Actual ζ values shape the curve.\nIt is not a uniform helix.\nThe horizontal origin is shifted\nto preserve the ½ reference.',
                 color='#b0c4da', size=10, linespacing=1.8)
    cax = fig.add_axes([.77, .23, .17, .013])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation='horizontal')
    cb.set_ticks([0, 5, 10, gmax], labels=['0', '5', '10', f'{gmax:.1f}'])
    cb.ax.tick_params(colors=FG, labelsize=8)
    cb.outline.set_edgecolor('#48607a')
    fig.text(.76, .265, 'Hue × grayscale: |ζ′|', color=FG, size=10)
    fig.text(.76, .16, 'Fixed global surface scale.\nBrightness is independent\nof camera lighting.', color='#a0b7ce', size=9, linespacing=1.5)
    fig.text(.055, .068, 'The real and imaginary outputs move across four quadrants; t lifts the trajectory into three dimensions.',
             color=FG, size=10)
    fig.text(.055, .038, 'Axes stretched for inspection. Polyline Δt = 0.05 plus refined roots; markers are foreground guides. No primality test is implied.',
             color='#93a9c2', size=9)
    return fig, ax


def end_on(data):
    fig, ax = plt.subplots(figsize=(12, 9), facecolor=BG)
    ax.set_facecolor(BG)
    points, gradient = trajectory(data)
    from matplotlib.collections import LineCollection
    norm = Normalize(0, float(np.max(data['gradient'])))
    cmap = LinearSegmentedColormap.from_list('slope_combined_projection', SURFACE.slope_palettes(norm.vmax)['combined'], N=4096)
    q = points[:, [0, 2]]
    segments = np.stack((q[:-1], q[1:]), axis=1)
    curve = LineCollection(segments, cmap=cmap, norm=norm, linewidths=1.5)
    curve.set_array((gradient[:-1]+gradient[1:])/2)
    ax.add_collection(curve)
    ax.autoscale(); ax.margins(.09); ax.set_aspect('equal')
    ax.axvline(.5, color='#9ab0c7', linewidth=.8, linestyle='--')
    ax.axhline(0, color='#9ab0c7', linewidth=.8, linestyle='--')
    ax.scatter([.5], [0], color='#ff8bdf', s=45, edgecolors='white', linewidths=.7, zorder=5)
    ax.annotate('All 29 marked zeros project here', (.5, 0), xytext=(.83, -.62), color='#ffb0e9', fontsize=11,
                arrowprops={'arrowstyle':'->', 'color':'#ffb0e9'})
    ax.set_xlabel('x = ½ + Re ζ(½ + it)', color=FG, labelpad=10)
    ax.set_ylabel('z = Im ζ(½ + it)', color=FG, labelpad=10)
    ax.tick_params(colors='#a9bfd6'); ax.grid(color='#253b52', alpha=.6)
    for spine in ax.spines.values(): spine.set_edgecolor('#48607a')
    fig.text(.06, .95, 'End-on projection · looking along the t axis', color=FG, size=20, weight='bold')
    fig.text(.06, .91, 'This comparison intentionally removes height; the 3D winding view retains it.', color='#a9c8dd', size=12)
    fig.text(.06, .045, 't ∈ [1, 101]   ·   Origin shifted to x = ½   ·   Curve overlaps in projection need not intersect in 3D.', color='#a9c8dd', size=10)
    cb=fig.colorbar(curve, ax=ax, fraction=.035, pad=.035)
    cb.set_label('|ζ′| · hue × grayscale', color=FG); cb.ax.tick_params(colors=FG)
    fig.subplots_adjust(top=.86,bottom=.13,left=.11,right=.88)
    path=ROOT/'zeta-winding-end-on.png';fig.savefig(path,dpi=150,facecolor=BG);plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--skip-video', action='store_true')
    args = parser.parse_args()
    source = ROOT/'surface-data.json'
    data = json.loads(source.read_text(encoding='utf-8'))
    paths=[]
    for name, lo, hi, detail in [('perspective', 1, 101, False), ('detail', 12, 28, True)]:
        fig,ax=make_figure(data,lo,hi,detail)
        path=ROOT/f'zeta-winding-{name}.png'
        fig.savefig(path,dpi=150,facecolor=BG);plt.close(fig);paths.append(path)
        print('Rendered',path.name,flush=True)
    paths.append(end_on(data))
    if not args.skip_video:
        import imageio_ffmpeg
        matplotlib.rcParams['animation.ffmpeg_path']=imageio_ffmpeg.get_ffmpeg_exe()
        fig,ax=make_figure(data,size=(14,10))
        path=ROOT/'zeta-winding-rotation.mp4'
        writer=animation.FFMpegWriter(fps=12,codec='libx264',bitrate=2500,
                    extra_args=['-pix_fmt','yuv420p','-movflags','+faststart'])
        with writer.saving(fig,str(path),dpi=100):
            for i in range(144):
                ax.view_init(elev=16+5*math.sin(2*math.pi*i/144),azim=42+360*i/144,vertical_axis='y')
                writer.grab_frame(facecolor=BG)
                if i%24==0: print('Winding video frame',i,'/144',flush=True)
        plt.close(fig);paths.append(path)
    record={'traceId':'graph.riemann.surface.winding',
            'sourceDataSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'rendererSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'coordinates':{'x':'.5+Re(zeta(.5+it))','y':'t','z':'Im(zeta(.5+it))','verticalAxis':'y'},
            'display':{'sampleDt':.05,'insertedRefinedRoots':29,'rootsRetainComputedResidual':True,
                       'axesStretched':True,'zeroMarkersForeground':True,'videoFps':12,'videoFrames':144,
                       'colorRange':[0,float(np.max(data['gradient']))],
                       'color':'shared slope hue multiplied by grayscale brightness'},
            'outputs':[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]}
    (ROOT/'winding-media.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))


if __name__=='__main__': main()
