"""Reproducible scientific views and self-contained WebGL lab for Graph2.

consumer: graph.riemann.surface.data
publish: graph.riemann.surface.viewer
consumer: graph.riemann.surface.shading
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import base64
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib import animation
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parent
COLORS = ['#244e9b', '#1c9ec0', '#52c7b0', '#f2d96b', '#f69745', '#d93435']
CMAP = LinearSegmentedColormap.from_list('slope-temperature', COLORS)
BG = '#0b1220'
FG = '#dce7f4'
BRIGHTNESS_FLOOR = 0.35


def slope_brightness(gradient):
    """Camera-independent grayscale mask from the original-coordinate tilt.

    This modulates sRGB channel values; it is not physical lighting or a claim
    of perceptually monotone luminance for the combined multicolor palette.
    """
    return BRIGHTNESS_FLOOR + (1 - BRIGHTNESS_FLOOR) * (2 / np.pi) * np.arctan(gradient)


def slope_palettes(gmax):
    """Dense, shared color stops for Plotly and Matplotlib, with fixed g range."""
    # Plotly's WebGL surface texture accepts at most 256 palette stops.
    positions = np.linspace(0, 1, 256)
    anchors = np.array([[int(c[k:k+2], 16) for k in (1, 3, 5)] for c in COLORS]) / 255
    rgb = np.column_stack([np.interp(positions, np.linspace(0, 1, len(COLORS)), anchors[:, channel]) for channel in range(3)])
    brightness = slope_brightness(positions * gmax)[:, None]
    def stops(colors):
        integers = np.rint(np.clip(colors, 0, 1) * 255).astype(int)
        return [[float(p), '#%02x%02x%02x' % tuple(c)] for p, c in zip(positions, integers)]
    return {'combined': stops(rgb * brightness), 'hue': stops(rgb),
            'gray': stops(np.repeat(brightness, 3, axis=1))}

HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Graph2 | Zeta geometry in 3D</title>
<style>
*{box-sizing:border-box}[hidden]{display:none!important}body{margin:0;background:#0b1220;color:#dae5f5;font:14px system-ui,sans-serif}
header{padding:20px 26px 12px;border-bottom:1px solid #26364c;display:flex;align-items:center;justify-content:space-between;gap:24px}
h1{font-size:25px;font-weight:600;margin:4px 0 7px}h2{font-size:15px;font-weight:600;margin:18px 0 10px}.eyebrow{font-size:11px;letter-spacing:2px;color:#76d4da;text-transform:uppercase}
.formula{font-size:14px;color:#a9bad1}.badge{border:1px solid #39536e;border-radius:20px;padding:8px 12px;font-size:12px;color:#a9c8dd;white-space:nowrap}
main{display:grid;grid-template-columns:minmax(0,1fr) 294px;min-height:calc(100vh - 110px)}#plot{height:calc(100vh - 450px);min-height:380px}#inputPlot{height:260px}.fieldTitle{margin:8px 25px 4px;color:#a9c8dd;font-size:13px}
aside{padding:2px 20px 20px;border-left:1px solid #26364c;background:#101b2c;overflow:auto}button,select,input{font:inherit}button,select{background:#192b42;border:1px solid #3a526b;color:#e0eaf8;border-radius:7px;padding:8px 10px;cursor:pointer}button:hover{background:#254362}button.active{background:#29627b;border-color:#67ccd2}button:disabled{opacity:.55}select{width:100%}.cameras{display:grid;grid-template-columns:1fr 1fr;gap:7px}
label{display:block;margin:11px 0;font-size:13px}input[type=checkbox]{accent-color:#6fd4ce;vertical-align:middle;margin-right:8px}input[type=range]{width:100%;accent-color:#6fd4ce}.hint{font-size:12px;line-height:1.55;color:#a5b6ca}.legend{font-size:12px;line-height:1.8}.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px}.foot{padding:4px 25px 16px;color:#94a8c0;font-size:12px;line-height:1.5}#status{color:#84d6d3;padding:8px 0;min-height:32px}.divider{border-top:1px solid #2a3a50;margin-top:16px;padding-top:8px}.feature{font-size:12px;color:#bdcddd;line-height:1.6}.feature b{color:#eef4ff}#rangeLabel{float:right;color:#8ed6d3}
dialog{background:#101b2c;color:#dae5f5;border:1px solid #476480;border-radius:10px;max-width:95vw;width:1100px;padding:16px}dialog a{color:#8ed6d3}dialog::backdrop{background:#000b}dialog video{width:100%;max-height:75vh;display:block;margin-top:12px}dialog button{float:right}
.outputBand{margin:12px 24px;padding:12px 16px;border-left:3px solid #f294e4;background:#142339;line-height:1.6}#outputBand:not([hidden]) ~ #plot{height:60vh;min-height:480px}.primeToolbar{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}#primeDialog{max-height:94vh;overflow:auto}#zeroWaveLabel{font-size:13px}
@media(max-width:850px){main{grid-template-columns:1fr}aside{border-left:0;border-top:1px solid #26364c}#plot{height:65vh}header{padding:15px}.badge{display:none}}
</style><script>__PLOTLY__</script></head><body>
<header><div><div class="eyebrow">Graph2 · geometric experiment</div><h1 id="viewTitle">The full critical strip, spiraling upward</h1><div class="formula" id="viewFormula"></div></div><div class="badge" id="viewBadge">t ∈ [1, 101]</div></header>
<main><section><div id="outputBand" hidden class="outputBand"><b>The shape now comes from ζ itself</b><br><span id="outputFormula">(X,Y,Z) = (Re ζ(σ + it), t, Im ζ(σ + it))</span><br><span class="hint">The highlighted curve follows σ = ½. Pink marks numerical zeros. Original σ coordinates remain in the input plane below.</span></div><div id="proofBand" hidden style="margin:12px 24px;padding:12px 16px;border-left:3px solid #76d4da;background:#142339;line-height:1.6"><b>External theorem → spiral coordinates</b><br>Within 0 &lt; σ &lt; 1: ζ(σ + it) = 0 ⇒ σ = ½ ⇒ X = Z = 0.<br><span class="hint">Pink: numerical zeros. Amber diamond: a nonzero axis point. Surface color: |ζ′|. The center is not itself a zero detector.</span></div><div id="plot"></div><div class="fieldTitle"><span id="fieldTitle">Input plane · zeros marked at σ = ½</span><label for="inputCoordinates">Input coordinates</label><select id="inputCoordinates"><option value="standard">Standard · x = Re(s), critical line at ½</option><option value="centered">Centered · u = Re(s) − ½, critical line at 0</option></select></div><div id="inputPlot"></div><div class="foot" id="viewFoot"></div></section>
<aside><h2>Geometry</h2><label for="viewMode">Choose a 3D representation</label><select id="viewMode"><option value="output">True zeta · full output surface</option><option value="strip">Input strip · prescribed spiral</option><option value="proof">RH theorem · colored spiral</option><option value="input">Input x–y plane · critical line at ½</option><option value="surface">Imaginary-height surface</option><option value="winding">Actual zeta winding curve</option><option value="cone">Outline cone · critical-line colors</option></select><div id="geometryNote" class="hint" style="margin-top:10px"></div><p><button id="openOutput">Open true zeta view</button> <button id="openPrimes" style="margin-top:8px">Compare with primes</button></p><div id="outputControls" hidden><label for="outputFocus">Inspect a zero or comparison</label><select id="outputFocus"><option value="all">All heights · t = 1–101</option><option value="nonzero">Nonzero critical-line point</option></select><label for="radialScale">Radial display scale</label><select id="radialScale"><option value="asinh">asinh radius · reveals detail</option><option value="raw">Raw ζ coordinates</option></select><label><input id="outputSurface" type="checkbox" checked>Full σ ∈ [0,1] surface</label><label><input id="outputNeighbors" type="checkbox">Compare σ = 0.4 and 0.6</label><div id="outputEvidence" class="hint"></div></div><p><button id="openProof">Open RH theorem mode</button></p><div id="proofControls" hidden><label for="proofFocus">Inspect a height</label><select id="proofFocus"><option value="all">All heights · t = 1–101</option><option value="nonzero">Nonzero axis point · t ≈ 17.846</option></select><p><button id="proofSources">Theorem, sources &amp; scope</button></p><div class="hint">Use the camera buttons or drag to orbit. The base-strip video has no theorem annotations and is disabled in this mode.</div></div><h2>Camera</h2><div class="cameras"><button data-camera="perspective" class="active">Perspective</button><button data-camera="front">End-on · x / z</button><button data-camera="side">Side · z / t</button><button data-camera="top">Front · x / t</button></div><p><button id="playRotation">Play rotating view</button></p><div class="hint">12-second full-range video of the selected geometry. Drag the live plot to orbit any selected window.</div>
<h2>Height window <span id="rangeLabel">1–101</span></h2><select id="window"><option value="100">Full range · t = 1–101</option><option value="25">25-unit detail window</option><option value="10">10-unit detail window</option><option value="5">5-unit detail window</option></select><label for="center">Window center</label><input id="center" type="range" min="1" max="101" value="51" step="0.25" disabled><label class="meshOnly"><input id="full" type="checkbox">Full mesh · Δt = 0.05</label><div class="hint" id="resolutionNote"></div>
<h2>Zeta color</h2><label for="colorMode">Derivative color and grayscale</label><select id="colorMode"><option value="combined">Hue + grayscale brightness</option><option value="hue" selected>Hue only · original</option><option value="gray">Grayscale only</option></select><div class="hint" id="shadingNote">Grayscale brightness follows |ζ′|, independently of camera light.</div><div style="height:10px;margin-top:10px;border-radius:4px;background:linear-gradient(to right,#595959,#f9f9f9)"></div><div class="hint" id="grayCaption">Smaller → larger |ζ′| · brightness floor 35%</div>
<h2>Geometric overlays</h2><label class="heightOnly"><input id="plane" type="checkbox" checked>z = 0 reference plane</label><label><input id="critical" type="checkbox" checked><span id="criticalLabel">Critical line · u = 0</span></label><label class="coneOnly"><input id="coneGuide" type="checkbox" checked>Cone guide</label><label><input id="zeros" type="checkbox" checked><span id="zeroLabel">Numerically refined ζ = 0</span></label><label><input id="near" type="checkbox">Near-zero samples · |ζ| &lt; 0.1</label><div class="zeroContours"><label><input id="imag" type="checkbox">Im ζ = 0 contours · white</label><label><input id="real" type="checkbox">Re ζ = 0 contours · mint</label></div><div class="surfaceOnly"><label><input id="stationary" type="checkbox" checked>Stationary saddles · ζ′ ≈ 0</label><label><input id="sections" type="checkbox">t-section ridges / valleys</label><label><input id="rapid" type="checkbox">Rapid curvature change</label>
<div class="legend"><span class="dot" style="background:#ff8bdf"></span>Zeta zero &nbsp; <span class="dot" style="background:#fff"></span>Im ζ = 0<br><span class="dot" style="background:#78efd6"></span>Re ζ = 0 &nbsp; <span class="dot" style="background:#aab7ff"></span>Critical trace<br><span class="dot" style="background:#abff85"></span>Stationary saddle (not a ζ zero)</div></div>
<div class="divider"><h2>Read the geometry</h2><div class="hint" id="readGeometry"></div><div id="status">Loading geometry…</div><div id="features" class="feature"></div></div>
</aside></main><dialog id="primeDialog"><button id="closePrimes">Close prime comparison</button><h2>How zeta zeros contribute to the prime-power staircase</h2><p class="hint">The arithmetic axis x is independent of zero height t. No zero or loop is labeled as a prime. ψ(x) sums log(p) over prime powers pᵏ ≤ x; at each jump ψ₀ uses the midpoint.</p><div class="primeToolbar"><label>Zero pairs<select id="primePairs"><option value="0">0 · baseline only</option><option value="5">First 5 pairs</option><option value="10">First 10 pairs</option><option value="29" selected>All 29 pairs · t ≤ 101</option></select></label><label>Vertical display<select id="primeScale"><option value="error">Subtract x · expose oscillations</option><option value="raw">Weighted count ψ</option></select></label><label>Arithmetic range<select id="primeRange"><option value="all">2–100</option><option value="detail">90–100 · includes 96 and 97</option></select></label></div><div id="primePlot" style="height:360px"></div><p id="primeScope" class="hint"></p><p id="primeErrors" class="hint"></p><h2 id="zeroWaveLabel">One zero pair</h2><div id="zeroWavePlot" style="height:180px"></div><p class="formula">ψ₀(x) ≈ x − log(2π) − ½ log(1 − x⁻²) − 2 Re Σ exp(ρ log x) / ρ, with ρ = σ + it.</p><p class="hint">The finite approximation omits the remaining zeros. Increasing the cutoff need not improve every point. 0 and 1 are not primes; the explicit-formula view starts at x = 2.</p><p class="hint"><a href="https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf" target="_blank" rel="noopener">Montgomery–Vaughan, §12.1, Theorem 12.5</a> · Exact prime classifications here come from an integer sieve; they are the comparison data, not predictions of the truncated sum.</p></dialog><dialog id="proofDialog"><button id="closeProof">Close source panel</button><h2>What is being applied?</h2><p>For 0 &lt; σ &lt; 1 and 1 ≤ t ≤ 101, the external RH theorem implies ζ(σ + it) = 0 ⇒ σ = ½. The endpoints σ = 0 and 1 remain visible as context.</p><p>Our reversible input embedding has X = (t/10)(σ − ½) cos φ, Y = t, Z = (t/10)(σ − ½) sin φ, with φ = 2π(t − 1)/10. Hence √(X² + Z²) = (t/10)|σ − ½|. Applying the theorem puts zeros on its central axis. This elementary coordinate consequence is not a reconstruction of the formal proof.</p><h2>Three different kinds of evidence</h2><p><b>External formal result:</b> the November 21, 2026 Lean FRO / Mathlib statement reports certification of the released Alpöge/Claude proof. The linked community source is pinned for inspection. We have not compiled or rechecked that Lean development locally.</p><p><b>Coordinate algebra:</b> radius zero means σ = ½ because t &gt; 0. It does not mean ζ = 0. At t ≈ 17.8455995404 on the axis, |ζ| ≈ 2.34018.</p><p><b>Local numerical evidence:</b> the plotted 29 roots were found by full-strip search and unconstrained refinement. Neither these samples nor this rendering certify the root count or prove RH. Surface colors remain the original |ζ′| samples; the theorem supplies no new color rule, root heights, simplicity claim, or prime labels.</p><p id="proofVersion" class="hint" style="overflow-wrap:anywhere"></p><ul id="proofLinks"></ul><p class="hint">Use Numerical checks for the local search, boundary count, precision and symmetry evidence.</p></dialog><dialog id="checksDialog"><button id="closeChecks">Close checks</button><h2>Numerical checks · the full strip, 1 ≤ t ≤ 101</h2><div id="checksDetails" class="hint"></div><p><button id="inspectAxis">Inspect a nonzero axis point</button></p><img id="rootCheckImage" alt="Independent root discovery and boundary count" style="width:100%"><img id="symmetryCheckImage" alt="Completed zeta reflection symmetry" style="width:100%"></dialog><dialog id="rotationDialog"><button id="closeRotation">Close video</button><h2 id="rotationTitle">Rotating perspective · full range t = 1–101</h2><video id="rotationVideo" controls loop preload="none"></video></dialog><script>
const D=__DATA__;
const CHECKS=__CHECKS__,CHECK_IMAGES=__CHECK_IMAGES__,PROOF=__PROOF__,OUT=__OUTPUT_DATA__;
const el=id=>document.getElementById(id), graph=el('plot');
const scales=__SLOPE_SCALES__;
const slopeBrightness=g=>.35+.65*(2/Math.PI)*Math.atan(g);
const gmax=Math.max(...D.gradient.map(r=>Math.max(...r)));
const zmin=Math.min(...D.im.map(r=>Math.min(...r))),zmax=Math.max(...D.im.map(r=>Math.max(...r)));
const curvatureSorted=D.curvatureChange.flat().filter(Number.isFinite).sort((a,b)=>a-b),curvatureThreshold=curvatureSorted[Math.floor(.99*(curvatureSorted.length-1))];
const camera=(x,y,z,top=false,ortho=false)=>({eye:{x,y,z},center:{x:0,y:0,z:0},up:top?{x:0,y:1,z:0}:{x:0,y:0,z:1},projection:{type:ortho?'orthographic':'perspective'}});
const cameras={perspective:camera(1.9,-2.1,1.5),front:camera(0,-3,.001,false,true),side:camera(3,0,.001,false,true),top:camera(0,0,3,true,true)};
let currentCamera=structuredClone(cameras.perspective),cameraMode='perspective',ready=false,busy=false;
const videos={surface:'__VIDEO__',winding:'__WINDING_VIDEO__',cone:'__CONE_VIDEO__',strip:'__STRIP_VIDEO__'};
__CURVE_SCRIPT__
__STRIP_SCRIPT__
__CHECKS_SCRIPT__
__PROOF_SCRIPT__
__OUTPUT_SCRIPT__
__PRIMES_SCRIPT__
__GUIDED_VIDEO_SCRIPT__
function interval(){let w=+el('window').value,c=+el('center').value;let lo=Math.max(1,Math.min(101-w,c-w/2));return[lo,lo+w]}
function line(kind,name,color,visible,lo,hi,dash){let x=[],y=[],z=[];for(const c of D.contours.filter(c=>c.kind===kind)){for(const p of c.points){if(p[1]>=lo&&p[1]<=hi){x.push(p[0]);y.push(p[1]);z.push(p[2]);}else{x.push(null);y.push(null);z.push(null);}}x.push(null);y.push(null);z.push(null);}return{type:'scatter3d',mode:'lines',x,y,z,name,visible,line:{color,width:3,dash:dash||'solid'},hoverinfo:'skip',showlegend:false}}
function traces(){if(el('viewMode').value==='output')return outputTraces();if(el('viewMode').value==='proof')return proofTraces();if(el('viewMode').value==='strip')return stripTraces();if(el('viewMode').value!=='surface')return curveTraces();const[lo,hi]=interval(),stride=el('full').checked?1:2,rows=[];D.t.forEach((v,i)=>{if(v>=lo&&v<=hi&&i%stride===0)rows.push(i)});if(!rows.length)return[];const mode=el('colorMode').value;let custom=rows.map(i=>D.sigma.map((s,j)=>[D.re[i][j],D.gradient[i][j],D.dsigma[i][j],D.dt[i][j],D.k[i][j],D.h[i][j],D.curvatureChange[i][j],slopeBrightness(D.gradient[i][j])]));
el('shadingNote').textContent=mode==='hue'?'Original hue scale. The grayscale mask is disabled.':mode==='gray'?'Grayscale only: a brighter gray means greater steepness. This is independent of camera lighting.':'Grayscale brightness multiplies the existing colors. Both hue and brightness encode the same |∇z|; perceived brightness also depends on hue.';
let out=[{type:'surface',name:'Imaginary zeta',x:D.sigma,y:rows.map(i=>D.t[i]),z:rows.map(i=>D.im[i]),surfacecolor:rows.map(i=>D.gradient[i]),colorscale:scales[mode],cmin:0,cmax:gmax,customdata:custom,colorbar:{title:{text:'|∇ Im ζ|'},thickness:14,len:.65,x:1.01,tickfont:{color:'#b9c9dc'}},lighting:{ambient:1,diffuse:0,specular:0,fresnel:0,roughness:1},hovertemplate:'σ=%{x:.4f}<br>t=%{y:.4f}<br>Im ζ=%{z:.6f}<br>Re ζ=%{customdata[0]:.6f}<br>|∇ Im ζ|=%{customdata[1]:.6f}<br>∂σ Im ζ=%{customdata[2]:.6f}<br>∂t Im ζ=%{customdata[3]:.6f}<br>K=%{customdata[4]:.6f}<br>H=%{customdata[5]:.6f}<br>|∇K|=%{customdata[6]:.6f}<br>Grayscale mask=%{customdata[7]:.4f}<extra></extra>'},
{type:'surface',name:'z=0',x:[0,1],y:[lo,hi],z:[[0,0],[0,0]],opacity:.16,colorscale:[[0,'#b5d4eb'],[1,'#b5d4eb']],showscale:false,hoverinfo:'skip',visible:el('plane').checked},
{type:'scatter3d',mode:'lines',name:'Critical trace',x:rows.map(()=>.5),y:rows.map(i=>D.t[i]),z:rows.map(i=>D.im[i][25]),line:{color:'#b4baff',width:4},hoverinfo:'skip',showlegend:false,visible:el('critical').checked}];
const zeros=D.zeros.filter(p=>p.t>=lo&&p.t<=hi);out.push({type:'scatter3d',mode:'markers',name:'Zeta zeros',x:zeros.map(p=>p.sigma),y:zeros.map(p=>p.t),z:zeros.map(()=>0),customdata:zeros.map(p=>[p.residual,p.gradient]),marker:{size:5,color:'#ff8bdf',line:{color:'#fff',width:1}},visible:el('zeros').checked,showlegend:false,hovertemplate:'Numerical ζ zero<br>σ=%{x}<br>t=%{y:.10f}<br>Residual=%{customdata[0]:.2e}<br>|ζ′|=%{customdata[1]:.5f}<extra></extra>'});
out.push(line('imaginary-zero','Im ζ=0','#ffffff',el('imag').checked,lo,hi),line('real-zero','Re ζ=0','#78efd6',el('real').checked,lo,hi),line('ridge','t-section ridge','#ffd289',el('sections').checked,lo,hi),line('valley','t-section valley','#b5a2ff',el('sections').checked,lo,hi));
let th=curvatureThreshold,pts=[],near=[];for(const i of rows)for(let j=0;j<D.sigma.length;j++){if(j%2===0&&D.curvatureChange[i][j]>=th)pts.push([D.sigma[j],D.t[i],D.im[i][j],D.curvatureChange[i][j]]);let abs=Math.hypot(D.re[i][j],D.im[i][j]);if(abs<.1)near.push([D.sigma[j],D.t[i],D.im[i][j],abs])}out.push({type:'scatter3d',mode:'markers',name:'Rapid curvature change',x:pts.map(p=>p[0]),y:pts.map(p=>p[1]),z:pts.map(p=>p[2]),customdata:pts.map(p=>p[3]),marker:{size:2,color:'#fff0aa'},visible:el('rapid').checked,showlegend:false,hovertemplate:'Rapid curvature change<br>σ=%{x}<br>t=%{y}<br>|∇K|=%{customdata:.5f}<extra></extra>'});
out.push({type:'scatter3d',mode:'markers',name:'Near-zero samples',x:near.map(p=>p[0]),y:near.map(p=>p[1]),z:near.map(p=>p[2]),customdata:near.map(p=>p[3]),marker:{size:3,color:'#ffb7e7',symbol:'circle-open'},visible:el('near').checked,showlegend:false,hovertemplate:'Sample |ζ| < 0.1<br>σ=%{x}<br>t=%{y}<br>|ζ|=%{customdata:.5f}<extra></extra>'});
const saddles=D.features.filter(p=>p.kind==='stationary-saddle'&&p.t>=lo&&p.t<=hi);out.push({type:'scatter3d',mode:'markers',name:'Stationary saddles',x:saddles.map(p=>p.sigma),y:saddles.map(p=>p.t),z:saddles.map(p=>p.z),customdata:saddles.map(p=>[p.absZeta,p.gradient,p.k]),marker:{size:5,color:'#abff85',symbol:'diamond'},visible:el('stationary').checked,showlegend:false,hovertemplate:'Stationary saddle · ζ′ ≈ 0<br>σ=%{x:.6f}<br>t=%{y:.6f}<br>|ζ|=%{customdata[0]:.6f}<br>|ζ′|=%{customdata[1]:.2e}<br>K=%{customdata[2]:.6f}<extra></extra>'});
el('rangeLabel').textContent=`${lo.toFixed(1)}–${hi.toFixed(1)}`;el('status').textContent=`${(rows.length*51).toLocaleString()} displayed samples · ${zeros.length} zero markers`;el('features').innerHTML=`<b>Curvature-change overlay</b><br>Top 1% of sampled |∇K| (≥ ${th.toPrecision(4)}). Boundary derivatives use one-sided differences.<br><br><b>Fixed slope scale</b><br>0 to ${gmax.toFixed(3)} across all windows.`;return out}
function layout(){if(el('viewMode').value==='output')return outputLayout();if(['strip','proof'].includes(el('viewMode').value))return stripLayout();if(el('viewMode').value!=='surface')return curveLayout();const[lo,hi]=interval();const axis=(title,range,hidden)=>({title:{text:title,font:{color:'#cad9eb',size:13}},range,visible:!hidden,color:'#96aec9',gridcolor:'#293f58',zerolinecolor:'#647d96',showbackground:false});const fit=cameraMode==='side'?Math.min(1,Math.max(.35,(graph.clientWidth-100)/760)):1;return{paper_bgcolor:'#0b1220',plot_bgcolor:'#0b1220',font:{color:'#dae5f5',family:'system-ui'},margin:{l:8,r:75,t:22,b:8},scene:{xaxis:axis('σ = Re(s)',[0,1],cameraMode==='side'),yaxis:axis('t = Im(s)',[lo,hi],cameraMode==='front'),zaxis:axis('Im ζ(s)',[zmin-.15,zmax+.15],cameraMode==='top'),aspectmode:'manual',aspectratio:{x:.75*fit,y:1.95*fit,z:.9*fit},camera:currentCamera},showlegend:false}}
let sceneKey='',redrawQueued=false;
async function draw(){
  if(busy){redrawQueued=true;return}
  busy=true;
  try{
    if(el('viewMode').value!=='input'){
      const key=[el('viewMode').value,...interval(),cameraMode,el('viewMode').value==='output'?el('radialScale').value:'',el('viewMode').value==='output'?el('outputSurface').checked:''].join(':'),rebuild=key!==sceneKey;
      const config={responsive:true,displaylogo:false,toImageButtonOptions:{format:'png',filename:'graph2-zeta-surface',width:1800,height:1100,scale:1}};
      // Recreate the WebGL scene for changed ranges/cameras. Plotly.react can
      // retain stale 3D axes even when the new trace positions have changed.
      if(rebuild){await Plotly.newPlot(graph,traces(),layout(),config);sceneKey=key;graph.on('plotly_relayout',e=>{if(e['scene.camera'])currentCamera=e['scene.camera']})}
      else await Plotly.react(graph,traces(),layout(),config);
    }
    await drawInputPlane();ready=true;
  }catch(e){el('status').textContent='Render error: '+e.message;throw e}
  finally{busy=false;if(redrawQueued){redrawQueued=false;draw()}}
}
for(const id of ['plane','critical','zeros','near','stationary','imag','real','sections','rapid','full','coneGuide'])el(id).addEventListener('change',draw);
el('colorMode').addEventListener('change',draw);
el('inputCoordinates').addEventListener('change',()=>{updateViewLabels();draw()});
el('window').addEventListener('change',()=>{el('center').disabled=+el('window').value===100;draw()});let debounce;el('center').addEventListener('input',()=>{clearTimeout(debounce);debounce=setTimeout(draw,100)});
document.querySelectorAll('[data-camera]').forEach(b=>b.addEventListener('click',()=>{cameraMode=b.dataset.camera;currentCamera=selectedCamera();document.querySelectorAll('[data-camera]').forEach(x=>x.classList.toggle('active',x===b));draw()}));
graph.on?.('plotly_relayout',()=>{});
el('playRotation').addEventListener('click',()=>{el('rotationTitle').textContent=el('viewTitle').textContent+' · full range · combined colors';el('rotationVideo').src=videos[el('viewMode').value];el('rotationDialog').showModal();el('rotationVideo').play().catch(()=>{})});el('closeRotation').addEventListener('click',()=>el('rotationDialog').close());el('rotationDialog').addEventListener('close',()=>el('rotationVideo').pause());
el('viewMode').addEventListener('change',()=>{if(el('viewMode').value==='output'){enterOutputMode();return}if(el('viewMode').value==='proof'){enterProofMode();return}cameraMode='perspective';currentCamera=selectedCamera();updateViewLabels();document.querySelectorAll('[data-camera]').forEach(b=>b.classList.toggle('active',b.dataset.camera==='perspective'));draw()});
setupOutput();setupPrimes();updateViewLabels();setupChecks();setupProof();currentCamera=selectedCamera();draw().then(setupGuidedVideo).catch(e=>{el('status').textContent='Render error: '+e.message});
</script></body></html>'''


def build_html(data):
    def video(name):
        movie=ROOT/name
        return 'data:video/mp4;base64,'+base64.b64encode(movie.read_bytes()).decode('ascii') if movie.exists() else ''
    text = HTML.replace('__PLOTLY__', get_plotlyjs()).replace('__DATA__', json.dumps(data, separators=(',', ':'))).replace('__SLOPE_SCALES__', json.dumps(slope_palettes(float(np.max(data['gradient']))))).replace('__VIDEO__',video('zeta-rotation.mp4')).replace('__WINDING_VIDEO__',video('zeta-winding-rotation.mp4')).replace('__CONE_VIDEO__',video('zeta-cone-rotation.mp4')).replace('__STRIP_VIDEO__',video('zeta-strip-rotation.mp4')).replace('__CURVE_SCRIPT__',(ROOT/'main.maths.riemann.surface.curves.js').read_text(encoding='utf-8')).replace('__STRIP_SCRIPT__',(ROOT/'main.maths.riemann.surface.strip.js').read_text(encoding='utf-8'))
    text=text.replace('__PROOF__', (ROOT/'rh-proof-source.json').read_text(encoding='utf-8')).replace('__PROOF_SCRIPT__',(ROOT/'main.maths.riemann.surface.proof.js').read_text(encoding='utf-8'))
    text=text.replace('__OUTPUT_DATA__',(ROOT/'output-data.json').read_text(encoding='utf-8')).replace('__OUTPUT_SCRIPT__',(ROOT/'main.maths.riemann.surface.output.js').read_text(encoding='utf-8')).replace('__PRIMES_SCRIPT__',(ROOT/'main.maths.riemann.surface.primes.js').read_text(encoding='utf-8'))
    text=text.replace('__GUIDED_VIDEO_SCRIPT__',(ROOT/'main.maths.riemann.surface.guided-video.js').read_text(encoding='utf-8'))
    checks={key:json.loads((ROOT/name).read_text(encoding='utf-8')) for key,name in [('root','root-checks.json'),('symmetry','symmetry-checks.json')] if (ROOT/name).exists()}
    check_images={key:'data:image/png;base64,'+base64.b64encode((ROOT/name).read_bytes()).decode('ascii') for key,name in [('root','zeta-root-checks.png'),('symmetry','zeta-symmetry-checks.png')] if (ROOT/name).exists()}
    text=text.replace('__CHECKS__',json.dumps(checks,separators=(',',':'))).replace('__CHECK_IMAGES__',json.dumps(check_images)).replace('__CHECKS_SCRIPT__',(ROOT/'main.maths.riemann.surface.checks.js').read_text(encoding='utf-8'))
    path = ROOT / 'zeta-surface.html'
    path.write_text(text, encoding='utf-8')
    return path


def plot_surface(data, lo=1, hi=101, stride=2, title=None, size=(14, 9), color_mode='combined'):
    fig = plt.figure(figsize=size, facecolor=BG)
    ax = fig.add_subplot(111, projection='3d', facecolor=BG, computed_zorder=False)
    sigma = np.array(data['sigma']); t = np.array(data['t'])
    rows = np.flatnonzero((t >= lo) & (t <= hi))[::stride]
    xx, yy = np.meshgrid(sigma, t[rows])
    im = np.array(data['im'])[rows]; gradient = np.array(data['gradient'])[rows]
    vmax = float(np.max(data['gradient']))
    norm = Normalize(0, vmax)
    cmap = LinearSegmentedColormap.from_list('slope-'+color_mode, slope_palettes(vmax)[color_mode], N=4096)
    surf = ax.plot_surface(xx, yy, im, facecolors=cmap(norm(gradient)), rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, zorder=1)
    # A wire outline and explicit intersection curves avoid hiding the surface behind an opaque plane.
    ax.plot([0,1,1,0,0],[lo,lo,hi,hi,lo],[0]*5,color='#a8c8dc',alpha=.55,lw=.8)
    ax.plot(np.full(len(rows),.5), t[rows],im[:,25],color='#afb9ff',lw=1.15)
    for contour in data['contours']:
        if contour['kind'] != 'imaginary-zero': continue
        p=np.array(contour['points']); mask=(p[:,1]>=lo)&(p[:,1]<=hi)
        p=p.copy();p[~mask,:]=np.nan
        ax.plot(p[:,0],p[:,1],p[:,2],color='#e6f3ff',lw=.7,alpha=.85)
    zeros=[p for p in data['zeros'] if lo<=p['t']<=hi]
    ax.scatter([p['sigma'] for p in zeros],[p['t'] for p in zeros],[0]*len(zeros),s=20,c='#ff8bdf',edgecolors='white',linewidths=.4,depthshade=False,zorder=10)
    ax.set(xlim=(0,1),ylim=(lo,hi),zlim=(np.min(data['im'])-.15,np.max(data['im'])+.15))
    ax.set_xlabel('σ = Re(s)',labelpad=12,color=FG);ax.set_ylabel('t = Im(s)',labelpad=14,color=FG);ax.set_zlabel('Im ζ(s)',labelpad=10,color=FG)
    ax.set_box_aspect((1.45,3.8,1.7))
    for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:
        axis.set_pane_color((.04,.08,.14,.2));axis._axinfo['grid']['color']=(.2,.3,.4,.35)
    ax.tick_params(colors='#a6bbd3',labelsize=9)
    cbar=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,shrink=.57,pad=.035,aspect=27)
    cbar.set_label('|∇ Im ζ| = |ζ′|',color=FG,labelpad=12);cbar.ax.tick_params(colors=FG,labelsize=9);cbar.outline.set_edgecolor('#4b647f')
    fig.text(.055,.94,title or 'Imaginary zeta · slope-colored 3D surface',color=FG,size=19,weight='bold')
    labels={'combined':'hue × grayscale slope brightness', 'hue':'original hue only', 'gray':'grayscale slope brightness only'}
    fig.text(.055,.905,f'σ ∈ [0, 1]   ·   t ∈ [{lo:g}, {hi:g}]   ·   z = Im ζ(σ + it)   ·   {labels[color_mode]}',color='#9dc4d9',size=11)
    fig.text(.055,.055,'Pink: refined ζ zeros     White curves: Im ζ = 0     Lavender: critical-line trace',color=FG,size=10)
    fig.text(.055,.028,'Axes stretched; original-coordinate colors. Curves/markers are foreground guides. Plane crossing alone does not imply ζ = 0.',color='#96abc2',size=9)
    fig.subplots_adjust(left=.01,right=.92,bottom=.09,top=.89)
    return fig,ax


def render_stills(data):
    paths=[]
    for name,elev,azim in [('perspective',26,-54),('front',0,-90),('side',0,0),('top',90,-90)]:
        fig,ax=plot_surface(data,title=f'Imaginary zeta · {name} view')
        ax.view_init(elev=elev,azim=azim)
        if name!='perspective':ax.set_proj_type('ortho')
        hidden={'front':ax.yaxis,'side':ax.xaxis,'top':ax.zaxis}.get(name)
        if hidden is not None:
            hidden.set_ticks([]);hidden.set_label_text('')
        if name=='front':ax.set_box_aspect((2.3,.05,2.4))
        if name=='side':ax.set_box_aspect((.05,3.8,2))
        if name=='top':ax.set_box_aspect((1.9,3.8,.05))
        p=ROOT/f'zeta-{name}.png';fig.savefig(p,dpi=150,facecolor=BG);plt.close(fig);paths.append(p)
        print('Rendered',p.name,flush=True)
    fig,ax=plot_surface(data,lo=12,hi=28,stride=1,title='A closer look · saddle ripples and plane crossings')
    ax.view_init(elev=26,azim=-55)
    p=ROOT/'zeta-detail.png';fig.savefig(p,dpi=150,facecolor=BG);plt.close(fig);paths.append(p)
    from PIL import Image,ImageOps,ImageDraw
    thumb=(960,617); montage=Image.new('RGB',(1920,1234),BG)
    for i,p in enumerate(paths[:4]):
        img=Image.open(p).convert('RGB');img=ImageOps.contain(img,thumb)
        montage.paste(img,((i%2)*960,(i//2)*617))
    p=ROOT/'zeta-camera-overview.png';montage.save(p);paths.append(p)
    for mode in ['hue','gray']:
        fig,ax=plot_surface(data,lo=12,hi=28,stride=1,title='Color comparison · '+mode,size=(12.8,8),color_mode=mode)
        ax.view_init(elev=26,azim=-55)
        p=ROOT/f'zeta-color-{mode}.png';fig.savefig(p,dpi=150,facecolor=BG);plt.close(fig);paths.append(p)
    return paths


def render_video(data):
    import imageio_ffmpeg
    matplotlib.rcParams['animation.ffmpeg_path']=imageio_ffmpeg.get_ffmpeg_exe()
    fig,ax=plot_surface(data,stride=5,title='Imaginary zeta · orbit around the surface',size=(12.8,8))
    path=ROOT/'zeta-rotation.mp4'
    writer=animation.FFMpegWriter(fps=12,codec='libx264',bitrate=2800,extra_args=['-pix_fmt','yuv420p','-movflags','+faststart'])
    with writer.saving(fig,str(path),dpi=100):
        for i in range(144):
            ax.view_init(elev=24+8*math.sin(2*math.pi*i/144),azim=-54+360*i/144)
            writer.grab_frame(facecolor=BG)
            if i%24==0:print('Video frame',i,'/144',flush=True)
    plt.close(fig)
    return path


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--skip-video',action='store_true');parser.add_argument('--html-only',action='store_true');args=parser.parse_args()
    data=json.loads((ROOT/'surface-data.json').read_text(encoding='utf-8'))
    paths=[]
    if not args.html_only:paths+=render_stills(data)
    if not args.skip_video and not args.html_only:paths.append(render_video(data))
    paths.insert(0,build_html(data))
    # Include existing static/video artifacts when refreshing only the HTML.
    # Each file is fingerprinted as it actually exists; no missing file is claimed.
    catalog=[ROOT/'zeta-surface.html']+sorted(ROOT.glob('zeta-*.png'))+sorted(ROOT.glob('zeta-*.mp4'))
    record={'traceId':'graph.riemann.surface.viewer',
            'sourceDataSha256':hashlib.sha256((ROOT/'surface-data.json').read_bytes()).hexdigest(),
            'rendererSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'curveScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.curves.js').read_bytes()).hexdigest(),
            'stripScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.strip.js').read_bytes()).hexdigest(),
            'checksScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.checks.js').read_bytes()).hexdigest(),
            'outputScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.output.js').read_bytes()).hexdigest(),
            'primesScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.primes.js').read_bytes()).hexdigest(),
            'guidedVideoScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.guided-video.js').read_bytes()).hexdigest(),
            'guidedVideoHelpSha256':hashlib.sha256((ROOT/'guided-video-help.html').read_bytes()).hexdigest(),
            'outputDataSha256':hashlib.sha256((ROOT/'output-data.json').read_bytes()).hexdigest(),
            'proofScriptSha256':hashlib.sha256((ROOT/'main.maths.riemann.surface.proof.js').read_bytes()).hexdigest(),
            'proofSourceSha256':hashlib.sha256((ROOT/'rh-proof-source.json').read_bytes()).hexdigest(),
            'display':{'defaultView':'output','views':['output','strip','proof','input','surface','winding','cone'],
                       'inputPlane':'Default x=sigma, y=t, critical line at .5; optional u=sigma-.5 with literal -.5,0,+.5 lines',
                       'defaultColorMode':'hue','defaultZeroContours':False,
                       'interactiveDefaultDt':.1,'interactiveFullDt':.05,'staticDt':.1,'videoDt':.25,
                       'curveDt':.05,'insertedCurveZeroParameters':29,'sigmaStep':.02,
                       'axesStretched':True,'staticMarkersForeground':True,
                       'colorRange':[0,float(np.max(data['gradient']))],'paletteStops':256,
                       'brightness':'0.35 + 0.65*(2/pi)*atan(|zeta prime|)',
                       'colorModes':['combined','hue','gray'],
                       'stripGeometry':'u=sigma-.5,R=t/20,phi=2*pi*(t-1)/10; X=2Ru*cos(phi),Y=t,Z=2Ru*sin(phi)',
                       'coneGeometry':'R=.05*(t-1), phi=2*pi*(t-1)/10; x=.5+R*cos(phi), y=t, z=R*sin(phi)',
                       'windingGeometry':'x=.5+Re(zeta(.5+it)), y=t, z=Im(zeta(.5+it))'},
            'outputs':[{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in catalog if p.exists()]}
    (ROOT/'render-manifest.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))

if __name__=='__main__':main()
