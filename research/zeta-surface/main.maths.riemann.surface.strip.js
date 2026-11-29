// consumer: graph.riemann.surface.data
// consumer: graph.riemann.surface.shading
// publish: graph.riemann.surface.strip
// A reversible embedding of the INPUT strip, not the complex output trajectory.
function stripPosition(sigma,t){const r=(t/10)*(sigma-.5),phi=2*Math.PI*(t-1)/10;return[r*Math.cos(phi),t,r*Math.sin(phi)]}
function displayRows(){const[lo,hi]=interval(),stride=el('full').checked?1:2;return D.t.map((t,i)=>i).filter(i=>D.t[i]>=lo&&D.t[i]<=hi&&i%stride===0)}
function inputOffset(){return el('inputCoordinates').value==='centered'?.5:0}
function updateInputLabels(){
  updateStripLabels();
  el('viewTitle').textContent='Zeta on the input x–y plane';
  el('viewFormula').textContent=inputOffset()===0?'x = σ = Re(s) · y = t = Im(s) · critical line at x = ½':'u = Re(s) − ½ · y = t · u = 0 is the same critical line σ = ½';
  el('geometryNote').textContent='The full color field is visible without geometric twisting. Pink markers are the numerically checked zeros; the critical line is explicitly labeled.';
  el('viewFoot').textContent='The horizontal coordinate is the selected input coordinate. Standard mode puts the critical line at x = σ = ½. Pink markers are numerical zeta zeros; the background color measures |ζ′|.';
  el('criticalLabel').textContent=inputOffset()===0?'Critical line · x = σ = ½':'Critical line · u = 0 (σ = ½)';
  el('readGeometry').textContent='The pink roots lie on σ = ½. This line also contains points where ζ is nonzero. Each zero requires Re ζ = Im ζ = 0; the derivative colors need not vanish there. Enable the white and mint contours to inspect both zero conditions.';
  el('features').innerHTML='<b>Original RH coordinates</b><br>Standard x is Re(s), so the critical line stays at ½. Centered coordinates are an optional translation of exactly the same samples.<br><br><b>Finite checks</b><br>The Numerical checks button shows independent full-strip root discovery, boundary counting, and completed-zeta reflection checks.';
  el('playRotation').disabled=true;
}
function updateStripLabels(){
  el('viewTitle').textContent='The full critical strip, spiraling upward';
  el('viewFormula').textContent='s = (½ + u) + it · −½ ≤ u ≤ +½ · X = 2Ru cos φ · Y = t ↑ · Z = 2Ru sin φ';
  el('viewBadge').textContent='All σ ∈ [0, 1] · t ∈ [1, 101]';
  el('geometryNote').textContent='Every sampled σ is retained. The central axis represents σ = ½; its displayed X,Z coordinates are zero. The input plane below keeps σ = ½ explicitly labeled. R = t/20; φ = 2π(t − 1)/10.';
  el('viewFoot').textContent='The full input plane below and this filled ribbon carry the same color field. Every point retains Re ζ and Im ζ. Axes are stretched; twist and widening are display choices.';
  el('resolutionNote').textContent='51 σ columns across the entire strip. Default Δt = 0.10; Full mesh uses Δt = 0.05. Color and grayscale cover the whole sheet.';
  el('criticalLabel').textContent='Critical line · u = 0 (σ = ½)';
  el('zeroLabel').textContent='Refined critical-line ζ zeros';
  el('readGeometry').textContent='The central axis contains the whole critical line, including points where ζ is nonzero. A zero requires BOTH Re ζ = 0 and Im ζ = 0. White and mint contour intersections locate numerical candidates. Geometric X = 0 alone does not detect a zero. The filled ribbon is a 2D sheet in 3D, not a solid volume.';
  document.querySelectorAll('[data-camera]').forEach((b,i)=>b.textContent=['Perspective','End-on · X / Z','Side · Z / t','Front · X / t'][i]);
  el('playRotation').disabled=!videos.strip;
}
function stripContour(kind,color,lo,hi,flat=false){
  let x=[],y=[],z=[];
  for(const c of D.contours.filter(c=>c.kind===kind)){
    for(const p of c.points){if(p[1]<lo||p[1]>hi){x.push(null);y.push(null);z.push(null);continue}const q=flat?[p[0]-inputOffset(),p[1],0]:stripPosition(p[0],p[1]);x.push(q[0]);y.push(q[1]);z.push(q[2])}
    x.push(null);y.push(null);z.push(null);
  }
  return{type:flat?'scatter':'scatter3d',mode:'lines',x,y,...(flat?{}:{z}),line:{color,width:flat?.8:3},opacity:flat?.65:1,hoverinfo:'skip',showlegend:false};
}
function stripTraces(){
  const[lo,hi]=interval(),rows=displayRows(),mode=el('colorMode').value;
  const pos=rows.map(i=>D.sigma.map(s=>stripPosition(s,D.t[i])));
  const out=[{type:'surface',name:'Full input strip',x:pos.map(r=>r.map(p=>p[0])),y:pos.map(r=>r.map(p=>p[1])),z:pos.map(r=>r.map(p=>p[2])),
    surfacecolor:rows.map(i=>D.gradient[i]),colorscale:scales[mode],cmin:0,cmax:gmax,
    colorbar:{title:{text:'|ζ′(σ + it)|'},thickness:14,len:.65,x:1.01,tickfont:{color:'#b9c9dc'}},lighting:{ambient:1,diffuse:0,specular:0,fresnel:0,roughness:1},
    customdata:rows.map(i=>D.sigma.map((s,j)=>[s,s-.5,D.re[i][j],D.im[i][j],D.gradient[i][j],slopeBrightness(D.gradient[i][j])])),
    hovertemplate:'σ=%{customdata[0]:.4f}<br>u=σ−½=%{customdata[1]:.4f}<br>t=%{y:.4f}<br>Re ζ=%{customdata[2]:.6f}<br>Im ζ=%{customdata[3]:.6f}<br>|ζ′|=%{customdata[4]:.6f}<br>Grayscale mask=%{customdata[5]:.4f}<extra></extra>'}];
  for(const[sigma,color]of[[0,'#f4d18c'],[1,'#adbdff']]){
    const q=rows.map(i=>stripPosition(sigma,D.t[i]));out.push({type:'scatter3d',mode:'lines',x:q.map(p=>p[0]),y:q.map(p=>p[1]),z:q.map(p=>p[2]),line:{color,width:3},name:`u = ${sigma-.5}`,showlegend:false,hovertemplate:`Strip edge: u=${sigma-.5}<br>σ=${sigma}<br>t=%{y:.4f}<extra></extra>`});
  }
  out.push({type:'scatter3d',mode:'lines',x:[0,0],y:[lo,hi],z:[0,0],line:{color:'#d1d8ff',width:4,dash:'dash'},showlegend:false,visible:el('critical').checked,hoverinfo:'skip'});
  const zeros=D.zeros.filter(p=>p.t>=lo&&p.t<=hi);
  out.push({type:'scatter3d',mode:'markers',name:'Reference zeta zeros',x:zeros.map(()=>0),y:zeros.map(p=>p.t),z:zeros.map(()=>0),marker:{size:5,color:'#ff8bdf',line:{color:'#fff',width:1}},customdata:zeros.map(p=>[p.index,p.residual]),visible:el('zeros').checked,showlegend:false,hovertemplate:'Refined ζ zero #%{customdata[0]}<br>σ=½ · u=0<br>t=%{y:.10f}<br>Residual=%{customdata[1]:.2e}<extra></extra>'});
  out.push({...stripContour('imaginary-zero','#ffffff',lo,hi),visible:el('imag').checked},{...stripContour('real-zero','#78efd6',lo,hi),visible:el('real').checked});
  const near=[];for(const i of rows)for(let j=0;j<D.sigma.length;j++){const a=Math.hypot(D.re[i][j],D.im[i][j]);if(a<.1)near.push([...stripPosition(D.sigma[j],D.t[i]),a,D.sigma[j]])}
  out.push({type:'scatter3d',mode:'markers',x:near.map(p=>p[0]),y:near.map(p=>p[1]),z:near.map(p=>p[2]),customdata:near.map(p=>[p[3],p[4]]),marker:{size:3,color:'#ffb7e7',symbol:'circle-open'},visible:el('near').checked,showlegend:false,hovertemplate:'Near-zero sample<br>σ=%{customdata[1]:.4f}<br>t=%{y:.4f}<br>|ζ|=%{customdata[0]:.5f}<extra></extra>'});
  el('shadingNote').textContent=mode==='combined'?'Every surface sample gets hue and grayscale from |ζ′(σ + it)|. This measures zeta’s change in the original input coordinates; it is not the slope of the chosen ribbon.':mode==='gray'?'Grayscale covers the entire strip. Larger |ζ′| gives brighter gray, independent of camera light.':'Continuous hue covers the entire strip; the grayscale mask is disabled.';
  el('rangeLabel').textContent=`${lo.toFixed(1)}–${hi.toFixed(1)}`;
  el('status').textContent=`${(rows.length*D.sigma.length).toLocaleString()} surface samples · ${zeros.length} known zero markers`;
  el('features').innerHTML='<b>Strip coordinates</b><br>Gold edge: σ = 0 (u = −½).<br>Lavender edge: σ = 1 (u = +½).<br>Center: σ = ½ (u = 0).<br><br><b>Same data, two geometries</b><br>The input plane defaults to σ coordinates with the critical line at ½. Optional centered coordinates show literal ±½ boundaries. Symmetric positions need not have equal colors.<br><br><b>Zero evidence</b><br>Both complex components must vanish. These plots do not certify absence of off-line zeros.';
  if(el('viewMode').value!=='proof'&&typeof axisExampleTrace==='function'){const example=axisExampleTrace(false);if(example)out.push(example)}
  return out;
}
function stripLayout(){
  const[lo,hi]=interval(),bound=hi/20+.25,fit=Math.min(1,Math.max(.5,(graph.clientWidth-100)/650));
  const axis=(title,range,hidden)=>({title:{text:title,font:{color:'#cad9eb',size:12}},range,visible:!hidden,color:'#96aec9',gridcolor:'#293f58',zerolinecolor:'#647d96',showbackground:false});
  return{paper_bgcolor:'#0b1220',plot_bgcolor:'#0b1220',font:{color:'#dae5f5',family:'system-ui'},margin:{l:20,r:70,t:15,b:20},showlegend:false,
    scene:{xaxis:axis('X = 2Ru cos φ',[-bound,bound],cameraMode==='side'),yaxis:axis('t ↑',[lo,hi],cameraMode==='front'),zaxis:axis('Z = 2Ru sin φ',[-bound,bound],cameraMode==='top'),aspectmode:'manual',aspectratio:{x:1.35*fit,y:2.2*fit,z:1.35*fit},camera:currentCamera}};
}
async function drawInputPlane(){
  const[lo,hi]=interval(),rows=displayRows(),mode=el('colorMode').value,offset=inputOffset(),inputOnly=el('viewMode').value==='input';
  el('fieldTitle').textContent=offset===0?'Input plane · critical line at x = σ = ½':'Centered input plane · u = 0 corresponds to σ = ½';
  const traces=[{type:'heatmap',x:D.sigma.map(s=>s-offset),y:rows.map(i=>D.t[i]),z:rows.map(i=>D.gradient[i]),zmin:0,zmax:gmax,colorscale:scales[mode],showscale:inputOnly,colorbar:{title:{text:'|ζ′|'},thickness:12},zsmooth:false,
    customdata:rows.map(i=>D.sigma.map((s,j)=>[s,D.re[i][j],D.im[i][j],slopeBrightness(D.gradient[i][j])])),
    hovertemplate:'Input x=%{x:.4f}<br>σ=%{customdata[0]:.4f}<br>t=%{y:.4f}<br>Re ζ=%{customdata[1]:.6f}<br>Im ζ=%{customdata[2]:.6f}<br>|ζ′|=%{z:.6f}<br>Grayscale mask=%{customdata[3]:.4f}<extra></extra>'}];
  if(el('imag').checked)traces.push(stripContour('imaginary-zero','#ffffff',lo,hi,true));
  if(el('real').checked)traces.push(stripContour('real-zero','#78efd6',lo,hi,true));
  const zeros=D.zeros.filter(p=>p.t>=lo&&p.t<=hi);
  if(el('viewMode').value==='output')traces.push(...outputInputTraces());
  else if(el('viewMode').value==='proof')traces.push(...proofInputTraces());
  else{
    if(el('zeros').checked)traces.push({type:'scatter',mode:'markers',x:zeros.map(p=>p.sigma-offset),y:zeros.map(p=>p.t),marker:{size:inputOnly?8:6,color:'#ff8bdf',line:{color:'#fff',width:.5}},hovertemplate:'ζ zero · σ=½<br>t=%{y:.10f}<extra></extra>',showlegend:false});
    if(typeof axisExampleTrace==='function'){const example=axisExampleTrace(true);if(example)traces.push(example)}
  }
  const axis={color:'#b7c9df',gridcolor:'#304158',zeroline:false};
  await Plotly.react(el('inputPlot'),traces,{paper_bgcolor:'#0b1220',plot_bgcolor:'#0b1220',font:{color:'#dce7f4',family:'system-ui'},margin:{l:58,r:30,t:10,b:50},showlegend:false,
    xaxis:{...axis,title:{text:offset===0?'x = σ = Re(s)':'u = Re(s) − ½'},range:[-.05-offset,1.05-offset],tickvals:[0,.25,.5,.75,1].map(x=>x-offset),ticktext:offset===0?['0','¼','½','¾','1']:['−½','−¼','0','+¼','+½']},yaxis:{...axis,title:{text:'y = t'},range:[lo,hi]},
    shapes:[[0,'#f4d18c'],[.5,'#d1d8ff'],[1,'#adbdff']].filter(([sigma])=>sigma!==.5||el('critical').checked).map(([sigma,color])=>({type:'line',xref:'x',yref:'y',x0:sigma-offset,x1:sigma-offset,y0:lo,y1:hi,line:{color,width:sigma===.5?1.5:2,dash:sigma===.5?'dash':'solid'}}))},{responsive:true,displaylogo:false,displayModeBar:false});
  if(inputOnly){el('rangeLabel').textContent=`${lo.toFixed(1)}–${hi.toFixed(1)}`;el('status').textContent=`${(rows.length*D.sigma.length).toLocaleString()} input samples · ${zeros.length} zero markers`;el('shadingNote').textContent=mode==='hue'?'Full continuous color: cool means smaller |ζ′|, warm means larger |ζ′|. Zero markers are calculated separately.':'This mode applies grayscale at every input sample. The zero condition is Re ζ = Im ζ = 0.'}
}
