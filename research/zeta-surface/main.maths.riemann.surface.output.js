// consumer: graph.riemann.surface.data
// consumer: graph.riemann.surface.outputdata
// consumer: graph.riemann.surface.shading
// publish: graph.riemann.surface.output
// A parameterized image of zeta, not an imposed cone or an injective input map.
function outputPosition(re,im,t,scale=el('radialScale').value){
  const r=Math.hypot(re,im),factor=scale==='asinh'&&r>0?Math.asinh(r)/r:1;
  return[re*factor,t,im*factor];
}
function outputRows(all=false){
  const[lo,hi]=interval(),stride=all||el('full').checked?1:2,rows=new Map();
  D.t.forEach((t,i)=>{if(t>=lo&&t<=hi&&i%stride===0)rows.set(t,{t,re:D.re[i],im:D.im[i],gradient:D.gradient[i]})});
  for(const row of OUT.extraRows)if(row.t>=lo&&row.t<=hi)rows.set(row.t,row);
  return Array.from(rows.values()).sort((a,b)=>a.t-b.t);
}
function outputRoots(){const[lo,hi]=interval();return OUT.roots.filter(p=>p.t>=lo&&p.t<=hi)}
function outputFocusRoot(){const value=el('outputFocus').value;return value!==''&&!['all','nonzero'].includes(value)?OUT.roots[Number(value)]:null}
function outputFocusHeight(){return el('outputFocus').value==='nonzero'?Number(CHECKS.symmetry.imaginaryPlaneCrossingCounterexample.t):outputFocusRoot()?.t??null}
function updateOutputEvidence(){
  const root=outputFocusRoot();
  if(root){
    const h=root.hardy;
    el('outputEvidence').innerHTML=`<b>Zero ${root.index}: independent refinement</b><br>σ ≈ ${Number(root.sigma).toFixed(16)}<br>t ≈ ${Number(root.t).toFixed(10)}<br>Re ζ ≈ ${Number(root.re).toExponential(3)}<br>Im ζ ≈ ${Number(root.im).toExponential(3)}<br>|ζ| ≈ ${Math.hypot(root.re,root.im).toExponential(3)} at the plotted float input.`+(h?`<br>Hardy Z on either side: ${Number(h.zMinus).toExponential(2)}, ${Number(h.zPlus).toExponential(2)}.<br>Numerical sign change: ${h.signChange?'yes':'no'}.`:'')+'<br>Floating-point evidence; not an interval certificate.';
  }else if(el('outputFocus').value==='nonzero'){
    const p=CHECKS.symmetry.imaginaryPlaneCrossingCounterexample;
    el('outputEvidence').innerHTML=`<b>Critical-line comparison</b><br>σ = ½, t ≈ ${Number(p.t).toFixed(10)}<br>|ζ| ≈ ${Number(p.absZeta).toFixed(6)}<br>This point stays away from the output axis. Being on σ = ½ does not itself mean ζ = 0.`;
  }else el('outputEvidence').textContent=`${OUT.roots.length} roots found by an independent full-strip search. Select a root to inspect σ, both complex components, and a numerical Hardy Z sign-change check.`;
}
function outputRootTrace(flat=false){
  const roots=outputRoots(),points=roots.map(p=>flat?[p.sigma-inputOffset(),p.t,0]:outputPosition(p.re,p.im,p.t));
  return{type:flat?'scatter':'scatter3d',mode:'markers',name:'Computed output zeros',x:points.map(p=>p[0]),y:points.map(p=>p[1]),...(flat?{}:{z:points.map(p=>p[2])}),
    visible:el('zeros').checked,showlegend:false,marker:{size:flat?7:6,color:'#ff8bdf',line:{color:'#fff',width:1}},
    customdata:roots.map(p=>[p.index,p.sigma,p.re,p.im,Math.hypot(p.re,p.im),p.sourceResidual]),
    hovertemplate:'Independent zero #%{customdata[0]}<br>σ=%{customdata[1]:.16f}<br>t=%{y:.10f}<br>Re ζ=%{customdata[2]:.3e}<br>Im ζ=%{customdata[3]:.3e}<br>|ζ| at plotted float input=%{customdata[4]:.3e}<br>Original refined residual=%{customdata[5]:.3e}<extra></extra>'};
}
function outputNonzeroTrace(flat=false){
  const p=CHECKS.symmetry.imaginaryPlaneCrossingCounterexample,t=Number(p.t),[lo,hi]=interval();
  if(t<lo||t>hi)return null;
  const q=flat?[.5-inputOffset(),t,0]:outputPosition(Number(p.zeta.re),Number(p.zeta.im),t);
  return{type:flat?'scatter':'scatter3d',mode:'markers',name:'Nonzero critical-line output',x:[q[0]],y:[q[1]],...(flat?{}:{z:[q[2]]}),
    marker:{size:flat?10:7,color:'#ffb454',symbol:'diamond',line:{color:'#fff',width:1}},showlegend:false,
    hovertemplate:`NOT a zero · σ = ½<br>t = ${t.toFixed(10)}<br>Re ζ ≈ ${Number(p.zeta.re).toFixed(6)}<br>Im ζ ≈ ${Number(p.zeta.im).toExponential(2)}<br>|ζ| ≈ ${p.absZeta.toFixed(6)}<br>The critical line does not stay on the output axis<extra></extra>`};
}
function outputInputTraces(){
  const traces=[outputRootTrace(true),outputNonzeroTrace(true)],t=outputFocusHeight(),[lo,hi]=interval();
  if(t!==null&&t>=lo&&t<=hi)traces.push({type:'scatter',mode:'lines',name:'Selected output height',x:[-inputOffset(),1-inputOffset()],y:[t,t],line:{color:'#f7eee4',width:1,dash:'dot'},hoverinfo:'skip',showlegend:false});
  return traces.filter(Boolean);
}
function outputColumnTrace(rows,sigma,color,width,name){
  const col=D.sigma.indexOf(sigma),points=rows.map(row=>outputPosition(row.re[col],row.im[col],row.t));
  return{type:'scatter3d',mode:'lines',name,x:points.map(p=>p[0]),y:points.map(p=>p[1]),z:points.map(p=>p[2]),showlegend:false,
    line:{width,color},customdata:rows.map(row=>[sigma,row.re[col],row.im[col],row.gradient[col]]),
    hovertemplate:'σ=%{customdata[0]:.2f}<br>t=%{y:.8f}<br>Re ζ=%{customdata[1]:.6f}<br>Im ζ=%{customdata[2]:.6f}<br>|ζ′|=%{customdata[3]:.6f}<extra></extra>'};
}
function outputTraces(){
  const[lo,hi]=interval(),rows=outputRows(),smooth=outputRows(true),mode=el('colorMode').value;
  const positions=rows.map(row=>D.sigma.map((sigma,j)=>outputPosition(row.re[j],row.im[j],row.t)));
  const traces=[{type:'surface',name:'Full zeta output sheet',x:positions.map(row=>row.map(p=>p[0])),y:positions.map(row=>row.map(p=>p[1])),z:positions.map(row=>row.map(p=>p[2])),
    surfacecolor:rows.map(row=>row.gradient),colorscale:scales[mode],cmin:0,cmax:gmax,visible:el('outputSurface').checked,
    colorbar:{title:{text:'|ζ′(σ + it)|'},thickness:14,len:.65,x:1.01,tickfont:{color:'#b9c9dc'}},
    lighting:{ambient:1,diffuse:0,specular:0,fresnel:0,roughness:1},opacity:1,
    customdata:rows.map(row=>D.sigma.map((sigma,j)=>[sigma,row.re[j],row.im[j],Math.hypot(row.re[j],row.im[j]),row.gradient[j]])),
    hovertemplate:'Input σ=%{customdata[0]:.4f}<br>Input t=%{y:.8f}<br>Re ζ=%{customdata[1]:.6f}<br>Im ζ=%{customdata[2]:.6f}<br>|ζ|=%{customdata[3]:.6f}<br>|ζ′|=%{customdata[4]:.6f}<extra></extra>'}];
  for(const[sigma,color]of[[0,'#f4d18c'],[1,'#b9afff']]){const edge=outputColumnTrace(rows,sigma,color,2,`Strip edge σ = ${sigma}`);edge.visible=el('outputSurface').checked;traces.push(edge)}
  traces.push({type:'scatter3d',mode:'lines',name:'Zero-output reference axis',x:[0,0],y:[lo,hi],z:[0,0],line:{color:'#879fb7',width:2,dash:'dash'},showlegend:false,hoverinfo:'skip'});
  const critical=outputColumnTrace(smooth,.5,'#ffffff',9,'Critical-line outline');critical.visible=el('critical').checked;critical.hoverinfo='skip';delete critical.hovertemplate;traces.push(critical);
  const core=outputColumnTrace(smooth,.5,smooth.map(row=>row.gradient[criticalColumn]),5,'Critical-line zeta output');
  Object.assign(core.line,{colorscale:scales[mode],cmin:0,cmax:gmax,showscale:!el('outputSurface').checked,colorbar:{title:{text:'|ζ′|'},thickness:14,len:.65}});
  core.visible=el('critical').checked;traces.push(core);
  if(el('outputNeighbors').checked)for(const[sigma,color]of[[.4,'#8cebf0'],[.6,'#eeadff']])traces.push(outputColumnTrace(smooth,sigma,color,3,`Neighbor σ = ${sigma}`));
  const focus=outputFocusRoot(),section=focus?OUT.extraRows.find(row=>row.t===focus.t):null;
  if(section&&focus.t>=lo&&focus.t<=hi){
    const q=D.sigma.map((sigma,j)=>outputPosition(section.re[j],section.im[j],section.t));
    traces.push({type:'scatter3d',mode:'lines',name:'Selected exact-height zeta section',x:q.map(p=>p[0]),y:q.map(p=>p[1]),z:q.map(p=>p[2]),line:{color:'#fff0cd',width:4},showlegend:false,
      customdata:D.sigma.map((sigma,j)=>[sigma,section.re[j],section.im[j]]),hovertemplate:'Evaluated section at selected height<br>σ=%{customdata[0]:.4f}<br>t=%{y:.10f}<br>Re ζ=%{customdata[1]:.6f}<br>Im ζ=%{customdata[2]:.6f}<extra></extra>'});
  }
  traces.push(outputRootTrace(false),outputNonzeroTrace(false));
  if(el('near').checked){
    const near=[];for(const row of rows)for(let j=0;j<D.sigma.length;j++){const r=Math.hypot(row.re[j],row.im[j]);if(r<.1)near.push({p:outputPosition(row.re[j],row.im[j],row.t),sigma:D.sigma[j],r})}
    traces.push({type:'scatter3d',mode:'markers',name:'Near-zero output samples',x:near.map(p=>p.p[0]),y:near.map(p=>p.p[1]),z:near.map(p=>p.p[2]),customdata:near.map(p=>[p.sigma,p.r]),marker:{size:3,color:'#f9c1e7',symbol:'circle-open'},showlegend:false,hovertemplate:'Near-zero sample<br>σ=%{customdata[0]:.4f}<br>t=%{y:.8f}<br>|ζ|=%{customdata[1]:.6f}<extra></extra>'});
  }
  el('rangeLabel').textContent=`${lo.toFixed(1)}–${hi.toFixed(1)}`;
  el('status').textContent=`${(rows.length*D.sigma.length).toLocaleString()} output samples · ${outputRoots().length} independently found zeros`;
  el('shadingNote').textContent=mode==='hue'?'All surface samples use the original |ζ′| hue scale. Radial compression changes geometry only, never zeta values or colors.':mode==='gray'?'Grayscale encodes the original |ζ′| across the whole sheet. It is independent of camera lighting.':'Hue and grayscale brightness both use the original |ζ′|. Camera lighting does not recolor the sheet.';
  el('features').innerHTML='<b>Output geometry</b><br>Gold edge: σ = 0. Lavender edge: σ = 1. White outline: the actual σ = ½ trajectory.<br><br><b>Two zero conditions</b><br>A point of the output sheet reaches its central axis only when Re ζ and Im ζ both vanish. Its σ is read from the input panel below.<br><br><b>Primes</b><br>The separate comparison uses sums over zeta zeros. Individual loops or zeros are not individual primes.';
  updateOutputEvidence();
  return traces.filter(Boolean);
}
function outputLayout(){
  const[lo,hi]=interval(),rows=outputRows(true);let bound=.5;
  const columns=el('outputSurface').checked?D.sigma.map((_,j)=>j):[.4,.5,.6].map(sigma=>D.sigma.indexOf(sigma));
  for(const row of rows)for(const j of columns){const q=outputPosition(row.re[j],row.im[j],row.t);bound=Math.max(bound,Math.abs(q[0]),Math.abs(q[2]))}
  bound*=1.08;
  const compressed=el('radialScale').value==='asinh',fit=Math.min(1,Math.max(.5,(graph.clientWidth-100)/650));
  const axis=(title,range,hidden)=>({title:{text:title,font:{color:'#cad9eb',size:12}},range,visible:!hidden,color:'#96aec9',gridcolor:'#23354b',zerolinecolor:'#6d839a',showbackground:false});
  return{paper_bgcolor:'#0b1220',plot_bgcolor:'#0b1220',font:{color:'#dae5f5',family:'system-ui'},margin:{l:18,r:78,t:24,b:24},showlegend:false,
    scene:{xaxis:axis(compressed?'U = Re ζ · asinh(|ζ|) / |ζ|':'X = Re ζ(σ + it)',[-bound,bound],cameraMode==='side'),yaxis:axis('t ↑',[lo,hi],cameraMode==='front'),zaxis:axis(compressed?'V = Im ζ · asinh(|ζ|) / |ζ|':'Z = Im ζ(σ + it)',[-bound,bound],cameraMode==='top'),aspectmode:'manual',aspectratio:{x:1.25*fit,y:2.5*fit,z:1.25*fit},camera:currentCamera}};
}
function updateOutputLabels(){
  const compressed=el('radialScale').value==='asinh';
  el('viewTitle').textContent='Zeta itself, winding through space';
  el('viewFormula').textContent=compressed?'(U, Y, V) = (a Re ζ(s), t, a Im ζ(s)) · a = asinh(|ζ|) / |ζ| · a(0) = 1':'(X, Y, Z) = (Re ζ(σ + it), t, Im ζ(σ + it))';
  el('outputFormula').textContent=compressed?'(U, Y, V) = (a Re ζ(s), t, a Im ζ(s)) · a = asinh(|ζ|) / |ζ| · a(0) = 1':'(X, Y, Z) = (Re ζ(σ + it), t, Im ζ(σ + it))';
  el('viewBadge').textContent=compressed?'Actual zeta · radial compression ON':'Actual zeta · raw radial scale';
  el('geometryNote').textContent='The real and imaginary zeta outputs form the shape. All σ ∈ [0,1] remain present. No chosen twist or expanding cone is added.';
  el('viewFoot').textContent=(compressed?'Radial asinh compression preserves complex phase and the zero set; inverse radius is sinh(r). Raw scale is available. ':'Raw radius equals |ζ|. ')+'The parameterized output sheet can overlap; use hover and the input plane to distinguish σ. Axis aspect ratios are stretched for readability.';
  el('resolutionNote').textContent='All 51 σ columns. Mesh Δt = 0.10, or 0.05 with Full mesh; complete evaluated rows are inserted at the 29 refined zero heights. Critical trajectory uses Δt = 0.05.';
  el('criticalLabel').textContent='Highlight the actual σ = ½ trajectory';
  el('zeroLabel').textContent='Independent numerical ζ zeros';
  el('readGeometry').textContent='The white-outlined critical trajectory moves around the output axis and returns near it at numerical zeros. It is not fixed on that axis. Amber marks a nonzero point with σ = ½. The input panel retains the critical line at σ = ½. Re/Im contours, when enabled, appear in the input panel.';
  document.querySelectorAll('[data-camera]').forEach((b,i)=>b.textContent=['Perspective','End-on · complex output','Side · imaginary / t','Front · real / t'][i]);
  el('playRotation').disabled=true;
}
function enterOutputMode(){
  el('viewMode').value='output';el('inputCoordinates').value='standard';el('window').value='100';el('center').value='51';el('center').disabled=true;
  el('outputFocus').value='all';el('critical').checked=true;el('zeros').checked=true;cameraMode='perspective';currentCamera=selectedCamera();updateViewLabels();
  document.querySelectorAll('[data-camera]').forEach(b=>b.classList.toggle('active',b.dataset.camera===cameraMode));return draw();
}
function setupOutput(){
  OUT.roots.forEach((p,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent=`Zero ${p.index} · t = ${p.t.toFixed(6)}`;el('outputFocus').append(option)});
  el('openOutput').addEventListener('click',enterOutputMode);
  el('radialScale').addEventListener('change',()=>{updateViewLabels();draw()});
  for(const id of ['outputSurface','outputNeighbors'])el(id).addEventListener('change',draw);
  el('outputFocus').addEventListener('change',()=>{
    const t=outputFocusHeight();el('window').value=t===null?'100':'5';el('center').value=t===null?'51':String(t);el('center').disabled=t===null;
    cameraMode='perspective';currentCamera=selectedCamera();document.querySelectorAll('[data-camera]').forEach(b=>b.classList.toggle('active',b.dataset.camera===cameraMode));draw();
  });
}
