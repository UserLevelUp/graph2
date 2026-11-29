/** Production RH-mode coordinate and evidence-boundary checks in a Node VM.
 * consumer: graph.riemann.surface.proof
 * consumer: graph.riemann.surface.rootchecks
 * publish: graph.riemann.surface.proof.review
 * Run with Node; this does not run Lean, certify zeta, or inspect browser pixels.
 */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const crypto=require('node:crypto');
const root=__dirname;
const files={proof:'main.maths.riemann.surface.proof.js',strip:'main.maths.riemann.surface.strip.js',curves:'main.maths.riemann.surface.curves.js',checks:'main.maths.riemann.surface.checks.js',renderer:'main.maths.riemann.surface.render.py',source:'rh-proof-source.json',roots:'root-checks.json',symmetry:'symmetry-checks.json',data:'surface-data.json',test:path.basename(__filename)};
const read=name=>fs.readFileSync(path.join(root,name),'utf8');
const hash=value=>crypto.createHash('sha256').update(value).digest('hex');
const receipt={traceId:'graph.riemann.surface.proof.review',verifiedAtUtc:new Date().toISOString(),nodeVersion:process.version,passed:false,inputs:Object.fromEntries(Object.entries(files).map(([key,name])=>[key,{path:name,sha256:hash(fs.readFileSync(path.join(root,name)))}])),limitations:['Executes production JavaScript with a DOM and Plotly stub, not a browser or WebGL renderer.','Does not compile or validate the external Lean development or independently verify its certification.','Does not recompute zeta or certify the local numerical root count.'],results:[]};
function close(a,b,label,tolerance=1e-12){assert(Number.isFinite(a)&&Number.isFinite(b),label+' finite');assert(Math.abs(a-b)<=tolerance,`${label}: ${a} versus ${b}`)}
async function main(){try{
  const D=JSON.parse(read(files.data)),CHECKS={root:JSON.parse(read(files.roots)),symmetry:JSON.parse(read(files.symmetry))},PROOF=JSON.parse(read(files.source));
  const originalDataHash=hash(JSON.stringify(D)),originalChecksHash=hash(JSON.stringify(CHECKS));
  const renderer=read(files.renderer),elements={};
  function makeElement(){return{value:'',checked:false,hidden:false,disabled:false,style:{},textContent:'',innerHTML:'',children:[],events:{},classList:{toggle(name,yes){this[name]=yes}},append(...children){this.children.push(...children)},addEventListener(name,fn){this.events[name]=fn},showModal(){this.open=true},close(){this.open=false}}}
  const el=id=>elements[id]??=makeElement();
  const cameraNames=['perspective','front','side','top'];
  const cameraButtons=cameraNames.map(name=>Object.assign(makeElement(),{dataset:{camera:name}}));
  const groups=Object.fromEntries(['.surfaceOnly','.coneOnly','.meshOnly,.zeroContours','.heightOnly','.stripOnly','.comparisonOnly','.cameras'].map(s=>[s,[makeElement()]]));
  const palettes={hue:[[0,'#102030'],[1,'#abcdef']],combined:[[0,'#112233'],[1,'#ddeeff']],gray:[[0,'#222222'],[1,'#eeeeee']]};
  const gmax=D.gradient.reduce((a,row)=>Math.max(a,...row),0);
  let inputCall,drawCalls=0;
  const context={D,CHECKS,PROOF,el,Math,structuredClone,cameraMode:'perspective',currentCamera:{},graph:{clientWidth:900},gmax,scales:palettes,cameras:{},videos:{strip:'base-strip-video'},document:{querySelectorAll:s=>s==='[data-camera]'?cameraButtons:groups[s]??[],createElement:makeElement},Plotly:{react(target,traces,layout){inputCall={target,traces,layout};return Promise.resolve()}},axisExampleTrace(){throw Error('Legacy axis marker must not run in proof mode')},draw(){drawCalls++;return Promise.resolve()}};
  vm.createContext(context);const run=code=>vm.runInContext(code,context);
  run(renderer.match(/^const slopeBrightness=.*;$/m)[0]);
  run(renderer.match(/^function interval\(\).*$/m)[0]);
  for(const name of ['curves','strip','proof'])run(read(files[name]));
  // Exercise the actual dispatcher, not a test-only equivalent.
  run(renderer.slice(renderer.indexOf('function traces(){'),renderer.indexOf('async function draw(){')));
  el('window').value='100';el('center').value='51';el('colorMode').value='hue';el('viewMode').value='proof';el('inputCoordinates').value='standard';el('proofFocus').value='all';el('critical').checked=true;el('zeros').checked=true;
  run('setupProof()');
  assert.equal(el('proofFocus').children.length,CHECKS.root.discoveredRoots.length,'Every independently discovered root gets a focus option');
  assert.equal(el('proofLinks').children.length,PROOF.sources.length,'All provenance links available');
  assert(/^[a-f0-9]{40}$/.test(PROOF.commit),'Source commit pinned');
  for(const li of el('proofLinks').children){const a=li.children[0];assert(a.href.startsWith('https://'));assert.equal(a.rel,'noopener');assert.equal(a.target,'_blank');if(a.href.includes('/blob/'))assert(a.href.includes('/'+PROOF.commit+'/'),'Source file link pinned to inspected commit')}
  assert(el('proofVersion').textContent.includes(PROOF.commit));
  assert(PROOF.limitations.some(s=>s.includes('No local Lean build')),'Provenance discloses no local formal check');
  assert(PROOF.limitations.some(s=>s.includes('later condensed')),'Original certification distinguished from inspected revision');
  assert(renderer.includes('We have not compiled or rechecked that Lean development locally.'));
  assert(renderer.includes('not a reconstruction of the formal proof'));
  assert(renderer.includes('neither these samples')||renderer.includes('Neither these samples'),'Finite checks limitation presented');
  assert(!/proof\s*:/.test(renderer.match(/^const videos=.*$/m)[0]),'No existing movie masquerades as the new theorem mode');
  assert(renderer.includes('base-strip video has no theorem annotations and is disabled'));
  await el('openProof').events.click();
  assert.equal(el('viewMode').value,'proof');assert.equal(el('inputCoordinates').value,'standard');assert.deepEqual(Array.from(run('interval()')),[1,101]);assert.equal(el('center').disabled,true);assert.equal(context.cameraMode,'perspective');
  assert.equal(el('proofControls').hidden,false);assert.equal(el('proofBand').hidden,false);assert.equal(el('playRotation').disabled,true);
  assert.equal(groups['.surfaceOnly'][0].hidden,true);assert.equal(groups['.coneOnly'][0].hidden,true);assert.equal(groups['.heightOnly'][0].hidden,true);assert.equal(groups['.meshOnly,.zeroContours'][0].hidden,false);assert.equal(groups['.stripOnly'][0].hidden,false);assert.equal(groups['.cameras'][0].hidden,false);
  assert.equal(groups['.comparisonOnly'][0].hidden,true,'Duplicate legacy axis checkbox hidden in theorem mode');
  assert(read(files.checks).includes("label.className='stripOnly comparisonOnly'"),'Legacy checkbox belongs to the hidden comparison controls');
  el('proofSources').events.click();assert.equal(el('proofDialog').open,true);el('closeProof').events.click();assert.equal(el('proofDialog').open,false);
  let samples=0,cameraChecks=0;
  for(const color of Object.keys(palettes))for(const range of [[1,101],[12,28],[96,101]])for(const full of [false,true])for(const coords of ['standard','centered']){
    el('colorMode').value=color;el('window').value=String(range[1]-range[0]);el('center').value=String((range[0]+range[1])/2);el('full').checked=full;el('inputCoordinates').value=coords;el('proofFocus').value='all';
    const offset=coords==='centered'?.5:0;
    run('updateViewLabels()');const traces=run('traces()');await run('drawInputPlane()');
    const rows=D.t.map((t,i)=>i).filter(i=>D.t[i]>=range[0]&&D.t[i]<=range[1]&&i%(full?1:2)===0);
    const sheet=traces.find(t=>t.name==='Full input strip'),heatmap=inputCall.traces[0],roots=CHECKS.root.discoveredRoots.filter(p=>p.t>=range[0]&&p.t<=range[1]);
    assert(sheet,'Dispatcher uses the full strip');assert.equal(sheet.x.length,rows.length);assert.strictEqual(sheet.colorscale,palettes[color]);assert.strictEqual(heatmap.colorscale,palettes[color]);assert.equal(sheet.cmin,0);assert.equal(sheet.cmax,gmax);assert.equal(heatmap.zmin,0);assert.equal(heatmap.zmax,gmax);
    assert(!traces.some(t=>t.name==='Reference zeta zeros'),'No duplicate reference-list roots');
    const marker=traces.find(t=>t.name==='Independently refined zeros'),flat=inputCall.traces.find(t=>t.name==='Independently refined zeros');
    assert.equal(traces.filter(t=>t.name==='Independently refined zeros').length,1);assert.equal(inputCall.traces.filter(t=>t.name==='Independently refined zeros').length,1);assert.equal(marker.x.length,roots.length);assert.equal(flat.x.length,roots.length);
    roots.forEach((p,i)=>{const radius=(p.t/10)*(p.sigma-.5),phase=2*Math.PI*(p.t-1)/10;close(marker.x[i],radius*Math.cos(phase),'Independent sigma in X');close(marker.z[i],radius*Math.sin(phase),'Independent sigma in Z');assert.equal(marker.y[i],p.t);assert.equal(flat.x[i],p.sigma-offset);assert.equal(flat.y[i],p.t);assert.equal(marker.customdata[i][1],p.highPrecisionResidual);assert.equal(marker.customdata[i][2],p.doubleSigmaDeviation)});
    const nonzero=traces.find(t=>t.name==='Nonzero point on the axis'),expectedNonzero=+CHECKS.symmetry.imaginaryPlaneCrossingCounterexample.t>=range[0]&&+CHECKS.symmetry.imaginaryPlaneCrossingCounterexample.t<=range[1];
    assert.equal(Boolean(nonzero),expectedNonzero);if(nonzero){assert.equal(nonzero.x[0],0);assert.equal(nonzero.z[0],0);assert.equal(nonzero.marker.symbol,'diamond');assert(CHECKS.symmetry.imaginaryPlaneCrossingCounterexample.absZeta>2);assert(!marker.y.includes(nonzero.y[0]),'Nonzero point not included in roots');assert(nonzero.hovertemplate.includes('NOT a zero'))}
    assert(!traces.some(t=>t.name==='Selected height'),'No section in all-height selection');
    for(let i=0;i<rows.length;i++){
      for(const key of ['x','y','z','surfacecolor','customdata'])assert.equal(sheet[key][i].length,51,'All sigma columns retained');
      const row=rows[i],t=D.t[row],phase=2*Math.PI*(t-1)/10;
      for(let j=0;j<51;j++){
        const sigma=D.sigma[j],r=t/10*(sigma-.5);close(sheet.x[i][j],r*Math.cos(phase),'Embedding X');close(sheet.z[i][j],r*Math.sin(phase),'Embedding Z');close(Math.hypot(sheet.x[i][j],sheet.z[i][j]),Math.abs(r),'Radius identity');assert.equal(sheet.y[i][j],t);assert.equal(sheet.surfacecolor[i][j],D.gradient[row][j]);assert.equal(heatmap.z[i][j],D.gradient[row][j]);assert.equal(heatmap.x[j],sigma-offset);assert.equal(sheet.customdata[i][j][2],D.re[row][j]);assert.equal(sheet.customdata[i][j][3],D.im[row][j]);samples++;
      }
    }
    assert(inputCall.layout.shapes.some(s=>s.x0===.5-offset&&s.x1===.5-offset),'Input critical line uses selected coordinates');
    for(const camera of cameraNames){context.cameraMode=camera;context.currentCamera=run('selectedCamera()');const l=run('layout()');assert.equal(l.scene.xaxis.visible,camera!=='side');assert.equal(l.scene.yaxis.visible,camera!=='front');assert.equal(l.scene.zaxis.visible,camera!=='top');assert.equal(l.scene.camera.projection.type,camera==='perspective'?'perspective':'orthographic');assert.equal(l.scene.yaxis.range[0],range[0]);assert.equal(l.scene.yaxis.range[1],range[1]);cameraChecks++}
    receipt.results.push({color,range,fullMesh:full,inputCoordinates:coords,samples:rows.length*51,rootMarkers:roots.length,nonzeroAxisMarker:expectedNonzero});
  }
  // The fixture is deliberately not a claimed zero. It checks that a future off-line
  // candidate would be displayed faithfully rather than silently projected onto RH.
  const synthetic={sigma:.6,t:20,highPrecisionResidual:1e-5,doubleSigmaDeviation:.1};
  CHECKS.root.discoveredRoots.push(synthetic);el('window').value='100';el('center').value='51';el('proofFocus').value='all';
  for(const coords of ['standard','centered']){el('inputCoordinates').value=coords;const a=run('proofRootTrace(false)'),b=run('proofRootTrace(true)'),i=a.y.length-1;close(Math.hypot(a.x[i],a.z[i]),.2,'Synthetic off-line point is not clamped');close(b.x[i],coords==='standard'?.6:.1,'Synthetic input position preserved');assert.equal(a.customdata[i][0],.6)}
  CHECKS.root.discoveredRoots.pop();
  el('zeros').checked=false;assert.equal(run('proofRootTrace(false)').visible,false);assert.equal(run('proofRootTrace(true)').visible,false);assert(run('proofNonzeroTrace(false)'),'Nonzero evidence does not depend on root checkbox');el('zeros').checked=true;
  for(const choice of ['all','nonzero',...CHECKS.root.discoveredRoots.map((p,i)=>String(i))]){
    el('proofFocus').value=choice;el('proofFocus').events.change();
    const t=run('proofFocusHeight()');assert.equal(el('center').disabled,t===null);assert.equal(el('window').value,t===null?'100':'5');assert.equal(context.cameraMode,t===null?'perspective':'top');
    const section=run('proofCrossSection(false)');if(t===null)assert.equal(section,null);else{assert.equal(section.x.length,51);assert(section.y.every(y=>y===t));assert.equal(section.hoverinfo,'skip');const[lo,hi]=run('interval()');assert(t>=lo&&t<=hi)}
  }
  // Switching back must restore the existing view and hide theorem-only controls.
  for(const mode of ['strip','input','surface','winding','cone']){el('viewMode').value=mode;run('updateViewLabels()');assert.equal(el('proofControls').hidden,true);assert.equal(el('proofBand').hidden,true)}
  // Regression for stale Plotly 3D axes: changed windows/cameras must rebuild the
  // scene; only a same-geometry change may reuse it. Pixels are checked separately.
  const sceneCalls=[];context.busy=false;context.ready=false;context.graph.on=()=>{};
  context.Plotly.newPlot=(target,traces,layout)=>{sceneCalls.push({method:'newPlot',layout});return Promise.resolve()};
  context.Plotly.react=(target,traces,layout)=>{if(target===context.graph)sceneCalls.push({method:'react',layout});return Promise.resolve()};
  run(renderer.slice(renderer.indexOf('async function draw(){'),renderer.indexOf("for(const id of ['plane'")));
  el('viewMode').value='proof';el('proofFocus').value='all';el('window').value='100';el('center').value='51';context.cameraMode='perspective';context.currentCamera=run('selectedCamera()');
  await run('draw()');assert.equal(sceneCalls.at(-1).method,'newPlot');assert.deepEqual(Array.from(sceneCalls.at(-1).layout.scene.yaxis.range),[1,101]);
  el('window').value='5';el('center').value='20';await run('draw()');assert.equal(sceneCalls.at(-1).method,'newPlot');assert.deepEqual(Array.from(sceneCalls.at(-1).layout.scene.yaxis.range),[17.5,22.5]);
  el('colorMode').value='gray';await run('draw()');assert.equal(sceneCalls.at(-1).method,'react');
  context.cameraMode='top';context.currentCamera=run('selectedCamera()');await run('draw()');assert.equal(sceneCalls.at(-1).method,'newPlot');assert.equal(sceneCalls.at(-1).layout.scene.zaxis.visible,false);
  assert.equal(context.busy,false);assert.equal(context.ready,true);
  assert.equal(hash(JSON.stringify(D)),originalDataHash,'No zeta samples mutated');assert.equal(hash(JSON.stringify(CHECKS)),originalChecksHash,'Root/symmetry evidence unchanged');
  receipt.passed=true;receipt.summary={cases:receipt.results.length,surfaceSamplesChecked:samples,cameraLayoutChecks:cameraChecks,independentRoots:CHECKS.root.discoveredRoots.length,syntheticOffLineMarkerPreserved:true,focusChoicesChecked:CHECKS.root.discoveredRoots.length+2,drawRequestsObserved:drawCalls,sceneRoutingChecks:sceneCalls.length,dataUnchanged:true,numericalEvidenceUnchanged:true,sourceCommit:PROOF.commit};
}catch(error){receipt.error={name:error.name,message:error.message,stack:error.stack};process.exitCode=1}finally{fs.writeFileSync(path.join(root,'proof-verification.json'),JSON.stringify(receipt,null,2)+'\n','utf8');console.log(JSON.stringify({passed:receipt.passed,...receipt.summary,error:receipt.error},null,2))}}
main().catch(error=>{console.error(error);process.exitCode=1});
