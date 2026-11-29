"""Deterministic 1080p24 scientific frames for Graph2 Video 2: Zeta in Color, 3D, and Rotation.

defines: graph.riemann.video.rotation.animation.renderer
publish: graph.riemann.video.rotation.animation
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.video.rotation.math.data
consumer: graph.riemann.video.rotation.production.script

All scientific shapes come from evaluated numerical data in research/zeta-surface/
and research/zeta-video-rotation/math/rotation-data.json. Original data are untouched.
"""
from __future__ import annotations
import argparse, hashlib, json, math, subprocess, time
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / 'zeta-surface'
V1_ROOT = ROOT.parent / 'zeta-video'
ROT_PATH = ROOT / 'math' / 'rotation-data.json'

W, H = 1920, 1080
BG = '#08111f'
PANEL = '#111f31'
FG = '#e5edf8'
MUTED = '#a6bad2'
CYAN = '#7edbd7'
PINK = '#f394df'
AMBER = '#ffbf73'
PURPLE = '#c7a5ff'

ANCHORS = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in ['#244e9b', '#1c9ec0', '#52c7b0', '#f2d96b', '#f69745', '#d93435']])
D = json.loads((DATA / 'surface-data.json').read_text(encoding='utf-8'))
OUT = json.loads((DATA / 'output-data.json').read_text(encoding='utf-8'))
ROT = json.loads(ROT_PATH.read_text(encoding='utf-8'))
SIG = np.array(D['sigma'])
T = np.array(D['t'])
GMAX = float(np.max(D['gradient']))
G = np.array(D['gradient'])
RE = np.array(D['re'])
IM = np.array(D['im'])
COLS = sorted(set(list(range(0, len(SIG), 2)) + [25]))
PALETTE = np.stack([np.interp(np.linspace(0, 1, 256), np.linspace(0, 1, len(ANCHORS)), ANCHORS[:, i]) for i in range(3)], axis=1)
QUAD_COLORS = np.array([[42, 168, 140], [230, 178, 68], [168, 96, 218], [66, 128, 220]], dtype=np.uint8)


@lru_cache(96)
def font(size=30, bold=False, math_symbols=False):
    if math_symbols:
        return ImageFont.truetype('C:/Windows/Fonts/DejaVuSans-Bold.ttf' if bold else 'C:/Windows/Fonts/DejaVuSans.ttf', size)
    return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf', size)


def text(draw, xy, value, size=30, fill=FG, bold=False, anchor=None):
    s = str(value)
    needs_math = any(c in s for c in '∇⇔⇒◆●■✓≠≤≥≈∈∑∫ℂℝ∀')
    draw.text(xy, s, font=font(size, bold, needs_math), fill=fill, anchor=anchor)


def wrapped(draw, xy, value, width, size=28, fill=MUTED, line=1.35, bold=False):
    x, y = xy
    words = str(value).split()
    lines, current = [], ''
    for word in words:
        trial = (current + ' ' + word).strip()
        needs_math = any(c in trial for c in '∇⇔⇒◆●■✓≠≤≥≈∈∑∫ℂℝ∀')
        if draw.textlength(trial, font=font(size, bold, needs_math)) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    for ln in lines:
        text(draw, (x, y), ln, size, fill, bold)
        y += size * line
    return y


def color(g, mode='hue'):
    raw = np.asarray(g, dtype=float)
    idx = np.clip(np.rint(raw / GMAX * 255).astype(int), 0, 255)
    rgb = PALETTE[idx]
    brightness = 0.35 + 0.65 * 2 / np.pi * np.arctan(raw)
    if mode == 'combined':
        rgb = rgb * brightness[..., None]
    elif mode == 'gray':
        rgb = np.repeat((255 * brightness)[..., None], 3, axis=-1)
    return np.clip(np.rint(rgb), 0, 255).astype('uint8')


def base(title, chapter=1, total=14, tag='COMPUTED ZETA DATA  •  ROTATION & PHASE EDITION'):
    im = Image.new('RGB', (W, H), BG)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((42, 35, 1878, 1045), 28, outline='#233650', width=2)
    text(dr, (82, 63), 'GRAPH2  /  ZETA IN COLOR, 3D & ROTATION', 23, CYAN, True)
    text(dr, (1838, 63), f'{chapter:02d} / {total:02d}', 23, MUTED, anchor='ra')
    text(dr, (82, 103), title, 42, FG, True)
    text(dr, (82, 167), tag, 20, MUTED)
    dr.line((82, 207, 1838, 207), fill='#263a53', width=2)
    dr.rounded_rectangle((1250, 243, 1840, 944), 20, fill=PANEL)
    text(dr, (83, 992), 'Mark Noon  ·  Graph2 (Edition 2)  ·  AI-assisted exploration', 22, MUTED)
    text(dr, (1838, 992), 'Reproducible Python + Julia checks • scope disclosed', 22, MUTED, anchor='ra')
    return im, dr


def panel(dr, heading, lines, formula=None):
    y = 274
    text(dr, (1284, y), heading, 27, CYAN, True)
    y += 56
    if formula:
        for line in formula:
            text(dr, (1284, y), line, 28, FG, True)
            y += 44
        y += 14
    for item in lines:
        if isinstance(item, tuple):
            value, fill = item
        else:
            value, fill = item, MUTED
        y = wrapped(dr, (1284, y), value, 520, 26, fill, line=1.34) + 18


def legend(dr, x=100, y=903, width=1080, mode='hue'):
    for i in range(width):
        c = tuple(color(i / (width - 1) * GMAX, mode).tolist())
        dr.line((x + i, y, x + i, y + 18), fill=c)
    text(dr, (x, y + 27), '0  ·  calm (small |ζ′|)', 21, MUTED)
    text(dr, (x + width, y + 27), f'{GMAX:.2f}  ·  steep (large |ζ′|)', 21, MUTED, anchor='ra')
    text(dr, (x, y - 36), 'Color = |ζ′(σ + it)|  ·  invariant under 3D camera rotation', 23, FG)


@lru_cache(24)
def rows(lo=1.0, hi=101.0, detail=False):
    stride = 1 if detail else 5
    indices = np.flatnonzero((T >= lo) & (T <= hi))[::stride]
    merged = {float(T[i]): (RE[i], IM[i], G[i]) for i in indices}
    for p in OUT['extraRows']:
        if lo <= p['t'] <= hi:
            merged[p['t']] = (np.array(p['re']), np.array(p['im']), np.array(p['gradient']))
    ts = np.array(sorted(merged))
    rs = np.stack([merged[t][0] for t in ts])
    ims = np.stack([merged[t][1] for t in ts])
    gs = np.stack([merged[t][2] for t in ts])
    return ts, rs, ims, gs


def radial(re, im, scale='asinh'):
    r = np.hypot(re, im)
    f = np.divide(np.arcsinh(r), r, out=np.ones_like(r), where=r > 0) if scale == 'asinh' else np.ones_like(r)
    return re * f, im * f


def draw_orbit_compass(dr, cx, cy, radius, az, label_prefix='Orbit α'):
    dr.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill='#0d192b', outline='#355273', width=2)
    dr.line((cx - radius + 5, cy, cx + radius - 5, cy), fill='#253c56', width=1)
    dr.line((cx, cy - radius + 5, cx, cy + radius - 5), fill='#253c56', width=1)
    px = cx + (radius - 7) * math.cos(az)
    py = cy - (radius - 7) * math.sin(az)
    dr.line((cx, cy, px, py), fill=CYAN, width=3)
    dr.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=PINK)
    dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=CYAN)
    deg = int(round(math.degrees(az))) % 360
    text(dr, (cx, cy + radius + 8), f'{label_prefix} = {deg:03d}°', 19, CYAN, True, anchor='ma')


