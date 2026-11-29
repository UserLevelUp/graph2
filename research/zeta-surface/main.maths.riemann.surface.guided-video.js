// consumer: graph.riemann.surface.output
// consumer: graph.riemann.surface.primes
// consumer: graph.riemann.video.math.audit
// publish: graph.riemann.video.app.presets
// Presets change presentation controls only. Original numerical data stay intact.
const zetaTourPresets = ['output','raw','zeros','primes','evidence'];
let zetaTourQueue = Promise.resolve();

async function applyZetaTourPreset(preset) {
  if (!zetaTourPresets.includes(preset)) return false;
  el('tourEvidence')?.close();
  el('primeDialog').close();
  await enterOutputMode();
  el('radialScale').value = preset==='raw'||preset==='zeros' ? 'raw' : 'asinh';
  el('colorMode').value = 'hue';
  el('outputSurface').checked = true;
  el('outputNeighbors').checked = preset==='zeros';
  el('full').checked = false;
  el('near').checked = false;
  el('imag').checked = false;
  el('real').checked = false;
  if (preset==='zeros') {
    el('outputFocus').value = '0';
    el('window').value = '5';
    el('center').value = String(OUT.roots[0].t);
    el('center').disabled = false;
  }
  updateViewLabels();
  await draw();
  if (preset==='primes') {
    el('primePairs').value = '29';
    el('primeScale').value = 'error';
    el('primeRange').value = 'all';
    el('primeDialog').showModal();
    await drawPrimeComparison();
  }
  if (preset==='evidence') el('tourEvidence').showModal();
  return true;
}

function requestZetaTourPreset(preset) {
  zetaTourQueue = zetaTourQueue.then(()=>applyZetaTourPreset(preset)).catch(error=>{
    el('status').textContent = 'Tour view could not open: '+error.message;
  });
  return zetaTourQueue;
}

function setupGuidedVideo() {
  const section = document.createElement('section');
  section.className = 'divider';
  section.innerHTML = '<h2>Video tour</h2><div class="hint">Reproduce the views shown in the Graph2 explainer.</div>'+
    '<p><button data-tour="output">Actual ribbon</button> <button data-tour="raw">Raw scale</button></p>'+
    '<p><button data-tour="zeros">Inspect a zero</button> <button data-tour="primes">Prime comparison</button></p>'+
    '<p><button data-tour="evidence">Evidence &amp; higher heights</button></p>';
  document.querySelector('aside').prepend(section);
  const dialog = document.createElement('dialog');
  dialog.id = 'tourEvidence';
  dialog.style.maxHeight = '90vh';
  dialog.style.overflow = 'auto';
  dialog.innerHTML = `<button id="closeTourEvidence">Close evidence</button><h2>From the picture to a checkable claim</h2>
    <p><b>Exact geometry:</b> raw output radius is |ζ|. Radial asinh compression preserves phase and zeros, while changing distances and curvature. Color uses the original |∇ Im ζ| = |ζ′|, not camera lighting or compressed-surface steepness.</p>
    <p><b>Current window:</b> σ ∈ [0,1], t ∈ [1,101]. The 29 independently refined numerical roots have maximum high-precision residual about 2.1 × 10⁻¹⁴ at the plotted binary64 inputs. These checks are not an interval-certified zero census.</p>
    <h3>What was tested beyond this window?</h3>
    <p>Twenty points: σ = 0, .25, .5, .75, 1 at t = 101, 500, 1000, 10000, compared with 50-digit mpmath references. Fixed Euler–Maclaurin cutoff N = 128 fails at greater heights. With N = 5064 at t = 10000, the maximum |ζ error| across five probes is 4.56 × 10⁻¹⁰; the maximum |ζ′ error| is 3.32 × 10⁻⁹.</p>
    <p>These are sparse probes, not a rendered high-height mesh or proof of an all-height numerical bound. Known root indices 100 and 1000 also passed neighborhood checks. Larger plots require adaptive evaluation, sampling and color-range decisions.</p>
    <h3>What the video renders</h3>
    <p>This interactive lab retains all 51 σ columns and t step .05 (default surface step .10), with rows inserted at the refined roots. The video uses a coarser mesh: t step .25, σ step .04 plus the critical-line column, and all refined root-height rows. The video is an explanation; use the lab for closer inspection.</p>
    <h3>Proof, prior work and primes</h3>
    <p>The external RH theorem supplies zero-location context; this renderer evaluates ζ independently. We have not rebuilt the Lean proof locally. The classical finite explicit formula compares zero sums with prime-power jumps; it is not an instant primality test. 3D zeta graphics and complex coloring have prior art. Our contribution is a reproducible integration.</p>
    <p><a href="guided-video-help.html" target="_blank" rel="noopener">Full guide and source links</a> · <a href="https://github.com/UserLevelUp/graph2/tree/graph/zeta-spiral-versions-20261129/research/zeta-video/math" target="_blank" rel="noopener">Reproducible math audit</a></p>`;
  document.body.append(dialog);
  el('closeTourEvidence').addEventListener('click',()=>dialog.close());
  document.querySelectorAll('[data-tour]').forEach(button=>button.addEventListener('click',()=>{
    const preset=button.dataset.tour;
    // replaceState works for both file and HTTP pages and avoids duplicate work.
    history.replaceState(null,'','#tour='+preset);
    requestZetaTourPreset(preset);
  }));
  const fromLocation = ()=>{
    const preset = new URLSearchParams(location.hash.slice(1)).get('tour') || new URLSearchParams(location.search).get('tour');
    if (zetaTourPresets.includes(preset)) return requestZetaTourPreset(preset);
    return Promise.resolve(false);
  };
  window.addEventListener('hashchange',fromLocation);
  return fromLocation();
}
