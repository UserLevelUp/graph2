// consumer: graph.riemann.surface.data
// consumer: graph.riemann.surface.shading
// publish: graph.riemann.surface.winding
// publish: graph.riemann.surface.cone
const criticalColumn=D.sigma.indexOf(.5);
const criticalNodes=D.t.map((t,i)=>({t,re:D.re[i][criticalColumn],im:D.im[i][criticalColumn],g:D.gradient[i][criticalColumn]}))
  .concat(D.zeros.map(p=>({t:p.t,re:p.re,im:p.im,g:p.gradient,root:true}))).sort((a,b)=>a.t-b.t);
function conePosition(t){const r=.05*(t-1),phi=2*Math.PI*(t-1)/10;return[.5+r*Math.cos(phi),t,r*Math.sin(phi)]}
function curvePosition(p){return el('viewMode').value==='cone'?conePosition(p.t):[.5+p.re,p.t,p.im]}
function selectedCamera(){
  if(el('viewMode').value==='surface')return structuredClone(cameras[cameraMode]);
  const eye={perspective:{x:2,y:.9,z:2.2},front:{x:0,y:3,z:.001},side:{x:3,y:0,z:.001},top:{x:0,y:0,z:3}}[cameraMode];
  return{eye,center:{x:0,y:0,z:0},up:cameraMode==='front'?{x:0,y:0,z:1}:{x:0,y:1,z:0},projection:{type:cameraMode==='perspective'?'perspective':'orthographic'}};
}
function updateViewLabels(){
  const mode=el('viewMode').value,surface=mode==='surface',cone=mode==='cone',strip=mode==='strip'||mode==='proof',input=mode==='input',output=mode==='output';
  el('outputControls').hidden=!output;el('outputBand').hidden=!output;
  el('proofControls').hidden=mode!=='proof';el('proofBand').hidden=mode!=='proof';
  document.querySelectorAll('.surfaceOnly').forEach(e=>e.hidden=!surface);
  document.querySelectorAll('.coneOnly').forEach(e=>e.hidden=!cone);
  document.querySelectorAll('.meshOnly,.zeroContours').forEach(e=>e.hidden=!(surface||strip||input||output));
  document.querySelectorAll('.heightOnly').forEach(e=>e.hidden=strip||input||output);
  document.querySelectorAll('.stripOnly').forEach(e=>e.hidden=!(strip||input));
  document.querySelectorAll('.comparisonOnly').forEach(e=>e.hidden=mode==='proof'||!(strip||input));
  graph.hidden=input;el('inputPlot').style.height=input?'calc(100vh - 280px)':'260px';
  document.querySelectorAll('.cameras').forEach(e=>e.hidden=input);
  if(output){updateOutputLabels();return}
  if(input){updateInputLabels();return}
  if(mode==='proof'){updateProofLabels();return}
  if(strip){updateStripLabels();return}
  el('viewTitle').textContent=surface?'The imaginary zeta surface':cone?'Zeta-colored expanding spiral':'The actual zeta winding curve';
  el('viewFormula').textContent=surface?'x = σ · y = t · z = Im ζ(σ + it) · color = |ζ′|':cone?'x = ½ + R cos φ · y = t ↑ · z = R sin φ · R = 0.05(t − 1) · φ = 2π(t − 1)/10':'x = ½ + Re ζ(½ + it) · y = t ↑ · z = Im ζ(½ + it)';
  el('viewBadge').textContent=surface?'σ ∈ [0, 1] · t ∈ [1, 101]':'σ fixed at ½ · t ∈ [1, 101]';
  el('geometryNote').textContent=surface?'Input coordinates form the base; the imaginary output supplies the height.':cone?'The cone and its 10 turns are chosen geometry. ζ′(½ + it) supplies the color at each height.':'Real and imaginary zeta outputs supply the two radial coordinates. Its radius is |ζ|; y = t ascends.';
  el('viewFoot').textContent='Drag to orbit · scroll to zoom · hover for computed values. Axes are stretched; color uses original numerical units. '+(cone?'Pink marks show parameters where ζ = 0; they stay on the chosen spiral.':surface?'A plane crossing requires Im ζ = 0; a zeta zero also requires Re ζ = 0.':'Pink points show returns to the central axis at refined zeta zeros.');
  el('resolutionNote').textContent=surface?'Default mesh Δt = 0.10; Full mesh uses Δt = 0.05. All 102,051 computed points remain in the export.':'Curve Δt = 0.05, with 29 refined zero heights inserted. The connecting segments are numerical approximations.';
  el('criticalLabel').textContent=surface?'σ = ½ trace on surface':'Central axis · x = ½, z = 0';
  el('zeroLabel').textContent=cone?'Mark heights where ζ = 0':'Numerically refined ζ = 0';
  el('readGeometry').textContent=surface?'Plane intersections alone are not zeta zeros. A complex zero requires both Re ζ = 0 and Im ζ = 0. Gaussian curvature K ≤ 0; the ridge/valley overlays are t-section extrema.':cone?'This view separates geometry from data: radius grows by design, while color comes from zeta. A zero of ζ does not collapse this cone. Pink markers are zero-parameter locations, not prime numbers.':'This is a rising, variable-radius trajectory, not a uniform helix. The radius collapses at zeta zeros. It cannot self-intersect in 3D because t increases. An end-on projection can overlap. The ½ shift is a chosen horizontal origin, not a varying σ.';
  const labels=surface?['Perspective','Front · σ / z','Side · t / z','Top · σ / t']:['Perspective','End-on · x / z','Side · z / t','Front · x / t'];
  document.querySelectorAll('[data-camera]').forEach((b,i)=>b.textContent=labels[i]);
  el('playRotation').disabled=!videos[mode];
}
function curveTraces(){
  const[lo,hi]=interval(),cone=el('viewMode').value==='cone',mode=el('colorMode').value;
  const nodes=criticalNodes.filter(p=>p.t>=lo&&p.t<=hi),points=nodes.map(curvePosition);
  const out=[],style={type:'scatter3d',showlegend:false};
  const colorbar={title:{text:'|ζ′(½ + it)|'},thickness:14,len:.65,x:1.01,tickfont:{color:'#b9c9dc'}};
  // This line color is data-driven. Camera lights never change the palette.
  out.push({...style,mode:'lines',name:cone?'Prescribed cone / zeta color':'Actual zeta output',
    x:points.map(p=>p[0]),y:points.map(p=>p[1]),z:points.map(p=>p[2]),
    line:{width:7,color:nodes.map(p=>p.g),colorscale:scales[mode],cmin:0,cmax:gmax,showscale:true,colorbar},
    customdata:nodes.map(p=>[p.re,p.im,Math.hypot(p.re,p.im),p.g,slopeBrightness(p.g)]),
    hovertemplate:(cone?'Chosen spiral coordinate':'Lifted zeta coordinate')+'<br>x=%{x:.5f}<br>t=%{y:.6f}<br>z=%{z:.5f}<br>Re ζ=%{customdata[0]:.6f}<br>Im ζ=%{customdata[1]:.6f}<br>|ζ|=%{customdata[2]:.6f}<br>|ζ′|=%{customdata[3]:.6f}<br>Grayscale mask=%{customdata[4]:.4f}<extra></extra>'});
  out.push({...style,mode:'lines',name:'Central axis',x:[.5,.5],y:[lo,hi],z:[0,0],line:{color:'#b9ccdf',width:3,dash:'dash'},visible:el('critical').checked,hoverinfo:'skip'});
  const zeros=D.zeros.filter(p=>p.t>=lo&&p.t<=hi),zp=zeros.map(p=>cone?conePosition(p.t):[.5,p.t,0]);
  out.push({...style,mode:'markers',name:'Zeta-zero parameters',x:zp.map(p=>p[0]),y:zp.map(p=>p[1]),z:zp.map(p=>p[2]),
    marker:{size:5,color:'#ff8bdf',line:{color:'#fff',width:1}},visible:el('zeros').checked,
    customdata:zeros.map(p=>[p.index,p.residual,p.gradient]),hovertemplate:'ζ zero #%{customdata[0]}<br>σ = 0.5<br>t=%{y:.10f}<br>Residual=%{customdata[1]:.2e}<br>|ζ′|=%{customdata[2]:.5f}<br>'+(cone?'Marker on the prescribed spiral':'Return to the central axis')+'<extra></extra>'});
  const near=nodes.filter(p=>!p.root&&Math.hypot(p.re,p.im)<.1),np=near.map(curvePosition);
  out.push({...style,mode:'markers',name:'Near-zero samples',x:np.map(p=>p[0]),y:np.map(p=>p[1]),z:np.map(p=>p[2]),marker:{size:3,color:'#ffb7e7',symbol:'circle-open'},visible:el('near').checked,customdata:near.map(p=>Math.hypot(p.re,p.im)),hovertemplate:'t=%{y:.5f}<br>|ζ|=%{customdata:.6f}<extra></extra>'});
  const xr=cone?[-4.7,5.7]:[Math.min(...criticalNodes.map(p=>.5+p.re))-.3,Math.max(...criticalNodes.map(p=>.5+p.re))+.3];
  out.push({type:'surface',name:'z=0',x:xr,y:[lo,hi],z:[[0,0],[0,0]],opacity:.09,colorscale:[[0,'#b5d4eb'],[1,'#b5d4eb']],showscale:false,hoverinfo:'skip',visible:el('plane').checked});
  if(cone){
    let x=[],y=[],z=[];const add=p=>{x.push(p[0]);y.push(p[1]);z.push(p[2])};
    for(const t of [1,21,41,61,81,101].filter(t=>t>=lo&&t<=hi)){const r=.05*(t-1);for(let k=0;k<=96;k++){const a=2*Math.PI*k/96;add([.5+r*Math.cos(a),t,r*Math.sin(a)])}add([null,null,null])}
    for(let k=0;k<4;k++){const a=k*Math.PI/2;for(const t of [lo,hi]){const r=.05*(t-1);add([.5+r*Math.cos(a),t,r*Math.sin(a)])}add([null,null,null])}
    out.push({...style,mode:'lines',name:'Chosen cone guide',x,y,z,line:{color:'#536e88',width:1},hoverinfo:'skip',visible:el('coneGuide').checked});
  }
  el('shadingNote').textContent=mode==='hue'?'Hue encodes |ζ′(½ + it)|. No grayscale mask.':mode==='gray'?'Brighter gray means larger |ζ′|. This is the rate of change of the complex output, not the slope of the cone.':'Hue and brightness both encode |ζ′(½ + it)|. The cone’s geometric slope does not determine its color. Perceived brightness also depends on hue.';
  if(!cone&&mode==='combined')el('shadingNote').textContent='Hue and brightness both encode |ζ′|, the transverse speed of the complex output. Full 3D speed is √(1 + |ζ′|²). Perceived brightness also depends on hue.';
  if(!cone&&mode==='gray')el('shadingNote').textContent='Brighter gray means larger |ζ′|: faster motion of the complex output across the radial plane. Full 3D speed is √(1 + |ζ′|²).';
  el('rangeLabel').textContent=`${lo.toFixed(1)}–${hi.toFixed(1)}`;
  el('status').textContent=`${nodes.length.toLocaleString()} curve nodes · ${zeros.length} zero markers`;
  el('features').innerHTML=`<b>Fixed comparison scale</b><br>0 to ${gmax.toFixed(3)} for all three views. The critical-line maximum is ${Math.max(...criticalNodes.map(p=>p.g)).toFixed(3)}, so its colors are mostly cool.<br><br><b>Grayscale mask</b><br>b = 0.35 + 0.65 · (2/π) atan(|ζ′|). Independent of the camera.`;
  return out;
}
function curveLayout(){
  const[lo,hi]=interval(),cone=el('viewMode').value==='cone';
  const axis=(title,range,hidden)=>({title:{text:title,font:{color:'#cad9eb',size:12}},range,visible:!hidden,color:'#96aec9',gridcolor:'#293f58',zerolinecolor:'#647d96',showbackground:false});
  const xr=cone?[-4.7,5.7]:[Math.min(...criticalNodes.map(p=>.5+p.re))-.3,Math.max(...criticalNodes.map(p=>.5+p.re))+.3];
  const zr=cone?[-5.2,5.2]:[Math.min(...criticalNodes.map(p=>p.im))-.3,Math.max(...criticalNodes.map(p=>p.im))+.3];
  const fit=Math.min(1,Math.max(.55,(graph.clientWidth-100)/650));
  return{paper_bgcolor:'#0b1220',plot_bgcolor:'#0b1220',font:{color:'#dae5f5',family:'system-ui'},margin:{l:15,r:75,t:30,b:25},showlegend:false,
    scene:{xaxis:axis(cone?'x = ½ + R cos φ':'x = ½ + Re ζ(½ + it)',xr,cameraMode==='side'),yaxis:axis('y = t ↑',[lo,hi],cameraMode==='front'),zaxis:axis(cone?'z = R sin φ':'z = Im ζ(½ + it)',zr,cameraMode==='top'),aspectmode:'manual',aspectratio:{x:1.35*fit,y:2.3*fit,z:1.35*fit},camera:currentCamera}};
}
