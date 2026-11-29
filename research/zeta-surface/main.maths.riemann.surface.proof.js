// consumer: graph.riemann.surface.strip
// consumer: graph.riemann.surface.rootchecks
// consumer: graph.riemann.surface.symmetry
// publish: graph.riemann.surface.proof
// This mode illustrates an external theorem's conclusion, not its proof steps.
function proofRoots(){const[lo,hi]=interval();return CHECKS.root.discoveredRoots.filter(p=>p.t>=lo&&p.t<=hi)}
function proofRootTrace(flat){
  const roots=proofRoots(),points=roots.map(p=>flat?[p.sigma-inputOffset(),p.t,0]:stripPosition(p.sigma,p.t));
  return{type:flat?'scatter':'scatter3d',mode:'markers',name:'Independently refined zeros',
    x:points.map(p=>p[0]),y:points.map(p=>p[1]),...(flat?{}:{z:points.map(p=>p[2])}),
    marker:{size:flat?7:6,color:'#ff8bdf',line:{color:'#ffffff',width:1}},visible:el('zeros').checked,showlegend:false,
    customdata:roots.map(p=>[p.sigma,p.highPrecisionResidual,p.doubleSigmaDeviation]),
    hovertemplate:'Independent full-strip root search<br>σ=%{customdata[0]:.16f}<br>t=%{y:.10f}<br>High-precision residual=%{customdata[1]:.2e}<br>Double-precision |σ−½|=%{customdata[2]:.2e}<br>Numerical evidence, not an interval certificate<extra></extra>'};
}
function proofNonzeroTrace(flat){
  const p=CHECKS.symmetry.imaginaryPlaneCrossingCounterexample,[lo,hi]=interval(),t=Number(p.t);
  if(t<lo||t>hi)return null;
  return{type:flat?'scatter':'scatter3d',mode:'markers',name:'Nonzero point on the axis',
    x:[flat?.5-inputOffset():0],y:[t],...(flat?{}:{z:[0]}),
    marker:{size:flat?11:8,color:'#ffb454',symbol:'diamond',line:{color:'#ffffff',width:1}},showlegend:false,
    hovertemplate:`Axis point, NOT a zero<br>σ = ½<br>t = ${t.toFixed(10)}<br>|ζ| ≈ ${p.absZeta.toFixed(6)}<br>Axis membership is not a zero test<extra></extra>`};
}
function proofFocusHeight(){
  const value=el('proofFocus').value;
  if(value==='nonzero')return Number(CHECKS.symmetry.imaginaryPlaneCrossingCounterexample.t);
  return value!==''&&value!=='all'?CHECKS.root.discoveredRoots[Number(value)]?.t:null;
}
function proofCrossSection(flat){
  const t=proofFocusHeight(),[lo,hi]=interval();if(t==null||t<lo||t>hi)return null;
  const points=D.sigma.map(s=>flat?[s-inputOffset(),t,0]:stripPosition(s,t));
  return{type:flat?'scatter':'scatter3d',mode:'lines',name:'Selected height',x:points.map(p=>p[0]),y:points.map(p=>p[1]),...(flat?{}:{z:points.map(p=>p[2])}),line:{color:'#f5eee4',width:flat?1:3,dash:'dot'},hoverinfo:'skip',showlegend:false};
}
function proofInputTraces(){return[proofRootTrace(true),proofNonzeroTrace(true),proofCrossSection(true)].filter(Boolean)}
function proofTraces(){
  // Strip samples and colors are unchanged. Replace reference-list markers with
  // unconstrained full-strip refinement results; never clamp their sigma to 1/2.
  const traces=stripTraces().filter(p=>p.name!=='Reference zeta zeros');
  traces.push(proofRootTrace(false),proofNonzeroTrace(false),proofCrossSection(false));
  el('features').innerHTML='<b>External theorem → this display</b><br>ζ(s) = 0 ⇒ σ = ½ ⇒ X = Z = 0.<br>The reverse implication is false.<br><br><b>Pink</b>: independently refined numerical roots.<br><b>Amber diamond</b>: an axis point with |ζ| ≈ 2.34018.<br><br>The theorem does not assign colors, count these roots, prove they are simple, or label primes.';
  el('status').textContent=`${proofRoots().length} independently refined roots in this window · external theorem illustrated`;
  return traces.filter(Boolean);
}
function updateProofLabels(){
  updateStripLabels();
  el('viewTitle').textContent='RH theorem on the colored spiral';
  el('viewFormula').textContent='ζ(σ + it) = 0 ⇒ σ = ½ ⇒ radial distance = (t/10)|σ − ½| = 0';
  el('geometryNote').textContent='The external theorem restricts the zero set. The complete colored strip stays visible; it is not collapsed or recolored to enforce the result.';
  el('viewFoot').textContent='The spiral is our reversible coordinate map. Its center is the entire critical line. Pink roots come from an independent numerical search; amber marks a nonzero point. Formal proof provenance is separate from this rendering.';
  el('zeroLabel').textContent='Independent numerical ζ zeros';
  el('readGeometry').textContent='The theorem gives a one-way implication: a zeta zero lies on the axis. It does not say every axis point is a zero. Radius here is distance from σ = ½, not |ζ|. Color remains |ζ′| in the original input coordinates.';
  el('playRotation').disabled=true;
}
function enterProofMode(){
  el('viewMode').value='proof';el('inputCoordinates').value='standard';el('window').value='100';el('center').value='51';el('center').disabled=true;
  el('proofFocus').value='all';el('critical').checked=true;el('zeros').checked=true;
  cameraMode='perspective';currentCamera=selectedCamera();updateViewLabels();
  document.querySelectorAll('[data-camera]').forEach(b=>b.classList.toggle('active',b.dataset.camera===cameraMode));
  return draw();
}
function setupProof(){
  const focus=el('proofFocus');
  CHECKS.root.discoveredRoots.forEach((p,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent=`Zero ${i+1} · t = ${p.t.toFixed(6)}`;focus.append(option)});
  el('openProof').addEventListener('click',enterProofMode);
  focus.addEventListener('change',()=>{
    const t=proofFocusHeight();el('window').value=t==null?'100':'5';el('center').value=t==null?'51':String(t);el('center').disabled=t==null;
    cameraMode=t==null?'perspective':'top';currentCamera=selectedCamera();
    document.querySelectorAll('[data-camera]').forEach(b=>b.classList.toggle('active',b.dataset.camera===cameraMode));draw();
  });
  el('proofSources').addEventListener('click',()=>el('proofDialog').showModal());
  el('closeProof').addEventListener('click',()=>el('proofDialog').close());
  const list=el('proofLinks');
  for(const source of PROOF.sources){const li=document.createElement('li'),a=document.createElement('a');a.textContent=source.label;a.href=source.url;a.target='_blank';a.rel='noopener';li.append(a);list.append(li)}
  el('proofVersion').textContent=`Source: ${PROOF.author} with ${PROOF.collaborator}. Community source commit ${PROOF.commit}. Inspected ${PROOF.inspectedDate}.`;
}