def geometry(im, dr, p=0, lo=1, hi=101, scale='asinh', gmode='hue', sheet=True, neighbors=False, section=None,
             center_xy=(635, 548), scale_xy=(350, 252), az_override=None, el_override=None, show_compass=True,
             orbit_ring_heights=None):
    ts, re, iz, g = rows(float(lo), float(hi), hi - lo < 16)
    xx, zz = radial(re, iz, scale)
    cols = COLS if sheet else [20, 25, 30]
    bound = max(0.5, float(np.max(np.abs(xx[:, cols]))), float(np.max(np.abs(zz[:, cols])))) * 1.05
    az = (0.6 + 2 * np.pi * p) if az_override is None else az_override
    # Pure horizontal turntable (constant elevation) keeps every (0, t_k, 0) zero pixel-still!
    el = 0.14 if el_override is None else el_override
    ca, sa = np.cos(az), np.sin(az)
    ce, se = np.cos(el), np.sin(el)
    cx0, cy0 = center_xy
    sx_scale, sy_scale = scale_xy

    def project(x, t, z):
        x = np.asarray(x) / bound * 0.82
        z = np.asarray(z) / bound * 0.82
        y = ((np.asarray(t) - lo) / (hi - lo) * 2 - 1) * 1.18
        sx = ca * x + sa * z
        depth = -sa * x + ca * z
        sy = ce * y - se * depth
        dz = se * y + ce * depth
        return np.stack((cx0 + sx * sx_scale, cy0 - sy * sy_scale, dz), axis=-1)

    if sheet:
        vx = xx[:, COLS]
        vz = zz[:, COLS]
        vt = np.broadcast_to(ts[:, None], vx.shape)
        pts = project(vx, vt, vz)
        quads = np.stack([pts[:-1, :-1], pts[1:, :-1], pts[1:, 1:], pts[:-1, 1:]], axis=2).reshape(-1, 4, 3)
        gg = (g[:-1, COLS[:-1]] + g[1:, COLS[:-1]] + g[1:, COLS[1:]] + g[:-1, COLS[1:]]) / 4
        rgb = color(gg, gmode).reshape(-1, 3)
        order = np.argsort(quads[:, :, 2].mean(axis=1))
        for k in order:
            dr.polygon([tuple(q) for q in quads[k, :, :2]], fill=tuple(rgb[k]))
        for j, c in [(0, '#ffcf7d'), (50, '#beafff')]:
            line = project(xx[:, j], ts, zz[:, j])
            dr.line([tuple(q) for q in line[:, :2]], fill=c, width=2)

    if orbit_ring_heights:
        phi_ring = np.linspace(0, 2 * np.pi, 73)
        for th_val, r_val, ring_col in orbit_ring_heights:
            if lo <= th_val <= hi:
                rr = math.asinh(r_val) if scale == 'asinh' else r_val
                ring_pts = project(rr * np.cos(phi_ring), np.full_like(phi_ring, th_val), rr * np.sin(phi_ring))
                dr.line([tuple(q) for q in ring_pts[:, :2]], fill=ring_col, width=2)

    axis = project(np.zeros(2), np.array([lo, hi]), np.zeros(2))
    for a in np.linspace(0, 0.96, 25):
        v = axis[0, :2] * (1 - a) + axis[1, :2] * a
        u = axis[0, :2] * (1 - a - 0.02) + axis[1, :2] * (a + 0.02)
        dr.line([tuple(v), tuple(u)], fill='#6e8cab', width=2)

    for j, c, width in [(25, '#ffffff', 5)] + ([(20, '#8be4f2', 3), (30, '#e1a5f4', 3)] if neighbors else []):
        line = project(xx[:, j], ts, zz[:, j])
        dr.line([tuple(q) for q in line[:, :2]], fill=c, width=width)

    if section is not None:
        row = OUT['extraRows'][section]
        a, b = radial(np.array(row['re']), np.array(row['im']), scale)
        line = project(a, np.full(len(a), row['t']), b)
        dr.line([tuple(q) for q in line[:, :2]], fill='#ffe3ac', width=5)

    for root in OUT['roots']:
        if lo <= root['t'] <= hi:
            a, b = radial(np.array(root['re']), np.array(root['im']), scale)
            q = project(a, root['t'], b)
            x, y = q[:2]
            dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=PINK, outline='#ffffff', width=2)

    if show_compass:
        dr.line((138, float(axis[0, 1]), 138, float(axis[1, 1])), fill='#46647f', width=2)
        text(dr, (186, 246), 't ↑', 24, FG)
        for t in np.linspace(lo, hi, 6):
            y = float(project(0, t, 0)[1])
            dr.line((131, y, 145, y), fill=MUTED, width=2)
            text(dr, (121, y - 12), f'{t:.1f}' if hi - lo < 12 else f'{t:g}', 21, MUTED, anchor='ra')
        text(dr, (190, 807), 'Pivot axis: Re ζ = Im ζ = 0', 22, PINK)
        text(dr, (190, 836), 'Radial asinh scale (phase exact)' if scale == 'asinh' else 'Raw complex-output scale', 21, CYAN)
        text(dr, (1180, 836), 'White: σ = ½ trajectory', 21, FG, anchor='ra')
        draw_orbit_compass(dr, 1135, 305, 38, az)
    return project


def overview_frame(progress, phase, title='Zeta in color, 3D, and rotation', chapter=1, total=14):
    im, dr = base(title, chapter, total)
    geometry(im, dr, phase)
    panel(dr, 'SWIRLING RIBBONS, STILL ZEROS', [
        ('Watch the 29 pink zeros down the central axis: they never move!', FG),
        'Every ribbon point (u, t, v) = (Re ζ, t, Im ζ) orbits horizontally by α.',
        'Nonzero ribbons sweep in circles of radius |ζ(s)|.',
        'At a zero (u = 0, v = 0), 0·cos α + 0·sin α = 0 for every α.',
    ], ["X'(α) = u cos α + v sin α", "Y'(α) = t   (height fixed)", "Z'(α) = −u sin α + v cos α"])
    legend(dr)
    return im


@lru_cache(1)
def history_assets():
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import hsv_to_rgb
    outputs = []
    for kind in ('contours', 'phase', 'magnitude'):
        fig = Figure(figsize=(5.2, 2.65), dpi=100, facecolor=BG)
        canvas = FigureCanvasAgg(fig)
        ax = fig.add_subplot(111, projection='3d' if kind == 'magnitude' else None, facecolor=BG)
        if kind == 'contours':
            ax.contour(SIG, T, RE, levels=[0], colors=[CYAN], linewidths=0.8)
            ax.contour(SIG, T, IM, levels=[0], colors=[AMBER], linewidths=0.8)
            ax.axvline(0.5, color='white', linewidth=0.8, linestyle='--')
            ax.set_xlim(0, 1)
            ax.set_ylim(1, 101)
        elif kind == 'phase':
            ph = (np.angle(RE + 1j * IM) + np.pi) / (2 * np.pi)
            rgb = hsv_to_rgb(np.stack([ph, np.full_like(ph, 0.72), np.full_like(ph, 0.8)], axis=-1))
            ax.imshow(rgb, extent=[0, 1, 1, 101], origin='lower', aspect='auto', interpolation='nearest')
            ax.axvline(0.5, color='white', linewidth=0.8, linestyle='--')
        else:
            ss, tt = np.meshgrid(SIG[::2], T[::10])
            magnitude = np.hypot(RE[::10, ::2], IM[::10, ::2])
            ax.plot_surface(ss, tt, magnitude, cmap='magma', linewidth=0, antialiased=False, rcount=200, ccount=26)
            ax.set_zlabel('|ζ|', color=FG, labelpad=0)
            ax.view_init(25, -59)
            ax.set_box_aspect((1, 2, 1))
            for axis in [ax.xaxis, ax.yaxis, ax.zaxis]:
                axis.pane.fill = False
        ax.set_xlabel('σ', color=FG, labelpad=0)
        ax.set_ylabel('t', color=FG, labelpad=0)
        ax.set_xticks([0, 0.5, 1])
        ax.set_yticks([1, 51, 101])
        ax.tick_params(colors=MUTED, labelsize=9, pad=1)
        for spine in ax.spines.values():
            spine.set_color('#29405a')
        fig.subplots_adjust(left=0.09, right=0.97, bottom=0.16, top=0.98)
        canvas.draw()
        outputs.append(Image.fromarray(np.asarray(canvas.buffer_rgba())[:, :, :3].copy()))
    return tuple(outputs)


