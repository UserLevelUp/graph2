// consumer: graph.riemann.surface.outputdata
// publish: graph.riemann.surface.primes
// x is an arithmetic cutoff, not the imaginary height t of a zero.
function zeroPairContribution(x,rho){
  const phase=rho.t*Math.log(x),den=rho.sigma*rho.sigma+rho.t*rho.t;
  return -2*Math.pow(x,rho.sigma)*(rho.sigma*Math.cos(phase)+rho.t*Math.sin(phase))/den;
}
function primePlotTraces(){
  const p=OUT.primes,k=el('primePairs').value,detrend=el('primeScale').value==='error';
  const adjust=(y,x)=>detrend?y-x:y;
  // Explicit vertices preserve both vertical jumps and the slope -1 between
  // jumps after subtracting x. An hv line on detrended integer samples would not.
  const stepX=[p.integerX[0]],stepY=[adjust(p.integerPsi[0],p.integerX[0])];
  for(let i=1;i<p.integerX.length;i++){
    const x=p.integerX[i];stepX.push(x,x);stepY.push(adjust(p.integerPsi[i-1],x),adjust(p.integerPsi[i],x));
  }
  const out=[
    {type:'scatter',mode:'lines',name:detrend?'Exact ψ − x':'Exact ψ staircase',x:stepX,y:stepY,line:{color:'#80dbc7',width:2},hovertemplate:`x=%{x}<br>${detrend?'ψ(x) − x':'ψ(x)'}=%{y:.6f}<extra></extra>`},
    {type:'scatter',mode:'lines',name:`Finite sum${detrend?' − x':''} · ${k} zero pairs`,x:p.x,y:p.approximations[k].map((v,i)=>adjust(v,p.x[i])),line:{color:'#c4a3ff',width:2.5},hovertemplate:`x=%{x:.2f}<br>Finite sum${detrend?' − x':''}=%{y:.6f}<extra></extra>`}
  ];
  for(const [prime,color,symbol,name]of[[true,'#f294e4','circle','Prime jump midpoint'],[false,'#ffbf70','diamond','Higher prime power midpoint']]){
    const jumps=p.jumps.filter(j=>(j.exponent===1)===prime);
    out.push({type:'scatter',mode:'markers',name,x:jumps.map(j=>j.n),y:jumps.map(j=>adjust(j.atPsi0,j.n)),customdata:jumps.map(j=>[j.prime,j.exponent,j.weight,j.atPsi0]),marker:{color,symbol,size:prime?7:8,line:{color:'#091423',width:1}},hovertemplate:'n=%{x}<br>%{customdata[0]}^%{customdata[1]}<br>Jump weight log(p)=%{customdata[2]:.6f}<br>ψ₀ midpoint=%{customdata[3]:.6f}<extra></extra>'});
  }
  return out;
}
function selectedWaveRoot(){
  const focus=el('outputFocus').value,index=focus!==''&&focus!=='all'&&focus!=='nonzero'?Number(focus):0;
  return OUT.primes.zeroPairs[index]||OUT.primes.zeroPairs[0];
}
function primeWaveTrace(){
  const rho=selectedWaveRoot();
  return{type:'scatter',mode:'lines',name:'One conjugate zero pair',x:OUT.primes.x,y:OUT.primes.x.map(x=>zeroPairContribution(x,rho)),line:{color:'#ffcf7e',width:2},hovertemplate:'Arithmetic cutoff x=%{x:.2f}<br>Pair contribution=%{y:.6f}<extra></extra>'};
}
function primeVisibleYRange(traces,range){
  let lo=Infinity,hi=-Infinity;
  for(const trace of traces)for(let i=0;i<trace.x.length;i++)if(trace.x[i]>=range[0]&&trace.x[i]<=range[1]){lo=Math.min(lo,trace.y[i]);hi=Math.max(hi,trace.y[i])}
  const pad=Math.max(.15,(hi-lo)*.12);return[lo-pad,hi+pad];
}
async function drawPrimeComparison(){
  const p=OUT.primes,k=Number(el('primePairs').value),detrend=el('primeScale').value==='error',range=el('primeRange').value==='detail'?[90,100]:[2,100];
  const axis={color:'#b7c9df',gridcolor:'#2c4057',zerolinecolor:'#61728b'};
  const traces=primePlotTraces();
  const base={paper_bgcolor:'#101b2c',plot_bgcolor:'#0c1625',font:{color:'#dce7f4',family:'system-ui'},margin:{l:62,r:22,t:28,b:48},legend:{orientation:'h',y:1.22,font:{size:11}},xaxis:{...axis,title:{text:'x · arithmetic cutoff (not zero height t)'},range},yaxis:{...axis,title:{text:detrend?'Weighted count minus x':'Weighted prime-power count ψ'},range:primeVisibleYRange(traces,range)}};
  await Plotly.react(el('primePlot'),traces,base,{responsive:true,displaylogo:false});
  const rho=selectedWaveRoot();
  const wave=[primeWaveTrace()];
  await Plotly.react(el('zeroWavePlot'),wave,{...base,showlegend:false,margin:{l:62,r:22,t:8,b:45},yaxis:{...axis,title:{text:'One pair’s contribution'},range:primeVisibleYRange(wave,range)}},{responsive:true,displaylogo:false});
  el('zeroWaveLabel').textContent=`One zero pair: σ = ${rho.sigma.toFixed(6)}, t = ${rho.t.toFixed(6)}. Its phase is t log(x), so it contributes across the whole x range.`;
  el('primeScope').textContent=`${k} of the 29 positive-height zeros in 1 ≤ t ≤ 101, paired with their conjugates. Pink marks the 25 primes ≤ 100; amber marks 10 higher prime powers. Finite truncation can oscillate and overshoot; it is not an exact prime detector.`;
  const error=p.errors.find(e=>e.pairs===k);
  el('primeErrors').textContent=`Measured error at ${error.halfIntegerCount} half-integers from 2.5 to 99.5: RMS ${error.halfIntegerRmse.toFixed(4)}, maximum absolute ${error.halfIntegerMaxAbs.toFixed(4)}. This describes these samples, not a bound on the omitted zeros.`;
}
function setupPrimes(){
  el('openPrimes').addEventListener('click',()=>{el('primeDialog').showModal();drawPrimeComparison()});
  el('closePrimes').addEventListener('click',()=>el('primeDialog').close());
  for(const id of ['primePairs','primeScale','primeRange'])el(id).addEventListener('change',drawPrimeComparison);
}
