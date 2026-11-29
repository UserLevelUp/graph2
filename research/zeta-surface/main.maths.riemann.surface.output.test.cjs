/** Production zeta-output geometry and finite prime-comparison checks.
 * consumer: graph.riemann.surface.output
 * consumer: graph.riemann.surface.outputdata
 * consumer: graph.riemann.surface.primes
 * publish: graph.riemann.surface.output.review
 * Run: node --jitless research/zeta-surface/main.maths.riemann.surface.output.test.cjs
 * Node VM checks: not browser pixels, interval arithmetic, or Lean verification.
 */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const crypto=require('node:crypto');
const root=__dirname;
const files={output:'main.maths.riemann.surface.output.js',primes:'main.maths.riemann.surface.primes.js',curves:'main.maths.riemann.surface.curves.js',strip:'main.maths.riemann.surface.strip.js',renderer:'main.maths.riemann.surface.render.py',data:'surface-data.json',outputData:'output-data.json',outputValidation:'output-validation.json',roots:'root-checks.json',symmetry:'symmetry-checks.json',test:path.basename(__filename)};
const read=name=>fs.readFileSync(path.join(root,name),'utf8');
const sha=value=>crypto.createHash('sha256').update(value).digest('hex');
const receipt={traceId:'graph.riemann.surface.output.review',verifiedAtUtc:new Date().toISOString(),nodeVersion:process.version,nodeExecArgv:process.execArgv,passed:false,inputs:{},limitations:['Production JavaScript executes with DOM and Plotly stubs, not a browser or a WebGL renderer.','This Windows Node v24.22.3 run used --jitless after an initial JIT-enabled process terminated in a native V8 fatal error before reporting assertions.','One later --jitless run transiently reported a missing VM global el during outputLayout; an unchanged rerun passed. This harness is supplemented by separate browser observations.','Finite explicit-formula terms are checked arithmetically; no bound for omitted zeros is certified.','No interval root inclusion, exhaustive zero count, or external Lean proof is certified.'],results:[]};
function close(a,b,label,tol=1e-10){assert(Number.isFinite(a)&&Number.isFinite(b),label+' is finite');assert(Math.abs(a-b)<=tol,`${label}: ${a} versus ${b}`)}
function makeElement(){return{value:'',checked:false,hidden:false,disabled:false,style:{},textContent:'',innerHTML:'',children:[],events:{},classList:{toggle(k,v){this[k]=v}},append(...v){this.children.push(...v)},addEventListener(k,fn){this.events[k]=fn},showModal(){this.open=true},close(){this.open=false}}}
async function main(){try{
  for(const[key,name]of Object.entries(files))receipt.inputs[key]={path:name,sha256:sha(fs.readFileSync(path.join(root,name)))};
  const D=JSON.parse(read(files.data)),OUT=JSON.parse(read(files.outputData)),CHECKS={root:JSON.parse(read(files.roots)),symmetry:JSON.parse(read(files.symmetry))};
  const initialHashes=[D,OUT,CHECKS].map(v=>sha(JSON.stringify(v)));
  const elements={},el=id=>elements[id]??=makeElement(),cameras=['perspective','front','side','top'];
  const buttons=cameras.map(camera=>Object.assign(makeElement(),{dataset:{camera}}));
  const palettes={hue:[[0,'#102030'],[1,'#abcdef']],combined:[[0,'#112233'],[1,'#ddeeff']],gray:[[0,'#222222'],[1,'#eeeeee']]};
  let bounds=[1,101],draws=0;
  const plotCalls=[];
  const ctx={D,OUT,CHECKS,el,Math,structuredClone,cameraMode:'perspective',currentCamera:{},graph:{clientWidth:900},gmax:D.gradient.reduce((m,r)=>Math.max(m,...r),0),scales:palettes,cameras:{},videos:{},interval:()=>bounds,document:{querySelectorAll:s=>s==='[data-camera]'?buttons:[],createElement:makeElement},Plotly:{react(target,traces,layout){plotCalls.push({target,traces,layout});return Promise.resolve()}},draw(){draws++;return Promise.resolve()}};
  vm.createContext(ctx);const run=s=>vm.runInContext(s,ctx);
  const renderer=read(files.renderer);run(renderer.match(/^const slopeBrightness=.*;$/m)[0]);
  for(const name of ['curves','strip','output','primes'])run(read(files[name]));
  el('viewMode').value='output';el('colorMode').value='hue';el('radialScale').value='asinh';el('inputCoordinates').value='standard';el('outputFocus').value='all';el('zeros').checked=true;el('critical').checked=true;

  // Prime ground truth is checked by trial division, independent of the sieve.
  const p=OUT.primes,isPrime=n=>n>=2&&!Array.from({length:Math.max(0,Math.floor(Math.sqrt(n))-1)},(_,i)=>i+2).some(d=>n%d===0);
  const truePrimes=Array.from({length:101},(_,n)=>n).filter(isPrime),jumps=[];
  for(const prime of truePrimes)for(let n=prime,exponent=1;n<=100;n*=prime,exponent++)jumps.push({n,prime,exponent,weight:Math.log(prime)});
  jumps.sort((a,b)=>a.n-b.n);assert.equal(truePrimes.length,25);assert.equal(jumps.length,35);
  assert.deepEqual(p.jumps.map(j=>j.n),jumps.map(j=>j.n));
  jumps.forEach((j,i)=>{const a=p.jumps[i];assert.equal(a.prime,j.prime);assert.equal(a.exponent,j.exponent);close(a.weight,j.weight,'Prime-power weight');close(a.atPsi0,jumps.filter(k=>k.n<j.n).reduce((v,k)=>v+k.weight,0)+j.weight/2,'Prime-power midpoint')});
  p.integerX.forEach((x,i)=>close(p.integerPsi[i],jumps.filter(j=>j.n<=x).reduce((v,j)=>v+j.weight,0),'Right-continuous weighted staircase'));
  assert(p.x.every(x=>x>=2&&x<=100),'Explicit formula stays away from x=1');
  assert.equal(p.zeroPairs.length,29);

  // Independent amplitude/phase form of the conjugate-pair contribution.
  const pair=(x,rho)=>-2*Math.pow(x,rho.sigma)/Math.hypot(rho.sigma,rho.t)*Math.cos(rho.t*Math.log(x)-Math.atan2(rho.t,rho.sigma));
  for(const rho of [{sigma:.5,t:0},{sigma:.31,t:8.3},...p.zeroPairs])for(const x of [2,2.5,7.3,23,96,97,100])close(run(`zeroPairContribution(${x},${JSON.stringify(rho)})`),pair(x,rho),'Pair amplitude/phase identity',3e-12);
  for(const x of [2,9,97])close(run(`zeroPairContribution(${x},{sigma:.5,t:0})`),-4*Math.sqrt(x),'Synthetic zero-frequency expression');
  for(const count of [0,5,10,29]){
    assert.equal(p.approximations[count].length,p.x.length);
    p.x.forEach((x,i)=>{const baseline=x-Math.log(2*Math.PI)-.5*Math.log1p(-1/(x*x));const expected=baseline+p.zeroPairs.slice(0,count).reduce((v,rho)=>v+pair(x,rho),0);close(p.approximations[count][i],expected,'Finite explicit formula',1e-9)});
  }
  for(const mode of ['raw','error'])for(const count of ['0','5','10','29']){
    el('primeScale').value=mode;el('primePairs').value=count;
    const traces=run('primePlotTraces()'),exact=traces.find(t=>t.name===(mode==='error'?'Exact ψ − x':'Exact ψ staircase')),approx=traces.find(t=>t.name.startsWith('Finite sum'));
    assert(exact&&approx);assert.equal(approx.x.length,p.x.length);assert.equal(traces.find(t=>t.name==='Prime jump midpoint').x.length,25);assert.equal(traces.find(t=>t.name==='Higher prime power midpoint').x.length,10);
    approx.x.forEach((x,i)=>close(approx.y[i],p.approximations[count][i]-(mode==='error'?x:0),'Displayed approximate curve'));
    // ψ−x must decrease at slope -1 between jumps, never fake flat steps.
    assert(!exact.line.shape||exact.line.shape==='linear','Explicit vertices use linear edges');
    for(let i=1;i<exact.x.length;i++)if(exact.x[i]>exact.x[i-1])close((exact.y[i]-exact.y[i-1])/(exact.x[i]-exact.x[i-1]),mode==='error'?-1:0,'Between-jump slope',1e-11);
  }
  for(const focus of ['all','nonzero',...p.zeroPairs.map((_,i)=>String(i))]){
    el('outputFocus').value=focus;const index=['all','nonzero'].includes(focus)?0:Number(focus),wave=run('primeWaveTrace()');
    assert.equal(run('selectedWaveRoot()').t,p.zeroPairs[index].t);wave.x.forEach((x,i)=>close(wave.y[i],pair(x,p.zeroPairs[index]),'Selected pair wave',3e-12));
  }
  receipt.primeChecks={primeCount:25,higherPrimePowerCount:10,finiteTerms:[0,5,10,29],pairIdentityChecks:(p.zeroPairs.length+2)*7,focusChoices:31,midpointConvention:true,detrendedBetweenJumpSlope:-1};
  // The 90..100 detail view must fit visible y values, not the full 0..100 count.
  el('primeScale').value='raw';el('primePairs').value='29';el('primeRange').value='detail';el('outputFocus').value='0';
  const visibleRange=run('primeVisibleYRange(primePlotTraces(),[90,100])'),jump97=p.jumps.find(j=>j.n===97);
  assert(visibleRange[0]>85&&visibleRange[0]<90,'Detail lower bound follows visible counts');
  assert(visibleRange[1]>94&&visibleRange[1]<100,'Detail upper bound follows visible counts');
  assert(jump97.before>=visibleRange[0]&&jump97.after<=visibleRange[1],'Both sides of the 97 jump fit');
  assert(visibleRange[0]>0,'Invisible x=0 does not force the y range down to zero');
  const wave=run('primeWaveTrace()'),waveRange=run('primeVisibleYRange([primeWaveTrace()],[90,100])');
  wave.x.forEach((x,i)=>{if(x>=90&&x<=100)assert(wave.y[i]>=waveRange[0]&&wave.y[i]<=waveRange[1],'Every visible wave sample fits')});
  plotCalls.length=0;await run('drawPrimeComparison()');
  const primeCall=plotCalls.find(c=>c.target===el('primePlot')),waveCall=plotCalls.find(c=>c.target===el('zeroWavePlot'));
  assert(primeCall&&waveCall,'Both prime panels drawn');
  assert.deepEqual(Array.from(primeCall.layout.xaxis.range),[90,100]);
  assert.deepEqual(Array.from(primeCall.layout.yaxis.range),Array.from(visibleRange));
  assert.deepEqual(Array.from(waveCall.layout.yaxis.range),Array.from(waveRange));
  receipt.primeChecks.detailYRange=Array.from(visibleRange);receipt.primeChecks.detailWaveYRange=Array.from(waveRange);receipt.primeChecks.detailAxesFollowVisibleData=true;

  // Every extra row is evaluated at an independently discovered root height.
  assert.equal(OUT.roots.length,29);assert.equal(OUT.extraRows.length,29);assert.equal(D.sigma.length,51);
  OUT.extraRows.forEach((row,i)=>{assert.equal(row.t,OUT.roots[i].t);for(const key of ['re','im','gradient'])assert.equal(row[key].length,51)});
  OUT.roots.forEach((r,i)=>{assert.equal(r.sigma,CHECKS.root.discoveredRoots[i].sigma);assert.equal(r.t,CHECKS.root.discoveredRoots[i].t);assert(Math.hypot(r.re,r.im)<1e-11);assert(r.hardy.signChange,'Independent numerical Hardy sign change')});
  const validation=JSON.parse(read(files.outputValidation));assert.equal(validation.passed,true);
  for(const scale of ['raw','asinh'])for(const z of [[0,0],[1e-300,-1e-300],[.125,-.5],[2,3],[-8.7,24]]){
    const q=run(`outputPosition(${z[0]},${z[1]},20,'${scale}')`),r=Math.hypot(...z),displayRadius=Math.hypot(q[0],q[2]);
    assert.equal(q[1],20);close(displayRadius,scale==='raw'?r:Math.asinh(r),'Output radius identity');
    close(q[0]*z[1]-q[2]*z[0],0,'Complex phase preserved');
    const factor=scale==='asinh'&&displayRadius>0?Math.sinh(displayRadius)/displayRadius:1;
    close(q[0]*factor,z[0],'Inverse compression real');close(q[2]*factor,z[1],'Inverse compression imaginary');
  }
  let sampleChecks=0,cameraChecks=0;
  el('outputSurface').checked=true;el('outputNeighbors').checked=true;el('outputFocus').value='all';
  for(const scale of ['raw','asinh'])for(const color of Object.keys(palettes))for(const full of [false,true])for(const range of [[1,101],[12,28],[96,101]]){
    bounds=range;el('radialScale').value=scale;el('colorMode').value=color;el('full').checked=full;el('outputFocus').value='all';
    const expected=D.t.map((t,i)=>({t,re:D.re[i],im:D.im[i],gradient:D.gradient[i],i})).filter(row=>row.t>=range[0]&&row.t<=range[1]&&row.i%(full?1:2)===0).concat(OUT.extraRows.filter(row=>row.t>=range[0]&&row.t<=range[1])).sort((a,b)=>a.t-b.t);
    const fullRows=D.t.map((t,i)=>({t,re:D.re[i],im:D.im[i],gradient:D.gradient[i]})).filter(row=>row.t>=range[0]&&row.t<=range[1]).concat(OUT.extraRows.filter(row=>row.t>=range[0]&&row.t<=range[1])).sort((a,b)=>a.t-b.t);
    const traces=run('outputTraces()'),sheet=traces.find(t=>t.name==='Full zeta output sheet'),curve=traces.find(t=>t.name==='Critical-line zeta output'),marker=traces.find(t=>t.name==='Computed output zeros');
    assert.equal(sheet.x.length,expected.length);assert.strictEqual(sheet.colorscale,palettes[color]);assert.equal(sheet.cmin,0);assert.equal(sheet.cmax,ctx.gmax);assert.equal(sheet.visible,true);assert.equal(sheet.opacity,1);
    expected.forEach((row,i)=>{assert(i===0||row.t>expected[i-1].t,'Rows strictly sorted with no duplicates');for(const key of ['x','y','z','surfacecolor','customdata'])assert.equal(sheet[key][i].length,51);
      for(let j=0;j<51;j++){
        const r=Math.hypot(row.re[j],row.im[j]),a=scale==='asinh'&&r>0?Math.asinh(r)/r:1;
        close(sheet.x[i][j],row.re[j]*a,'Actual output real coordinate');assert.equal(sheet.y[i][j],row.t);close(sheet.z[i][j],row.im[j]*a,'Actual output imaginary coordinate');
        close(Math.hypot(sheet.x[i][j],sheet.z[i][j]),scale==='asinh'?Math.asinh(r):r,'Sample radial magnitude');
        assert.equal(sheet.customdata[i][j][0],D.sigma[j]);assert.equal(sheet.customdata[i][j][1],row.re[j]);assert.equal(sheet.customdata[i][j][2],row.im[j]);assert.equal(sheet.surfacecolor[i][j],row.gradient[j]);sampleChecks++;
      }
    });
    assert.equal(curve.y.length,fullRows.length);assert.strictEqual(curve.line.colorscale,palettes[color]);assert.equal(curve.line.cmax,ctx.gmax);
    fullRows.forEach((row,i)=>{const j=D.sigma.indexOf(.5),r=Math.hypot(row.re[j],row.im[j]),a=scale==='asinh'&&r>0?Math.asinh(r)/r:1;assert.equal(curve.y[i],row.t);close(curve.x[i],row.re[j]*a,'Critical real curve');close(curve.z[i],row.im[j]*a,'Critical imaginary curve');assert.equal(curve.line.color[i],row.gradient[j])});
    const roots=OUT.roots.filter(r=>r.t>=range[0]&&r.t<=range[1]);assert.equal(marker.x.length,roots.length);
    roots.forEach((r,i)=>{const radius=Math.hypot(r.re,r.im),a=scale==='asinh'&&radius>0?Math.asinh(radius)/radius:1;assert.equal(marker.x[i],r.re*a);assert.equal(marker.z[i],r.im*a);assert.equal(marker.customdata[i][1],r.sigma);assert.equal(marker.y[i],r.t);assert(expected.some(row=>row.t===r.t),'Full root-height section retained at every mesh setting')});
    const comparison=traces.find(t=>t.name==='Nonzero critical-line output'),p=CHECKS.symmetry.imaginaryPlaneCrossingCounterexample,hasComparison=+p.t>=range[0]&&+p.t<=range[1];
    assert.equal(Boolean(comparison),hasComparison);if(comparison){const r=Math.hypot(p.zeta.re,p.zeta.im);close(Math.hypot(comparison.x[0],comparison.z[0]),scale==='asinh'?Math.asinh(r):r,'Nonzero stays off output axis');assert(Math.hypot(comparison.x[0],comparison.z[0])>1);assert(!marker.y.includes(+p.t))}
    for(const sigma of [.4,.6])assert(traces.some(t=>t.name===`Neighbor σ = ${sigma}`),'Neighbor trajectory available');
    for(const coords of ['standard','centered']){el('inputCoordinates').value=coords;const offset=coords==='centered'?.5:0,flat=run('outputInputTraces()').find(t=>t.name==='Computed output zeros');roots.forEach((r,i)=>assert.equal(flat.x[i],r.sigma-offset))}
    for(const camera of cameras){ctx.cameraMode=camera;ctx.currentCamera=run('selectedCamera()');const layout=run('outputLayout()');assert.equal(layout.scene.yaxis.range[0],range[0]);assert.equal(layout.scene.yaxis.range[1],range[1]);assert.equal(layout.scene.xaxis.visible,camera!=='side');assert.equal(layout.scene.yaxis.visible,camera!=='front');assert.equal(layout.scene.zaxis.visible,camera!=='top');const bound=layout.scene.xaxis.range[1];assert(bound>0);for(const t of traces)if(t.type==='scatter3d'&&t.visible!==false&&t.name!=='Selected exact-height zeta section')for(let i=0;i<t.x.length;i++)assert(Math.abs(t.x[i])<=bound+1e-10&&Math.abs(t.z[i])<=bound+1e-10,'Output lines within scene bounds');cameraChecks++}
    receipt.results.push({scale,color,fullMesh:full,range,surfaceSamples:expected.length*51,criticalNodes:fullRows.length,rootMarkers:roots.length});
  }
  // Deliberately nonzero test fixture: output markers must preserve values and
  // input sigma, rather than silently enforce the desired zero-axis conclusion.
  bounds=[1,101];const synthetic={index:30,sigma:.6,t:20,re:.125,im:-.5,sourceResidual:.51};OUT.roots.push(synthetic);
  for(const scale of ['raw','asinh'])for(const coords of ['standard','centered']){el('radialScale').value=scale;el('inputCoordinates').value=coords;const out=run('outputRootTrace(false)'),flat=run('outputRootTrace(true)'),i=out.y.length-1,r=Math.hypot(.125,-.5);close(Math.hypot(out.x[i],out.z[i]),scale==='asinh'?Math.asinh(r):r,'Synthetic marker not clamped to axis');close(flat.x[i],coords==='centered'?.1:.6,'Synthetic input sigma retained')}
  OUT.roots.pop();
  el('zeros').checked=false;assert.equal(run('outputRootTrace(false)').visible,false);assert.equal(run('outputRootTrace(true)').visible,false);el('zeros').checked=true;
  el('outputSurface').checked=false;el('outputNeighbors').checked=false;let hidden=run('outputTraces()');assert.equal(hidden.find(t=>t.name==='Full zeta output sheet').visible,false);assert.equal(hidden.find(t=>t.name==='Critical-line zeta output').line.showscale,true);assert(!hidden.some(t=>t.name.startsWith('Neighbor')));el('outputSurface').checked=true;
  run('setupOutput()');assert.equal(el('outputFocus').children.length,29);
  for(const focus of ['all','nonzero',...OUT.roots.map((_,i)=>String(i))]){
    el('outputFocus').value=focus;el('outputFocus').events.change();const t=run('outputFocusHeight()');assert.equal(el('window').value,t===null?'100':'5');assert.equal(el('center').disabled,t===null);assert.equal(ctx.cameraMode,'perspective');
    if(t===null)bounds=[1,101];else{const lo=Math.max(1,Math.min(96,t-2.5));bounds=[lo,lo+5]}
    const traces=run('outputTraces()'),section=traces.find(t=>t.name==='Selected exact-height zeta section');if(['all','nonzero'].includes(focus))assert(!section);else{assert(section);assert.equal(section.x.length,51);assert(section.y.every(y=>y===t));assert(el('outputEvidence').innerHTML.includes('Floating-point evidence'))}
  }
  run('updateOutputLabels()');assert.equal(el('playRotation').disabled,true);
  receipt.geometryChecks={cases:receipt.results.length,samplesChecked:sampleChecks,cameraLayoutChecks:cameraChecks,refinedZeroRows:29,focusChoices:31,compressionInverseAndZeroLimit:true,syntheticMarkerNotClamped:true,nonzeroCriticalPointOffAxis:true};
  assert.deepEqual([D,OUT,CHECKS].map(v=>sha(JSON.stringify(v))),initialHashes,'Production builders leave source arrays unchanged');
  receipt.passed=true;
}catch(error){receipt.error={name:error.name,message:error.message,stack:error.stack};process.exitCode=1}
finally{fs.writeFileSync(path.join(root,'output-verification.json'),JSON.stringify(receipt,null,2)+'\n','utf8');console.log(JSON.stringify({passed:receipt.passed,primeChecks:receipt.primeChecks,geometryChecks:receipt.geometryChecks,error:receipt.error},null,2))}}
main().catch(error=>{console.error(error);process.exitCode=1});