def history_frame(progress, phase, title='How people have pictured zeta and its angles', chapter=2, total=14):
    im, dr = base(title, chapter, total, tag='ESTABLISHED VISUAL METHODS  •  COMPUTED EXAMPLES ON SHARED DATA')
    assets = history_assets()
    boxes = [(97, 256), (668, 256), (97, 585), (668, 585)]
    names = ['Component zero contours', 'Phase hue = arg ζ(s)', 'Height = |ζ| over (σ, t)', 'Rotating 3D output: (Re ζ, t, Im ζ)']
    for i, ((x, y), name) in enumerate(zip(boxes, names)):
        active = min(3, int(progress * 4)) == i
        dr.rounded_rectangle((x - 7, y - 8, x + 526, y + 315), 12, outline=CYAN if active else '#29405a', width=2)
        text(dr, (x + 7, y + 3), name, 22, FG, True)
        if i == 0:
            text(dr, (x + 25, y + 31), 'Re ζ = 0', 17, CYAN, True)
            text(dr, (x + 215, y + 31), 'Im ζ = 0', 17, AMBER, True)
            im.paste(assets[i].resize((520, 250), Image.Resampling.LANCZOS), (x, y + 58))
        elif i < 3:
            im.paste(assets[i], (x, y + 43))
        else:
            inset = Image.new('RGB', (W, H), BG)
            di = ImageDraw.Draw(inset)
            geometry(inset, di, phase, show_compass=False)
            crop = inset.crop((270, 218, 1010, 829)).resize((325, 267), Image.Resampling.LANCZOS)
            im.paste(crop, (x + 92, y + 36))
    panel(dr, 'ANGLES & GEOMETRY IN PRIOR WORK', [
        ('Contours separate Re ζ = 0 and Im ζ = 0.', FG),
        'Phase portraits encode complex angle arg ζ as hue.',
        'Arias-de-Reyna X-Ray maps link contours to ζ′ = 0.',
        'Graph2 turns complex angle into physical 3D rotation.',
        'Sources: Wegert (2010); Stopple; NIST DLMF; Arias-de-Reyna.',
    ])
    text(dr, (100, 939), 'Shared sampled domain: 0 ≤ σ ≤ 1, 1 ≤ t ≤ 101', 23, MUTED)
    return im


def geometry_frame(progress, phase, title='Why the surface looks like ribbons', chapter=3, total=14):
    im, dr = base(title, chapter, total)
    geometry(im, dr, phase, scale='raw' if progress < 0.48 else 'asinh')
    panel(dr, 'ACTUAL OUTPUT VS CHOSEN SPIRAL', [
        ('σ and t locate the input in [0, 1] × [1, 101].', FG),
        'Re ζ and Im ζ form the horizontal radial vector.',
        'Earlier prescribed mode twisted inputs by φ(t) = 2π(t−1)/10.',
        'Here, every twist is driven by ζ(σ + it) itself.',
        'Linked input view retains σ when 3D ribbons overlap.',
    ], ['s = σ + it', 'ζ(s) = u + iv', 'Point = (u, t, v)'])
    legend(dr)
    return im


def xy_map(x, y, rect, xr, yr):
    x0, y0, x1, y1 = rect
    return (
        x0 + (np.asarray(x) - xr[0]) / (xr[1] - xr[0]) * (x1 - x0),
        y1 - (np.asarray(y) - yr[0]) / (yr[1] - yr[0]) * (y1 - y0),
    )


