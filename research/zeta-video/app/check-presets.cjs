// consumer: graph.riemann.video.app.presets
// publish: graph.riemann.video.app.verification
// Contract-level preset check; actual browser/WebGL verification is separate.
const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../../..');
const source=fs.readFileSync(path.join(root,'research/zeta-surface/main.maths.riemann.surface.guided-video.js'),'utf8');
const controls={};
const el=id=>controls[id]??=( {value:'',checked:false,disabled:false,open:false,close(){this.open=false},showModal(){this.open=true}} );
let active=0,maxActive=0,draws=0,primeDraws=0;
const data={roots:[{t:14.134725141734693}],sentinel:{unchanged:true}},before=JSON.stringify(data);
const context={OUT:data,el,Promise,console,URLSearchParams,
  async enterOutputMode(){el('viewMode').value='output';el('outputFocus').value='all';el('window').value='100';el('center').value='51';el('center').disabled=true;},
  updateViewLabels(){},async draw(){active++;maxActive=Math.max(maxActive,active);await new Promise(setImmediate);draws++;active--;},
  async drawPrimeComparison(){primeDraws++;}
};
vm.createContext(context);vm.runInContext(source,context);
(async()=>{
  assert.equal(await context.applyZetaTourPreset('unknown'),false);
  assert.equal(draws,0);
  await context.applyZetaTourPreset('zeros');
  assert.equal(el('viewMode').value,'output');assert.equal(el('outputFocus').value,'0');
  assert.equal(el('window').value,'5');assert.equal(el('radialScale').value,'raw');
  assert.equal(el('outputNeighbors').checked,true);assert.equal(el('center').value,String(data.roots[0].t));
  await context.applyZetaTourPreset('primes');assert.equal(el('primeDialog').open,true);
  assert.equal(el('primePairs').value,'29');assert.equal(el('primeScale').value,'error');assert.equal(primeDraws,1);
  await context.applyZetaTourPreset('evidence');assert.equal(el('tourEvidence').open,true);assert.equal(el('primeDialog').open,false);
  await Promise.all(['raw','zeros','output'].map(p=>context.requestZetaTourPreset(p)));
  assert.equal(maxActive,1);assert.equal(el('viewMode').value,'output');assert.equal(el('window').value,'100');
  assert.equal(el('radialScale').value,'asinh');assert.equal(el('outputNeighbors').checked,false);assert.equal(el('colorMode').value,'hue');
  assert.equal(JSON.stringify(data),before);
  const html=fs.readFileSync(path.join(root,'research/zeta-surface/zeta-surface.html'),'utf8');
  assert.ok(html.includes('function setupGuidedVideo()'));assert.ok(html.includes('draw().then(setupGuidedVideo)'));
  assert.ok(!html.includes('__GUIDED_VIDEO_SCRIPT__'));
  const result={traceId:'graph.riemann.video.app.verification',passed:true,presets:5,unknownRejected:true,serializedDraws:true,dataUnchanged:true,generatedHtmlIntegrated:true,scope:'Contract-level JS state transitions; actual browser/WebGL and native dialog QA are separate.'};
  fs.writeFileSync(path.join(__dirname,'preset-checks.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
})().catch(error=>{console.error(error);process.exitCode=1});
