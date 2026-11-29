// consumer: graph.riemann.surface.rootchecks
// consumer: graph.riemann.surface.symmetry
// publish: graph.riemann.surface.checks
function setupChecks(){
  const button=document.createElement('button');button.id='showChecks';button.textContent='Numerical checks';button.style.marginTop='8px';
  el('playRotation').parentElement.append(document.createElement('br'),button);
  const summary=document.createElement('div');summary.className='hint';summary.id='checkSummary';
  const r=CHECKS.root,s=CHECKS.symmetry;
  summary.textContent=r?`${r.summary.discoveredCount} roots found · ${r.summary.boundaryCount} boundary turns. Finite numerical checks.`:'Numerical checks have not been generated.';
  button.parentElement.after(summary);button.disabled=!(r&&s);
  if(r&&s){
    const b=r.boundaryCounts.at(-1);
    el('checksDetails').innerHTML=`<p><b>Independent root search:</b> ${r.summary.discoveredCount} roots discovered by scanning the full strip, then refining both real and imaginary coordinates. Existing root labels were compared only afterward.</p><p><b>Boundary count:</b> ${r.summary.boundaryCount} turns at all ${r.boundaryCounts.length} tested resolutions. Finest step ${b.step}; largest adjacent phase step ${b.maximumAdjacentPhaseRadians.toPrecision(4)} radians. A separate ζ′/ζ contour quadrature converges toward the same count.</p><p><b>Reflection check:</b> ξ(1−σ+it) = conjugate ξ(σ+it). Maximum relative grid residual ${s.grid.maxRelativeResidual.toExponential(2)} over ${s.grid.samples.toLocaleString()} samples; ${s.method.referenceCount} independent ${s.method.referencePrecisionDecimalDigits}-digit references.</p><p><b>Scope:</b> 0 ≤ σ ≤ 1, 1 ≤ t ≤ 101. These are reproducible floating-point checks of known properties, not an interval certificate or a proof of RH. Spiral geometry does not generate the roots.</p><p><a href="https://dlmf.nist.gov/25.4" target="_blank" rel="noopener" style="color:#8ed6d3">NIST reflection formulas</a> · <a href="https://dlmf.nist.gov/25.10" target="_blank" rel="noopener" style="color:#8ed6d3">NIST zeros and critical line</a></p>`;
    el('rootCheckImage').src=CHECK_IMAGES.root;el('symmetryCheckImage').src=CHECK_IMAGES.symmetry;
  }
  button.addEventListener('click',()=>el('checksDialog').showModal());
  el('closeChecks').addEventListener('click',()=>el('checksDialog').close());
  const label=document.createElement('label');label.className='stripOnly comparisonOnly';
  const checkbox=document.createElement('input');checkbox.type='checkbox';checkbox.id='axisExample';
  label.append(checkbox,'Nonzero point on the critical line');el('near').closest('label').after(label);
  label.hidden=!['strip','input'].includes(el('viewMode').value);
  checkbox.addEventListener('change',draw);
  el('inspectAxis').addEventListener('click',()=>{
    el('checksDialog').close();el('viewMode').value='input';el('inputCoordinates').value='standard';
    el('window').value='25';el('center').value='20';el('center').disabled=false;
    checkbox.checked=true;cameraMode='perspective';currentCamera=selectedCamera();updateViewLabels();draw();
  });
}
function axisExampleTrace(flat){
  const p=CHECKS.symmetry?.imaginaryPlaneCrossingCounterexample;
  if(!p||!el('axisExample')?.checked)return null;
  const t=Number(p.t),[lo,hi]=interval();if(t<lo||t>hi)return null;
  return{type:flat?'scatter':'scatter3d',mode:'markers',x:[flat?.5-inputOffset():0],y:[t],...(flat?{}:{z:[0]}),
    marker:{size:flat?11:7,color:'#ffb454',symbol:'diamond',line:{color:'#fff',width:1}},showlegend:false,
    hovertemplate:`NOT a zeta zero<br>σ = ½<br>t = ${t.toFixed(10)}<br>Re ζ ≈ ${Number(p.zeta.re).toFixed(6)}<br>Im ζ ≈ ${Number(p.zeta.im).toExponential(2)}<br>|ζ| ≈ ${p.absZeta.toFixed(6)}<extra></extra>`};
}