def rotation_pivot_frame(progress, phase, title='The rotation equation: swirling ribbons, motionless zeros', chapter=4, total=14):
    im, dr = base(title, chapter, total, tag='EXPLICIT 3D TURNTABLE EQUATION  •  DAZZLING RIBBONS VS MOTIONLESS ZEROS')
    alpha = (2 * np.pi * (progress * 2.5)) % (2 * np.pi)
    deg_now = int(round(math.degrees(alpha))) % 360

    piv = ROT['pivotComparison']
    z1 = piv['zero1']
    gr = piv['gramFalseCrossing']
    rz = piv['realZeroFalseCrossing']

    wide_mode = progress < 0.50
    lo, hi = (10.0, 50.0) if wide_mode else (13.0, 26.2)
    scale_mode = 'asinh' if wide_mode else 'raw'
    dr.rounded_rectangle((84, 236, 646, 882), 16, fill='#0b1627', outline='#263c57', width=2)
    hdr = 'Full zeta ribbons (t = 10..50): 10 motionless zeros' if wide_mode else 'Zoom (t = 13..26.2, raw): 3 motionless zeros'
    text(dr, (104, 250), hdr, 19, FG, True)

    rings = [(gr['t'], gr['absZeta'], AMBER), (27.8, 2.1, CYAN), (39.5, 2.4, AMBER)] if wide_mode else [(gr['t'], gr['absZeta'], AMBER)]
    proj = geometry(im, dr, phase, lo=lo, hi=hi, scale=scale_mode, sheet=True, neighbors=not wide_mode,
                    center_xy=(362, 548), scale_xy=(212, 206), az_override=alpha, el_override=0.14,
                    show_compass=False, orbit_ring_heights=rings)
    draw_orbit_compass(dr, 586, 318, 32, alpha, 'α')

    # Highlight Gram spoke vs stationary zero points on top of the dazzling ribbon
    gr_rx, gr_rz = radial(gr['re'], gr['im'], scale_mode)
    p_ax = proj(0.0, gr['t'], 0.0)
    p_gr = proj(gr_rx, gr['t'], gr_rz)
    dr.line((float(p_ax[0]), float(p_ax[1]), float(p_gr[0]), float(p_gr[1])), fill=AMBER, width=4)
    gx, gy = float(p_gr[0]), float(p_gr[1])
    dr.polygon([(gx, gy - 10), (gx + 10, gy), (gx, gy + 10), (gx - 10, gy)], fill=AMBER, outline='#ffffff')

    # Re-emphasize motionless pink zero pearls on top of ribbon so viewer sees them locked in place
    for root in OUT['roots']:
        if lo <= root['t'] <= hi:
            q0 = project_zero = proj(0.0, root['t'], 0.0)
            zx, zy = float(q0[0]), float(q0[1])
            dr.ellipse((zx - 8, zy - 8, zx + 8, zy + 8), fill=PINK, outline='#ffffff', width=2)

    text(dr, (104, 814), 'Pink points: ζ(½ + it_k) = 0  →  100% STILL on axis!', 19, PINK, True)
    text(dr, (104, 844), 'Amber spoke (t = 17.85): ribbon swirls around r = 2.34 ring', 18, AMBER)

    # Middle-right column (x = 662..1228): 1) Clear Equation, 2) Live Substitution, 3) Waveform
    dr.rounded_rectangle((662, 236, 1228, 470), 16, fill='#0e1e33', outline=CYAN, width=2)
    text(dr, (682, 250), '3D HORIZONTAL ROTATION EQUATION', 20, CYAN, True)
    text(dr, (682, 282), 'Write ζ(σ + it) = u + iv.  Rotate around t-axis by α:', 18, MUTED)
    text(dr, (686, 316), "X'(α) =  u cos α + v sin α", 25, FG, True)
    text(dr, (686, 352), "Y'(α) =  t      (height never changes)", 23, CYAN, True)
    text(dr, (686, 388), "Z'(α) = −u sin α + v cos α", 25, FG, True)
    text(dr, (682, 432), "Complex form:  X' + iZ' = e^(−iα) ζ(s)    |    X'² + Z'² = |ζ|²", 18, AMBER, True)

    # Live plug-in box updating every frame with current angle alpha!
    sx_gram = math.cos(alpha) * gr['re'] + math.sin(alpha) * gr['im']
    sz_gram = -math.sin(alpha) * gr['re'] + math.cos(alpha) * gr['im']
    dr.rounded_rectangle((662, 484, 1228, 696), 16, fill='#0b1627', outline='#2c4766', width=2)
    text(dr, (682, 498), f'LIVE PLUG-IN AT α = {deg_now:03d}°', 20, FG, True)
    text(dr, (682, 532), f"Ribbon belly (t = 17.85):  u = +2.34,  v = 0.00", 18, AMBER, True)
    text(dr, (682, 558), f"  X' = 2.34 cos({deg_now:03d}°) = {sx_gram:+.2f},   Z' = {sz_gram:+.2f}  (SWIRLS!)", 18, FG)
    text(dr, (682, 598), 'Every pink zeta zero (all 29 roots):  u = 0,  v = 0', 18, PINK, True)
    text(dr, (682, 626), f"  X' = 0·cos({deg_now:03d}°) + 0·sin({deg_now:03d}°) = 0.000", 19, FG, True)
    text(dr, (682, 656), "  Z' = 0.000,  Y' = t_k   ⇒  POINT STAYS STILL!", 19, PINK, True)

    # Compact synchronized X'(alpha) trace
    dr.rounded_rectangle((662, 710, 1228, 882), 16, fill='#0b1627', outline='#263c57', width=2)
    text(dr, (682, 720), "Screen position X'(α) over a full 360° turn", 18, FG, True)
    rect = (720, 752, 1200, 848)
    dr.rectangle(rect, fill='#08111f', outline='#29405a')
    for deg in (0, 90, 180, 270, 360):
        xx, _ = xy_map(deg, 0, rect, (0, 360), (-2.6, 2.6))
        dr.line((xx, rect[1], xx, rect[3]), fill='#1e3148', width=1)
        text(dr, (xx, rect[3] + 5), f'{deg}°', 16, MUTED, anchor='ma')
    _, yy0 = xy_map(0, 0, rect, (0, 360), (-2.6, 2.6))
    dr.line((rect[0], yy0, rect[2], yy0), fill='#4a6785', width=1)
    text(dr, (rect[0] - 8, yy0), '0', 16, MUTED, anchor='rm')

    degs = np.degrees(np.array(piv['alphasRadians']))
    for info, col, w in [(gr, AMBER, 3), (rz, CYAN, 2), (z1, PINK, 4)]:
        ax_pts, ay_pts = xy_map(degs, np.array(info['screenXSampled']), rect, (0, 360), (-2.6, 2.6))
        dr.line(list(zip(ax_pts, ay_pts)), fill=col, width=w)
    cx_line, _ = xy_map(deg_now, 0, rect, (0, 360), (-2.6, 2.6))
    dr.line((cx_line, rect[1], cx_line, rect[3]), fill='#ffffff', width=2)
    for info, col in [(gr, AMBER), (z1, PINK)]:
        sx_n = math.cos(alpha) * info['re'] + math.sin(alpha) * info['im']
        _, cy_pt = xy_map(deg_now, sx_n, rect, (0, 360), (-2.6, 2.6))
        dr.ellipse((cx_line - 5, cy_pt - 5, cx_line + 5, cy_pt + 5), fill=col, outline='#ffffff', width=2)

    panel(dr, 'WHY ZEROS NEVER MOVE', [
        ('Dazzling ribbons show nonzero |ζ(s)| orbiting the axis.', FG),
        'Every point with |ζ| > 0 traces a horizontal circle of radius |ζ|.',
        'At α = 90°, Gram point (Im ζ = 0) crosses X\' = 0, then swings away.',
        'At a true zero, u = 0 and v = 0 simultaneously.',
        'Multiplying (0, 0) by any rotation matrix always returns (0, 0).',
    ], ["[X']   [ cos α  sin α ] [u]", "[Z'] = [−sin α  cos α ] [v]", "(u,v)=(0,0) ⇒ (X',Z')=(0,0)"])
    text(dr, (90, 916), 'Pure horizontal turntable (el = const): all 29 pink zeros stay pixel-locked while ribbons whirl 360°.', 22, FG)
    return im


def coloring_frame(progress, phase, title='Colors measure sensitivity, invariant under rotation', chapter=5, total=14):
    mode = 'hue' if progress < 0.52 else 'gray' if progress < 0.74 else 'combined'
    im, dr = base(title, chapter, total, tag='ANALYTIC DERIVATIVES  •  CAMERA-INVARIANT COLOR SCALE')
    geometry(im, dr, phase, gmode=mode)
    labels = {'hue': 'HUE ONLY', 'gray': 'MONOTONE GRAYSCALE', 'combined': 'HUE × GRAYSCALE'}
    panel(dr, labels[mode], [
        ('Turning the camera never changes a point’s color.', FG),
        'Cool blue: smaller |ζ′|.  Warm red/gold: larger |ζ′|.',
        'Brightness b = 0.35 + 0.65 × (2/π) atan(|ζ′|).',
        'No artificial directional light fakes shadows during orbit.',
    ], ['ζ′ = a + ib', '∇ Im ζ = (b, a)', '|∇ Im ζ| = |ζ′|'])
    legend(dr, mode=mode)
    return im


def zeros_frame(progress, phase, title='Close-up: ribbons whirling around stationary zeros', chapter=6, total=14):
    index = [0, 4, 14, 28][min(3, int(progress * 4))]
    root = OUT['roots'][index]
    lo = max(1, root['t'] - 2.5)
    hi = min(101, root['t'] + 2.5)
    im, dr = base(title, chapter, total, tag='FULL MULTICOLORED RIBBON  •  STATIONARY ZERO HINGE')
    geometry(im, dr, phase, lo, hi, scale='raw', sheet=True, neighbors=True, section=index,
             orbit_ring_heights=[(min(hi - 0.3, root['t'] + 1.4), 1.25, AMBER)])
    panel(dr, f'ZERO {index + 1} OF 29  (MOTIONLESS)', [
        (f"t ≈ {root['t']:.10f}", FG),
        f"Re ζ ≈ {root['re']:.2e},   Im ζ ≈ {root['im']:.2e}",
        'Full ribbon sheet whirls 360° while pink zero stays pixel-still.',
        'Hardy Z flips sign across this height in both Python & Julia.',
        'Finite floating-point evidence, not an interval certificate.',
    ], ["X'(α) = 0·cos α + 0·sin α = 0", f"σ ≈ {root['sigma']:.16f}", f"|ζ| ≈ {root['residual']:.2e}"])
    legend(dr)
    return im


def endon_winding_frame(progress, phase, title='Looking down the height axis: end-on complex winding', chapter=7, total=14):
    im, dr = base(title, chapter, total, tag='END-ON PROJECTION ALONG t  •  HARDY Z & RIEMANN–SIEGEL ANGLE')
    # Left panel: 3D critical-line curve tilting smoothly toward top-down end-on view
    tilt = 0.5 - 0.5 * math.cos(2 * np.pi * progress)
    el_now = 0.16 + 1.32 * tilt  # tilts up to ~85 degrees!
    dr.rounded_rectangle((84, 240, 610, 875), 16, fill='#0b1627', outline='#263c57', width=2)
    text(dr, (104, 254), f'3D critical trajectory  (tilt = {math.degrees(el_now):.0f}° toward t-axis)', 21, FG, True)
    proj = geometry(im, dr, phase, lo=1, hi=101, scale='asinh', sheet=False, neighbors=False,
                    center_xy=(348, 565), scale_xy=(210, 225), az_override=0.6 + np.pi * progress, el_override=el_now, show_compass=False)

    t_cur = 1.0 + 100.0 * progress
    crit_col = D['sigma'].index(0.5)
    idx_cur = int(np.argmin(np.abs(T - t_cur)))
    re_c, im_c = radial(RE[idx_cur, crit_col], IM[idx_cur, crit_col], 'asinh')
    p3 = proj(re_c, T[idx_cur], im_c)
    dr.ellipse((float(p3[0]) - 9, float(p3[1]) - 9, float(p3[0]) + 9, float(p3[1]) + 9), fill=CYAN, outline='#ffffff', width=2)
    text(dr, (104, 834), f'Climbing height: t = {T[idx_cur]:.2f}   (3D separates loops vertically)', 20, CYAN)

    # Right panel: True 1:1 End-On (Re zeta, Im zeta) complex plane
    dr.rounded_rectangle((632, 240, 1226, 875), 16, fill='#0b1627', outline='#263c57', width=2)
    text(dr, (654, 254), 'End-on view along t:  (Re ζ(½ + it), Im ζ(½ + it))', 22, FG, True)
    sq = (682, 302, 1176, 796)
    dr.rectangle(sq, fill='#08111f', outline='#29405a')

    re_line = RE[:, crit_col]
    im_line = IM[:, crit_col]
    g_line = G[:, crit_col]
    ux, uz = radial(re_line, im_line, 'asinh')
    lim = float(max(np.max(np.abs(ux)), np.max(np.abs(uz)))) * 1.10

    ox, oy = xy_map(0.0, 0.0, sq, (-lim, lim), (-lim, lim))
    dr.line((sq[0], oy, sq[2], oy), fill='#324c69', width=2)
    dr.line((ox, sq[1], ox, sq[3]), fill='#324c69', width=2)
    for r_ring in (0.5, 1.0, 1.5, 2.0):
        rx, _ = xy_map(r_ring, 0.0, sq, (-lim, lim), (-lim, lim))
        rad_px = abs(rx - ox)
        if rad_px < (sq[2] - sq[0]) * 0.49:
            dr.ellipse((ox - rad_px, oy - rad_px, ox + rad_px, oy + rad_px), outline='#18293e', width=1)

    px_all, py_all = xy_map(ux, uz, sq, (-lim, lim), (-lim, lim))
    # Faint full trajectory backdrop
    dr.line(list(zip(px_all, py_all)), fill='#20364f', width=2)
    # Active colored trail up to idx_cur
    end_i = max(2, idx_cur + 1)
    seg_cols = color((g_line[:end_i - 1] + g_line[1:end_i]) / 2.0, 'hue')
    for k in range(end_i - 1):
        dr.line((px_all[k], py_all[k], px_all[k + 1], py_all[k + 1]), fill=tuple(seg_cols[k].tolist()), width=3)

    # Rotating phase vector ray from origin (0, 0) to current point
    dr.line((ox, oy, px_all[idx_cur], py_all[idx_cur]), fill=AMBER, width=3)
    dr.ellipse((ox - 9, oy - 9, ox + 9, oy + 9), fill=PINK, outline='#ffffff', width=2)
    dr.ellipse((px_all[idx_cur] - 7, py_all[idx_cur] - 7, px_all[idx_cur] + 7, py_all[idx_cur] + 7), fill=CYAN, outline='#ffffff', width=2)

    passed_zeros = sum(1 for r in OUT['roots'] if r['t'] <= T[idx_cur])
    text(dr, (660, 808), f'Origin pivot (0, 0):  {passed_zeros} / 29 critical-line zeros passed', 20, PINK, True)
    text(dr, (660, 838), 'asinh(|ζ|) radial display  ·  Re ζ horizontal, Im ζ vertical', 19, MUTED)

    panel(dr, 'ROTATION IN COMPLEX PLANE', [
        ('Sighting down t removes height and exposes winding.', FG),
        '−θ(t) rotates the complex ray clockwise across 4 quadrants.',
        'Real Hardy Z(t) sets signed amplitude along that ray.',
        'Every simple sign flip of Z(t) shoots straight through (0, 0).',
        'All 29 zeros share one 2D origin, separated by t in 3D.',
    ], ['ζ(½ + it) = e^(−iθ(t)) Z(t)', 'Z(t) ∈ ℝ,   Z(t_k) = 0', '⇒  ζ(½ + it_k) = (0, 0)'])
    text(dr, (90, 916), f"Hardy decomposition checked on grid: max |ζ − e^(−iθ)Z| = {ROT['endOnWinding']['hardyDecompositionMaxError']:.2e}", 23, FG)
    return im


def compression_frame(progress, phase, title='Compress radius while preserving every angle', chapter=8, total=14):
    raw = progress < 0.45
    im, dr = base(title, chapter, total, tag='PHASE-EXACT RADIAL TRANSFORM  •  ZERO PIVOTS UNCHANGED')
    geometry(im, dr, phase, scale='raw' if raw else 'asinh')
    panel(dr, 'RAW RADIUS' if raw else 'ASINH COMPRESSED RADIUS', [
        ('Every complex angle arg ζ(s) stays identical.', FG),
        'Max phase difference across 102,051 samples: 1.4 × 10⁻¹⁶ rad.',
        'Zero radius maps to zero; sinh recovers exact raw radius.',
        'Colors continue to measure original uncompressed |ζ′|.',
    ], ['C(w) = (asinh|w| / |w|) w', 'arg C(w) = arg w', 'C(0) = 0'])
    legend(dr)
    return im


def proof_frame(progress, phase, title='Exact rotation identities, checks, and external proof', chapter=9, total=14):
    im, dr = base(title, chapter, total, tag='SEPARATE IDENTITIES, FINITE COMPUTATION, AND CITED PROOF')
    if progress > 0.42:
        text(dr, (112, 255), 'EXTERNAL FORMAL RESULT (CITED CONTEXT)', 26, CYAN, True)
        text(dr, (112, 304), 'Nontrivial ζ(s) = 0  ⇒  Re(s) = ½', 38, FG, True)
        entries = [
            ('20 November 2026', 'Levent Alpöge + Claude', 'Proof announcement: alpo.ge/remark.pdf'),
            ('21 November 2026', 'Lean community and Mathlib', 'Formal certification statement'),
            ('Independent verification', 'Andrew Sutherland · MIT', 'math.mit.edu/~drew/grh/'),
        ]
        for i, (date, who, what) in enumerate(entries):
            y = 385 + i * 150
            dr.rounded_rectangle((103, y, 1192, y + 130), 14, fill='#111f31', outline='#29405a', width=2)
            text(dr, (127, y + 15), date, 24, CYAN, True)
            text(dr, (127, y + 49), who, 29, FG, True)
            text(dr, (127, y + 89), what, 23, MUTED)
        panel(dr, 'ATTRIBUTION AND SCOPE', [
            ('The external proof constrains nontrivial zero locations.', FG),
            'We have not rebuilt its formal proof locally.',
            'Python & Julia independently verify our finite meshes and loops.',
            'Visual geometry illustrates consequences; it is not a proof.',
        ])
        text(dr, (103, 903), 'leanprover-community.github.io/blog/posts/riemann-hypothesis/', 24, MUTED)
        return im

    statements = [
        ('1  3D Orbit Pivot', 'sx(α) = Re(e^(−iα) ζ),   sx² + dz² = |ζ|²', 'sx(α) = 0 for all α  ⇔  Re ζ = Im ζ = 0  ⇔  ζ(s) = 0'),
        ('2  Phase-Exact Scale', 'C(w) = (asinh|w| / |w|) w,   asinh|w| / |w| > 0', 'Preserves every rotation angle arg w and every zero pivot'),
        ('3  Derivative Color & Winding', '|∇ Im ζ| = |ζ′(s)|   (Cauchy–Riemann)', 'F_c(c+u) = ζ′(c)u + ½ζ″(c)u² + …  ⇒  1 turn if ζ′≠0, 2 if ζ′=0'),
    ]
    active = min(2, int(progress / 0.42 * 3))
    for i, (head, a, b) in enumerate(statements):
        top = 254 + i * 204
        dr.rounded_rectangle((95, top, 1198, top + 180), 16, fill='#142b3b' if i == active else '#101d2d', outline=CYAN if i == active else '#263b51', width=2)
        text(dr, (122, top + 18), head, 27, CYAN, True)
        text(dr, (122, top + 68), a, 28, FG, True)
        text(dr, (122, top + 124), b, 24, MUTED)
    panel(dr, 'THREE EVIDENCE LAYERS', [
        ('1. Exact algebraic & holomorphic identities.', FG),
        ('2. Independent Python + Julia numerical checks.', FG),
        ('3. Cited external formal theorem.', FG),
        'Keeping these distinct prevents visual overclaiming.',
    ])
    text(dr, (100, 912), 'Identities hold wherever ζ is analytic (away from s = 1).', 24, MUTED)
    return im


@lru_cache(4)
def local_phase_tile(center_index: int, size_px: int = 212) -> Image.Image:
    grid = np.array(ROT['localOrigins']['centers'][center_index]['phaseGridLocalDiff'], dtype=float)
    wrapped_ang = np.mod(grid, 2 * np.pi)
    q = np.clip((wrapped_ang / (np.pi / 2)).astype(int), 0, 3)
    rgb = QUAD_COLORS[q[::-1]]
    return Image.fromarray(rgb).resize((size_px, size_px), Image.Resampling.NEAREST)


def local_origins_frame(progress, phase, title='Rotating around input points: saddles, Speiser, and 29 turns', chapter=10, total=14):
    im, dr = base(title, chapter, total, tag='LOCAL-ORIGIN PHASE LOOPS  •  SPEISER CRITERION  •  29 BOUNDARY TURNS')
    centers = ROT['localOrigins']['centers']
    # Show: [0] Simple zero #1, [1] Strip stationary saddle (sigma ~ 0.965), [3] Shifted center (+0.01)
    cards = [
        (0, 'Simple zero #1  (σ = ½)', 'Δζ turns: 1 / 1 / 1', 'Around 0: 1 / 1 / 1', PINK),
        (1, 'Strip saddle: ζ′(c) = 0 (σ = 0.965)', 'Δζ turns: 2 / 2 / 2', 'Around 0: 0 / 0 / 0  (ζ ≠ 0)', AMBER),
        (3, 'Center shifted +0.01 from ζ′ = 0', 'Δζ turns: 2 / 2 / 1', 'Shrinks to 1 turn when r < 2|d|', CYAN),
    ]
    theta_probe = 2 * np.pi * ((progress * 3.0) % 1.0)
    for col_i, (c_idx, heading, line1, line2, accent) in enumerate(cards):
        x0 = 88 + col_i * 382
        y0 = 240
        active = min(2, int(progress * 3.6)) == col_i and progress < 0.78
        dr.rounded_rectangle((x0, y0, x0 + 366, y0 + 332), 14, fill='#0d1a2d', outline=accent if active else '#29405a', width=2)
        text(dr, (x0 + 14, y0 + 10), heading, 19, FG, True)
        tile = local_phase_tile(c_idx, 204)
        tx, ty = x0 + 18, y0 + 44
        im.paste(tile, (tx, ty))
        cx, cy = tx + 102, ty + 102
        for r_val in (0.08, 0.04, 0.01):
            rp = r_val / 0.08 * 98.0
            dr.ellipse((cx - rp, cy - rp, cx + rp, cy + rp), outline='#08111f', width=2)
        # Moving probe dot on outer circle
        px = cx + 96.0 * math.cos(theta_probe)
        py = cy - 96.0 * math.sin(theta_probe)
        dr.ellipse((px - 5, py - 5, px + 5, py + 5), fill='#ffffff', outline='#08111f', width=1)
        dr.line((cx - 5, cy, cx + 5, cy), fill='#ffffff', width=2)
        dr.line((cx, cy - 5, cx, cy + 5), fill='#ffffff', width=2)

        c_meta = centers[c_idx]
        text(dr, (tx + 214, ty + 8), 'Radii:', 17, MUTED)
        text(dr, (tx + 214, ty + 32), '0.08 / .04 / .01', 17, FG, True)
        text(dr, (tx + 214, ty + 72), f"|ζ| ≈ {c_meta['zeta']['abs']:.2f}" if c_meta['zeta']['abs'] > 1e-4 else '|ζ| ≈ 0', 18, accent, True)
        text(dr, (tx + 214, ty + 102), f"|ζ′| ≈ {c_meta['zetaPrime']['abs']:.2f}" if c_meta['zetaPrime']['abs'] > 1e-4 else '|ζ′| ≈ 0', 18, FG)
        text(dr, (x0 + 16, y0 + 258), line1, 20, accent, True)
        text(dr, (x0 + 16, y0 + 290), line2, 18, MUTED)

    # Bottom full-strip boundary winding plot
    dr.rounded_rectangle((88, 590, 1218, 882), 16, fill='#0b1627', outline=CYAN if progress >= 0.72 else '#263c57', width=2)
    text(dr, (112, 604), 'Counterclockwise boundary winding around [0, 1] × [1, 101]  →  29 full turns', 22, FG, True)
    rect = (168, 652, 930, 828)
    dr.rectangle(rect, fill='#08111f', outline='#29405a')
    for yv in (0, 10, 20, 29):
        _, yy = xy_map(0, yv, rect, (0, 1), (-3, 32))
        dr.line((rect[0], yy, rect[2], yy), fill=PINK if yv == 29 else '#1f334b', width=2 if yv == 29 else 1)
        text(dr, (rect[0] - 10, yy), str(yv), 19, PINK if yv == 29 else MUTED, anchor='rm')

    full_b = ROT['boundaryWinding']['fullStrip']
    bp = np.array(full_b['sampledProgress'])
    bt = np.array(full_b['sampledTurns'])
    bx, by = xy_map(bp, bt, rect, (0, 1), (-3, 32))
    dr.line(list(zip(bx, by)), fill='#2a4868', width=2)
    cut = max(2, int(len(bp) * min(1.0, progress * 1.15)))
    dr.line(list(zip(bx[:cut], by[:cut])), fill=CYAN, width=4)
    dr.ellipse((bx[cut - 1] - 6, by[cut - 1] - 6, bx[cut - 1] + 6, by[cut - 1] + 6), fill=PINK, outline='#ffffff', width=2)
    text(dr, ((rect[0] + rect[2]) / 2, rect[3] + 14), 'Normalized perimeter progress around strip boundary', 19, MUTED, anchor='ma')

    text(dr, (952, 658), 'Band split near Zero #1:', 19, CYAN, True)
    text(dr, (952, 690), 'ζ(s) bands:   0 / 1 / 0', 20, FG, True)
    text(dr, (952, 722), 'ζ(s − 0.12):  0 / 0 / 1', 19, MUTED)
    text(dr, (952, 768), 'Full strip [0,1]×[1,101]:', 19, CYAN, True)
    text(dr, (952, 800), '29 boundary turns =', 20, PINK, True)
    text(dr, (952, 830), '29 cell-winding roots', 20, FG, True)

    panel(dr, 'LOCAL LOOPS & SPEISER', [
        ('Color = quadrant of ζ(s) − ζ(c).', FG),
        'Simple point / zero (ζ′ ≠ 0): 1 turn (360°).',
        'Derivative saddle (ζ′ = 0): 2 turns (720°), while ζ ≠ 0.',
        'Speiser (1934): RH ⇔ no ζ′ = 0 in 0 < Re(s) < ½.',
        'Finite loops checked in Python & Julia; not an all-t proof.',
    ], ['F_c(u) = ζ(c+u) − ζ(c)', 'ζ′(c) ≠ 0 ⇒ 1 turn', 'ζ′(c) = 0 ⇒ 2 turns'])
    text(dr, (90, 916), 'Translation invariance: (ζ + C) − (ζ(c) + C) = ζ − ζ(c). Local differences detect ζ′ = 0; fixed 0 detects ζ = 0.', 21, MUTED)
    return im


def chart_axes(dr, rect, xr, yr, xticks, yticks, xlabel, ylabel):
    x0, y0, x1, y1 = rect
    dr.rectangle(rect, fill='#0c1727')
    for x in xticks:
        a, _ = xy_map(x, 0, rect, xr, yr)
        dr.line((a, y0, a, y1), fill='#263e56', width=1)
        text(dr, (a, y1 + 15), f'{x:g}', 21, MUTED, anchor='ma')
    for y in yticks:
        _, b = xy_map(0, y, rect, xr, yr)
        dr.line((x0, b, x1, b), fill='#263e56', width=1)
        text(dr, (x0 - 13, b), f'{y:g}', 21, MUTED, anchor='rm')
    text(dr, ((x0 + x1) / 2, y1 + 49), xlabel, 24, MUTED, anchor='ma')
    text(dr, (x0, y0 - 47), ylabel, 26, FG, True)


def primes_frame(progress, phase, title='Zero heights drive phase rotation in the prime staircase', chapter=11, total=14):
    im, dr = base(title, chapter, total, tag='CLASSICAL EXPLICIT FORMULA  •  ZERO HEIGHTS AS LOG-PHASE FREQUENCIES')
    p = OUT['primes']
    k = [0, 5, 10, 29][min(3, int(progress * 4))]
    detail = progress > 0.82
    xr = (90, 100) if detail else (2, 100)
    yr = (88, 96) if detail else (-8.4, 3.2)
    rect = (155, 300, 1190, 730)
    chart_axes(dr, rect, xr, yr, list(range(90, 101, 2)) if detail else [2, 20, 40, 60, 80, 100],
               [88, 90, 92, 94, 96] if detail else [-8, -6, -4, -2, 0, 2],
               'Arithmetic cutoff x  (phase angle rotates as γ log x)',
               'Weighted count ψ(x)' if detail else 'ψ(x) − x: oscillatory sum of rotating zero waves')
    xx, yy = [0], [0.0]
    for n in range(1, 101):
        xx.extend([n, n])
        yy.extend([p['integerPsi'][n - 1], p['integerPsi'][n]])
    xx = np.array(xx)
    yy = np.array(yy) - (0 if detail else xx)
    mask = (xx >= xr[0]) & (xx <= xr[1])
    a, b = xy_map(xx[mask], yy[mask], rect, xr, yr)
    dr.line(list(zip(a, b)), fill=CYAN, width=3)

    x = np.array(p['x'])
    v = np.array(p['approximations'][str(k)]) - (0 if detail else x)
    mask = (x >= xr[0]) & (x <= xr[1])
    a, b = xy_map(x[mask], v[mask], rect, xr, yr)
    dr.line(list(zip(a, b)), fill=PURPLE, width=4)

    for j in p['jumps']:
        if xr[0] <= j['n'] <= xr[1]:
            a, b = xy_map(j['n'], j['atPsi0'] - (0 if detail else j['n']), rect, xr, yr)
            if j['exponent'] == 1:
                dr.ellipse((a - 6, b - 6, a + 6, b + 6), fill=PINK)
            else:
                dr.polygon([(a, b - 8), (a + 8, b), (a, b + 8), (a - 8, b)], fill=AMBER)

    text(dr, (170, 817), '—  Exact ψ', 24, CYAN)
    text(dr, (420, 817), f'—  {k} zero pairs', 24, PURPLE)
    text(dr, (775, 817), '●  Prime', 24, PINK)
    dr.polygon([(984, 824), (992, 832), (984, 840), (976, 832)], fill=AMBER)
    text(dr, (1005, 817), 'Higher power', 24, AMBER)
    error = next(e for e in p['errors'] if e['pairs'] == k)
    panel(dr, f'{k} ROTATING ZERO PAIRS', [
        ('Each ρ = ½ ± iγ rotates with phase angle γ log x.', FG),
        '25 primes and 10 higher prime powers through 100.',
        f"Half-integer RMS error: {error['halfIntegerRmse']:.4f} (98 points).",
        'Waves superpose globally; one loop never labels one prime.',
    ], ['−2 Re(x^ρ / ρ)', 'Angle = γ log x'])
    text(dr, (100, 875), 'ψ_K(x) = x − log(2π) − ½ log(1 − x⁻²) − 2 Re Σ x^ρ / ρ', 24, FG)
    text(dr, (100, 915), 'Finite zero sums ring and overshoot; not an instant primality detector.', 23, MUTED)
    return im


def scale_frame(progress, phase, title='What carries to higher heights?', chapter=12, total=14):
    im, dr = base(title, chapter, total, tag='EXACT ROTATION GEOMETRY  •  EVALUATION ACCURACY MUST SCALE')
    scale_path = V1_ROOT / 'math' / 'scale-check.json'
    if scale_path.exists() and progress > 0.14:
        evidence = json.loads(scale_path.read_text(encoding='utf-8'))
        groups = evidence['groups']
        rect = (153, 319, 1180, 738)
        xr = (2, 4.02)
        yr = (-14, 26)
        chart_axes(dr, rect, xr, yr, [math.log10(g['t']) for g in groups], [-12, -6, 0, 6, 12, 18, 24],
                   'Height t (logarithmic spacing)', 'Maximum |computed ζ − 50-digit reference ζ|')
        dr.rectangle((100, 742, 1220, 781), fill=BG)
        for g in groups:
            x, _ = xy_map(math.log10(g['t']), 0, rect, xr, yr)
            text(dr, (x, 751), f"{g['t']:,.0f}", 22, MUTED, anchor='ma')
        dr.rectangle((85, 299, 142, 749), fill=BG)
        for e in [-12, -6, 0, 6, 12, 18, 24]:
            _, y = xy_map(2, e, rect, xr, yr)
            text(dr, (141, y), f'10^{e}', 20, MUTED, anchor='rm')
        for method, c in [('fixed128', PINK), ('doubled', CYAN)]:
            values = np.array([g['methods'][method]['errors']['zeta']['maxAbsoluteError'] for g in groups])
            xs = np.array([math.log10(g['t']) for g in groups])
            a, b = xy_map(xs, np.log10(values), rect, xr, yr)
            dr.line(list(zip(a, b)), fill=c, width=4)
            for u, v in zip(a, b):
                dr.ellipse((u - 7, v - 7, u + 7, v + 7), fill=c)
        text(dr, (170, 833), '—  Fixed N = 128', 25, PINK)
        text(dr, (587, 833), '—  Scaled N (up to 5,064)', 25, CYAN)
        panel(dr, 'SPARSE PROBES UP TO t = 10,000', [
            ('Rotation & derivative identities hold everywhere.', FG),
            'Fixed N = 128 fails above the original window.',
            'At t = 10,000, N = 5,064 gave max |ζ error| = 4.56 × 10⁻¹⁰.',
            '20 sparse probes do not validate a full high-t mesh.',
        ])
        text(dr, (100, 914), 'Higher heights also require finer Δt sampling so fast phase turns do not alias.', 24, MUTED)
        return im

    cards = [
        ('3D Pivot & Phase Identities', 'sx² + dz² = |ζ|² and asinh phase preservation hold at any height.', 'EXACT'),
        ('Summation Cutoff N(t)', 'Euler–Maclaurin terms must grow with height t; verify against 50-digit probes.', 'MEASURE'),
        ('Angular Sampling Δt', 'Phase windings accelerate with log t; coarse steps can miss turns.', 'RESOLVE'),
        ('Explicit-Formula Tails', 'More zeros sharpen prime steps, while truncated tails still oscillate.', 'BOUND'),
    ]
    active = min(3, int(progress / 0.14 * 4))
    for i, (title_, body, label) in enumerate(cards):
        y = 255 + i * 153
        dr.rounded_rectangle((100, y, 1195, y + 132), 14, fill='#143042' if i == active else '#101d2c', outline=CYAN if i == active else '#29405a', width=2)
        text(dr, (125, y + 16), title_, 27, FG, True)
        wrapped(dr, (125, y + 57), body, 800, 24, MUTED)
        text(dr, (1165, y + 22), label, 22, CYAN, True, anchor='ra')
    panel(dr, 'PROMISE AND LIMIT', [
        ('Exact geometry extends; fixed numerical settings do not.', FG),
        'Unwrapping phase requires adjacent steps below π radians.',
        'Test evaluation accuracy and step size before trusting renders.',
    ])
    return im


def novelty_frame(progress, phase, title='An instrument for asking sharper questions', chapter=13, total=14):
    im, dr = base(title, chapter, total, tag='REPRODUCIBLE INTEGRATION  •  NO CLAIM OF A NEW THEOREM')
    geometry(im, dr, phase)
    panel(dr, 'WHAT EDITION 2 CONNECTS', [
        ('3D axis rotation unmasks single-angle false crossings.', FG),
        'End-on projection links 3D ribbons to (0, 0) phase winding.',
        'Local loops separate 1-turn zeros from 2-turn ζ′ = 0 saddles.',
        'Every visual claim is backed by Python + Julia checks.',
    ])
    text(dr, (100, 911), 'Built on Wegert, Stopple, NIST DLMF, Belovas–Sabaliauskas, Arias-de-Reyna, Speiser & Montgomery–Vaughan.', 22, MUTED)
    return im


def outro_frame(progress, phase, title='Explore rotation and phase loops in Graph2', chapter=14, total=14):
    im, dr = base(title, chapter, total, tag='OPEN-SOURCE WINDOWS LAB  •  REPRODUCIBLE RECEIPTS')
    geometry(im, dr, phase)
    panel(dr, 'EXPLORE IN GRAPH2', [
        ('github.com/UserLevelUp/graph2', FG),
        'Orbit Zeta 3D surface, End-on view, Local origins & Contours.',
        'Mark Noon — human co-creator and research direction.',
        'Managed with Recur warps, Eventness capsules & trace IDs.',
        'Scientific scenes from data; illustrative clips labeled.',
    ], ['recur reveal', 'recur warp list'])
    text(dr, (100, 911), 'Graph2  ·  Edition 2: Zeta in Color, 3D, and Rotation', 24, MUTED)
    return im


SCENES = {
    'overview': overview_frame,
    'history': history_frame,
    'geometry': geometry_frame,
    'rotation_pivot': rotation_pivot_frame,
    'coloring': coloring_frame,
    'zeros': zeros_frame,
    'endon_winding': endon_winding_frame,
    'compression': compression_frame,
    'proof': proof_frame,
    'local_origins': local_origins_frame,
    'primes': primes_frame,
    'scale': scale_frame,
    'novelty': novelty_frame,
    'outro': outro_frame,
}


def chapter_config(identifier, script=None):
    if script and script.exists():
        raw = json.loads(script.read_text(encoding='utf-8'))
        chapters = raw.get('chapters', raw) if isinstance(raw, dict) else raw
        for i, c in enumerate(chapters):
            if str(c.get('id')) == identifier:
                return c, i + 1, len(chapters)
    return {'id': identifier, 'visual_kind': identifier}, list(SCENES).index(identifier) + 1 if identifier in SCENES else 1, len(SCENES)


def render_frame(kind, p, phase, title=None, chapter=1, total=14):
    fn = SCENES.get(kind, overview_frame)
    kw = {'chapter': chapter, 'total': total}
    if title:
        kw['title'] = title
    return fn(p, phase, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', default='01_overview')
    ap.add_argument('--kind')
    ap.add_argument('--duration', type=float, default=12)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--out')
    ap.add_argument('--script', default=str(ROOT / 'script.json'))
    ap.add_argument('--stills', action='store_true')
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    ROOT.joinpath('renders').mkdir(exist_ok=True, parents=True)
    c, index, total = chapter_config(args.chapter, Path(args.script))
    kind = args.kind or c.get('visual_kind', 'overview')
    title = c.get('title')
    duration = args.duration
    if args.stills:
        results = []
        chapters = json.loads(Path(args.script).read_text(encoding='utf-8'))['chapters']
        for i, ch in enumerate(chapters):
            k = ch['visual_kind']
            p = ROOT / 'renders' / f'preview-{k}.png'
            render_frame(k, 0.56, 0.18, ch.get('title'), chapter=i + 1, total=len(chapters)).save(p)
            results.append(str(p))
        print(json.dumps({'stills': results}))
        return
    out = Path(args.out) if args.out else ROOT / 'renders' / f'{args.chapter}.mp4'
    out.parent.mkdir(exist_ok=True, parents=True)
    if args.preview:
        render_frame(kind, 0.42, 0.18, title, index, total).save(out.with_suffix('.png'))
        print(out.with_suffix('.png'))
        return
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [exe, '-y', '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(args.fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)]
    log = out.with_suffix('.ffmpeg.log')
    start = time.monotonic()
    frames = round(duration * args.fps)
    last_key, last_bytes = None, None
    with log.open('wb') as stderr:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=stderr, stdout=subprocess.DEVNULL,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        try:
            for i in range(frames):
                progress = i / max(1, frames - 1)
                step = int(i / args.fps * 12)
                phase = (step % 144) / 144
                if step != last_key:
                    last_bytes = render_frame(kind, progress, phase, title, index, total).tobytes()
                    last_key = step
                proc.stdin.write(last_bytes)
                if i % max(1, args.fps * 8) == 0:
                    print(f'{args.chapter}: {i}/{frames} frames, {time.monotonic() - start:.1f}s', flush=True)
        finally:
            proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError(f'ffmpeg failed ({code}); see {log}')
    metadata = {
        'traceId': 'graph.riemann.video.rotation.animation',
        'chapter': args.chapter,
        'kind': kind,
        'frames': frames,
        'fps': args.fps,
        'duration': frames / args.fps,
        'size': [W, H],
        'renderSeconds': time.monotonic() - start,
        'sourceHashes': {
            'surface-data.json': hashlib.sha256((DATA / 'surface-data.json').read_bytes()).hexdigest(),
            'output-data.json': hashlib.sha256((DATA / 'output-data.json').read_bytes()).hexdigest(),
            'rotation-data.json': hashlib.sha256(ROT_PATH.read_bytes()).hexdigest(),
        },
        'rendererSha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'output': {'path': str(out), 'bytes': out.stat().st_size, 'sha256': hashlib.sha256(out.read_bytes()).hexdigest()},
    }
    out.with_suffix('.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(json.dumps({'chapter': args.chapter, 'duration': metadata['duration'], 'seconds': round(metadata['renderSeconds'], 1)}))


if __name__ == '__main__':
    main()
