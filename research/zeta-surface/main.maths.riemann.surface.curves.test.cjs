/** Read-only mathematical checks for the trace builder, followed by a JSON receipt.
 * Run: node research/zeta-surface/main.maths.riemann.surface.curves.test.cjs
 * consumer: graph.riemann.surface.winding
 * consumer: graph.riemann.surface.cone
 * consumer: graph.riemann.surface.strip
 * consumer: graph.riemann.surface.data
 * publish: graph.riemann.surface.review
 * This is a Node VM check, not a WebGL rendering or numerical-zeta certification.
 */
'use strict';
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = __dirname;
const files = {
  curveSource: 'main.maths.riemann.surface.curves.js',
  stripSource: 'main.maths.riemann.surface.strip.js',
  sourceData: 'surface-data.json',
  rendererSource: 'main.maths.riemann.surface.render.py',
  testSource: path.basename(__filename),
};
const sha256 = value => crypto.createHash('sha256').update(value).digest('hex');
const receipt = {
  traceId: 'graph.riemann.surface.review',
  check: 'curve-and-full-strip-coordinate-invariants',
  verifiedAtUtc: new Date().toISOString(),
  nodeVersion: process.version,
  passed: false,
  inputs: Object.fromEntries(Object.entries(files).map(([key, name]) => [key, {
    path: name, sha256: sha256(fs.readFileSync(path.join(root, name))),
  }])),
  scope: [
    'Production curve trace builder and camera/label functions executed in a Node VM.',
    'Geometry, node order, colors, zero markers, windows and camera configuration checked against source data.',
    'Production grayscale formula extracted from the renderer; palette identity checked with distinct test palettes.',
    'Full input-strip surface and flat input-plane samples checked for identical data, inverse mapping and literal half-lines.',
    'Standard input coordinates checked separately: critical line and zero markers at sigma=0.5, edges at 0 and 1.',
  ],
  limitations: [
    'No browser, WebGL, actual pixel colors, fonts, CSS visibility or media playback checked.',
    'Does not regenerate zeta values, validate the numerical producer, or prove exhaustive zero counts.',
    'Actual shared palette RGB values and interpolation are covered by separate shading checks.',
  ],
  results: [],
};

function close(actual, expected, message, tolerance = 1e-13) {
  assert(Number.isFinite(actual) && Number.isFinite(expected), `${message}: non-finite`);
  assert(Math.abs(actual - expected) <= tolerance,
    `${message}: ${actual} differs from ${expected}`);
}

async function main() {
try {
  const data = JSON.parse(fs.readFileSync(path.join(root, files.sourceData), 'utf8'));
  const col = data.sigma.indexOf(0.5);
  assert(col >= 0, 'Critical-line samples must be present');
  const expectedNodes = data.t.map((t, i) => ({
    t, re: data.re[i][col], im: data.im[i][col], g: data.gradient[i][col],
  })).concat(data.zeros.map(p => ({t: p.t, re: p.re, im: p.im, g: p.gradient})))
    .sort((a, b) => a.t - b.t);
  const globalMax = data.gradient.reduce((max, row) =>
    row.reduce((value, g) => Math.max(value, g), max), 0);
  const elements = {};
  const el = id => elements[id] ??= {
    value: '', checked: true, textContent: '', innerHTML: '', hidden: false, style: {},
  };
  el('inputCoordinates').value = 'centered';
  const surfaceElements = [{hidden: false}, {hidden: false}];
  const coneElements = [{hidden: false}];
  const cameraNames = ['perspective', 'front', 'side', 'top'];
  const cameraButtons = cameraNames.map(name => ({dataset: {camera: name}, textContent: ''}));
  const palettes = {
    combined: [[0, '#010203'], [1, '#f0f1f2']],
    hue: [[0, '#102030'], [1, '#a0b0c0']],
    gray: [[0, '#202020'], [1, '#eeeeee']],
  };
  let bounds = [1, 101];
  let inputPlaneCall;
  const context = {
    D: data, el, Math, structuredClone,
    document: {querySelectorAll: selector => ({
      '[data-camera]': cameraButtons,
      '.surfaceOnly': surfaceElements,
      '.coneOnly': coneElements,
    }[selector] ?? [])},
    graph: {clientWidth: 900},
    Plotly: {react: (target, traces, layout, config) => {
      inputPlaneCall = {target, traces, layout, config};
      return Promise.resolve();
    }},
    cameraMode: 'perspective', currentCamera: {},
    cameras: Object.fromEntries(cameraNames.map(name => [name, {eye: {x: 1, y: 1, z: 1}}])),
    videos: {surface: 'test-surface', winding: 'test-winding', cone: 'test-cone', strip: 'test-strip'},
    scales: palettes, gmax: globalMax, interval: () => bounds,
  };
  vm.createContext(context);
  const renderer = fs.readFileSync(path.join(root, files.rendererSource), 'utf8');
  const sourceSelectedOption = id => {
    const select = renderer.match(new RegExp(`<select id="${id}">([\\s\\S]*?)<\\/select>`))?.[1];
    assert(select, `Select ${id} exists in the HTML source`);
    const options = Array.from(select.matchAll(/<option\b([^>]*)>/g), m => m[1]);
    const selected = options.find(option => /\bselected\b/.test(option)) ?? options[0];
    return selected.match(/\bvalue="([^"]*)"/)?.[1];
  };
  assert.equal(sourceSelectedOption('inputCoordinates'), 'standard', 'Standard input is the HTML default');
  assert.equal(sourceSelectedOption('colorMode'), 'hue', 'Full hue is the HTML default');
  for (const id of ['imag', 'real']) {
    const tag = renderer.match(new RegExp(`<input\\b[^>]*\\bid="${id}"[^>]*>`))?.[0];
    assert(tag && !/\bchecked\b/.test(tag), 'Zero contour overlays are off by default');
  }
  receipt.sourceDefaults = {inputCoordinates: 'standard', colorMode: 'hue', zeroContours: false};
  const brightnessDeclaration = renderer.match(/^const slopeBrightness=.*;$/m)?.[0];
  assert(brightnessDeclaration, 'Production grayscale formula must be available');
  vm.runInContext(brightnessDeclaration, context);
  vm.runInContext(fs.readFileSync(path.join(root, files.curveSource), 'utf8'), context);
  vm.runInContext(fs.readFileSync(path.join(root, files.stripSource), 'utf8'), context);
  const run = code => vm.runInContext(code, context);
  close(run('slopeBrightness(0)'), 0.35, 'Brightness floor');
  close(run('slopeBrightness(1)'), 0.675, 'Brightness at unit slope');

  let cameraChecks = 0;
  for (const mode of ['cone', 'winding']) {
    for (const color of ['combined', 'hue', 'gray']) {
      for (const range of [[1, 101], [12, 28], [96, 101]]) {
        bounds = range;
        el('viewMode').value = mode;
        el('colorMode').value = color;
        run('updateViewLabels()');
        assert(surfaceElements.every(e => e.hidden), 'Surface overlays hidden in curve modes');
        assert(coneElements.every(e => e.hidden === (mode !== 'cone')), 'Cone guide visibility');
        const traces = run('curveTraces()');
        const curve = traces.find(t => t.name === (mode === 'cone' ?
          'Prescribed cone / zeta color' : 'Actual zeta output'));
        const markers = traces.find(t => t.name === 'Zeta-zero parameters');
        const axis = traces.find(t => t.name === 'Central axis');
        const nodes = expectedNodes.filter(p => p.t >= range[0] && p.t <= range[1]);
        const zeros = data.zeros.filter(p => p.t >= range[0] && p.t <= range[1]);
        for (const key of ['x', 'y', 'z', 'customdata']) assert.equal(curve[key].length, nodes.length);
        assert.equal(curve.line.color.length, nodes.length);
        assert.equal(markers.y.length, zeros.length);
        assert.strictEqual(curve.line.colorscale, palettes[color]);
        close(curve.line.cmin, 0, 'Color range lower bound');
        close(curve.line.cmax, globalMax, 'Fixed global color range');
        let radiusMaxError = 0;
        for (let i = 0; i < nodes.length; i++) {
          const node = nodes[i];
          close(curve.y[i], node.t, 'Parameter equals vertical coordinate');
          if (i) assert(curve.y[i] > curve.y[i - 1], 'Strictly increasing height');
          const radius = Math.hypot(curve.x[i] - 0.5, curve.z[i]);
          const expectedRadius = mode === 'cone' ? 0.05 * (node.t - 1) : Math.hypot(node.re, node.im);
          close(radius, expectedRadius, 'Radius identity');
          radiusMaxError = Math.max(radiusMaxError, Math.abs(radius - expectedRadius));
          if (mode === 'cone') {
            const angle = 2 * Math.PI * (node.t - 1) / 10;
            close(curve.x[i], 0.5 + expectedRadius * Math.cos(angle), 'Cone x coordinate');
            close(curve.z[i], expectedRadius * Math.sin(angle), 'Cone z coordinate');
          } else {
            close(curve.x[i], 0.5 + node.re, 'Actual zeta real coordinate');
            close(curve.z[i], node.im, 'Actual zeta imaginary coordinate');
          }
          close(curve.line.color[i], node.g, 'Color uses source derivative magnitude');
          close(curve.customdata[i][0], node.re, 'Hover real output');
          close(curve.customdata[i][1], node.im, 'Hover imaginary output');
          close(curve.customdata[i][2], Math.hypot(node.re, node.im), 'Hover output magnitude');
          close(curve.customdata[i][3], node.g, 'Hover derivative magnitude');
          close(curve.customdata[i][4], 0.35 + 0.65 * (2 / Math.PI) * Math.atan(node.g), 'Grayscale mask');
        }
        for (let i = 0; i < zeros.length; i++) {
          close(markers.y[i], zeros[i].t, 'Zero parameter unchanged');
          const radius = Math.hypot(markers.x[i] - 0.5, markers.z[i]);
          close(radius, mode === 'cone' ? 0.05 * (zeros[i].t - 1) : 0, 'Zero marker placement');
          if (mode === 'cone') assert(radius > 0, 'Cone zero marker remains away from axis');
          close(markers.customdata[i][1], zeros[i].residual, 'Zero residual displayed unchanged');
        }
        assert.equal(axis.x[0], 0.5); assert.equal(axis.x[1], 0.5);
        assert.equal(axis.z[0], 0); assert.equal(axis.z[1], 0);
        for (const camera of cameraNames) {
          context.cameraMode = camera;
          context.currentCamera = run('selectedCamera()');
          for (const width of [420, 750, 1200]) {
            context.graph.clientWidth = width;
            const layout = run('curveLayout()');
            assert.equal(layout.scene.yaxis.range[0], range[0]);
            assert.equal(layout.scene.yaxis.range[1], range[1]);
            assert.equal(layout.scene.xaxis.visible, camera !== 'side');
            assert.equal(layout.scene.yaxis.visible, camera !== 'front');
            assert.equal(layout.scene.zaxis.visible, camera !== 'top');
            assert.equal(layout.scene.camera.projection.type,
              camera === 'perspective' ? 'perspective' : 'orthographic');
            assert.equal(layout.scene.camera.up[camera === 'front' ? 'z' : 'y'], 1);
            assert(Object.values(layout.scene.aspectratio).every(v => Number.isFinite(v) && v > 0));
            cameraChecks++;
          }
          const again = run('curveTraces()')[0];
          assert.deepEqual(Array.from(again.line.color), Array.from(curve.line.color), 'Camera-invariant color data');
        }
        receipt.results.push({mode, color, range, nodes: nodes.length, zeros: zeros.length, radiusMaxError});
      }
    }
  }
  const curveCases = receipt.results.length;
  const stripResults = [];
  let stripCameraChecks = 0;
  let totalStripSamples = 0;
  let contourVerticesChecked = 0;
  let inverseMaxError = 0;
  for (const color of ['combined', 'hue', 'gray']) {
    for (const range of [[1, 101], [12, 28], [96, 101]]) {
      for (const full of [false, true]) {
        bounds = range;
        el('viewMode').value = 'strip';
        el('colorMode').value = color;
        el('full').checked = full;
        run('updateStripLabels()');
        const rows = data.t.map((t, i) => i).filter(i =>
          data.t[i] >= range[0] && data.t[i] <= range[1] && i % (full ? 1 : 2) === 0);
        assert.deepEqual(Array.from(run('displayRows()')), rows, 'Full-width display row selection');
        const traces = run('stripTraces()');
        const sheet = traces.find(t => t.name === 'Full input strip');
        assert(sheet, 'Filled sheet must be present');
        assert.equal(sheet.type, 'surface');
        assert.equal(sheet.x.length, rows.length);
        assert.strictEqual(sheet.colorscale, palettes[color]);
        close(sheet.cmin, 0, 'Strip color minimum');
        close(sheet.cmax, globalMax, 'Strip global color maximum');
        await run('drawInputPlane()');
        assert.strictEqual(inputPlaneCall.target, el('inputPlot'));
        const heatmap = inputPlaneCall.traces[0];
        assert.equal(heatmap.type, 'heatmap');
        assert.equal(heatmap.z.length, rows.length);
        assert.equal(heatmap.x.length, data.sigma.length);
        assert.strictEqual(heatmap.colorscale, sheet.colorscale, 'Both panels share palette');
        close(heatmap.zmin, sheet.cmin, 'Both panels share color minimum');
        close(heatmap.zmax, sheet.cmax, 'Both panels share color maximum');
        for (let i = 0; i < rows.length; i++) {
          const row = rows[i], t = data.t[row], radius = t / 20;
          const angle = 2 * Math.PI * (t - 1) / 10;
          for (const key of ['x', 'y', 'z', 'surfacecolor', 'customdata']) {
            assert.equal(sheet[key][i].length, data.sigma.length, `${key}: every sigma column retained`);
          }
          assert.equal(heatmap.z[i].length, data.sigma.length);
          assert.equal(heatmap.customdata[i].length, data.sigma.length);
          close(heatmap.y[i], t, 'Input-plane parameter');
          for (let j = 0; j < data.sigma.length; j++) {
            const sigma = data.sigma[j], u = sigma - 0.5;
            const x = sheet.x[i][j], y = sheet.y[i][j], z = sheet.z[i][j];
            const expectedSignedRadius = 2 * radius * u;
            close(x, expectedSignedRadius * Math.cos(angle), 'Strip X coordinate');
            close(y, t, 'Strip vertical parameter');
            close(z, expectedSignedRadius * Math.sin(angle), 'Strip Z coordinate');
            const recoveredSigma = 0.5 + (x * Math.cos(angle) + z * Math.sin(angle)) / (2 * radius);
            close(recoveredSigma, sigma, 'Reversible sigma mapping');
            inverseMaxError = Math.max(inverseMaxError, Math.abs(recoveredSigma - sigma));
            const mirror = data.sigma.length - 1 - j;
            close(sheet.x[i][mirror], -x, 'Opposite sigma has opposite X');
            close(sheet.z[i][mirror], -z, 'Opposite sigma has opposite Z');
            close(sheet.y[i][mirror], y, 'Reflection retains parameter height');
            close(sheet.surfacecolor[i][j], data.gradient[row][j], 'Strip color preserves each input sample');
            close(heatmap.z[i][j], data.gradient[row][j], 'Input-plane color preserves each input sample');
            close(heatmap.x[j], u, 'Literal centered input coordinate');
            const sc = sheet.customdata[i][j], hc = heatmap.customdata[i][j];
            close(sc[0], sigma, 'Strip hover sigma'); close(sc[1], u, 'Strip hover centered input');
            close(sc[2], data.re[row][j], 'Strip hover real output');
            close(sc[3], data.im[row][j], 'Strip hover imaginary output');
            close(hc[0], sigma, 'Input-plane hover sigma');
            close(hc[1], data.re[row][j], 'Input-plane hover real output');
            close(hc[2], data.im[row][j], 'Input-plane hover imaginary output');
            close(sc[5], hc[3], 'Both panels share brightness mask');
            const jacobianArea = 2 * radius * Math.sqrt(1 + (expectedSignedRadius * 2 * Math.PI / 10) ** 2);
            assert(jacobianArea > 0, 'Input-strip embedding remains regular');
            totalStripSamples++;
          }
        }
        // Being on the critical axis does not imply a zero of the complex function.
        const nonzeroRow = rows.find(i => Math.hypot(data.re[i][col], data.im[i][col]) > 0.1);
        assert.notEqual(nonzeroRow, undefined, 'A nonzero critical-line counterexample is present');
        const center = run(`stripPosition(0.5,${data.t[nonzeroRow]})`);
        close(center[0], 0, 'Nonzero value also occupies the central X axis coordinate');
        close(center[2], 0, 'Nonzero value also occupies the central Z axis coordinate');
        const markers = traces.find(t => t.type === 'scatter3d' && t.mode === 'markers' && t.customdata?.[0]?.length === 2 && t.hovertemplate.includes('Refined'));
        const zeros = data.zeros.filter(p => p.t >= range[0] && p.t <= range[1]);
        assert(markers); assert.equal(markers.x.length, zeros.length);
        zeros.forEach((zero, i) => {
          close(markers.x[i], 0, 'Known critical zero X');
          close(markers.z[i], 0, 'Known critical zero Z');
          close(markers.y[i], zero.t, 'Known critical zero parameter');
        });
        for (const [sigma, sign] of [[0, -1], [1, 1]]) {
          const edge = traces.find(t => t.name === `u = ${sigma - 0.5}`);
          assert(edge); assert.equal(edge.x.length, rows.length);
          rows.forEach((row, i) => close(Math.hypot(edge.x[i], edge.z[i]), data.t[row] / 20, 'Outer edge radius'));
          const shape = inputPlaneCall.layout.shapes.find(s => s.x0 === sign * 0.5);
          assert(shape, 'Literal negative and positive half-lines are present');
          close(shape.x1, sign * 0.5, 'Literal half-line remains vertical');
          close(shape.y0, range[0], 'Half-line lower endpoint');
          close(shape.y1, range[1], 'Half-line upper endpoint');
        }
        const flatAxis = inputPlaneCall.layout.shapes.find(s => s.x0 === 0);
        assert(flatAxis && flatAxis.x1 === 0, 'Input-plane critical line is at centered input zero');
        for (const kind of ['imaginary-zero', 'real-zero']) {
          const mapped = run(`stripContour('${kind}','#fff',${range[0]},${range[1]},false)`);
          const flat = run(`stripContour('${kind}','#fff',${range[0]},${range[1]},true)`);
          let k = 0;
          for (const contour of data.contours.filter(c => c.kind === kind)) {
            for (const p of contour.points) {
              if (p[1] >= range[0] && p[1] <= range[1]) {
                const angle = 2 * Math.PI * (p[1] - 1) / 10, radius = (p[1] / 10) * (p[0] - 0.5);
                close(mapped.x[k], radius * Math.cos(angle), 'Contour preserves source sigma in X');
                close(mapped.z[k], radius * Math.sin(angle), 'Contour preserves source sigma in Z');
                close(mapped.y[k], p[1], 'Contour preserves source t');
                close(flat.x[k], p[0] - 0.5, 'Flat contour centered input');
                close(flat.y[k], p[1], 'Flat contour parameter');
                contourVerticesChecked++;
              } else {
                assert.equal(mapped.x[k], null); assert.equal(flat.x[k], null);
              }
              k++;
            }
            assert.equal(mapped.x[k], null); assert.equal(flat.x[k], null); k++;
          }
          assert.equal(mapped.x.length, k); assert.equal(flat.x.length, k);
        }
        for (const camera of cameraNames) {
          context.cameraMode = camera; context.currentCamera = run('selectedCamera()');
          for (const width of [420, 750, 1200]) {
            context.graph.clientWidth = width;
            const layout = run('stripLayout()');
            close(layout.scene.yaxis.range[0], range[0], 'Strip camera lower height');
            close(layout.scene.yaxis.range[1], range[1], 'Strip camera upper height');
            assert.equal(layout.scene.xaxis.visible, camera !== 'side');
            assert.equal(layout.scene.yaxis.visible, camera !== 'front');
            assert.equal(layout.scene.zaxis.visible, camera !== 'top');
            assert(Object.values(layout.scene.aspectratio).every(v => Number.isFinite(v) && v > 0));
            stripCameraChecks++;
          }
        }
        stripResults.push({color, range, fullMesh: full, rows: rows.length, columns: data.sigma.length,
          samples: rows.length * data.sigma.length, zeros: zeros.length,
          axisNonzeroExample: {t: data.t[nonzeroRow], absZeta: Math.hypot(data.re[nonzeroRow][col], data.im[nonzeroRow][col])}});
      }
    }
  }
  // X=0 alone occurs away from the critical line when the strip turns edge-on.
  const edgeOn = run('stripPosition(0,3.5)');
  close(edgeOn[0], 0, 'Geometric X=0 can occur at sigma=0');
  assert(Math.abs(edgeOn[2]) > 0.1, 'This X=0 example is away from the central axis');
  receipt.stripResults = stripResults;
  const standardInputResults = [];
  let standardInputSamples = 0;
  for (const view of ['strip', 'input']) {
    for (const color of ['combined', 'hue', 'gray']) {
      for (const range of [[1, 101], [12, 28], [96, 101]]) {
        for (const full of [false, true]) {
          bounds = range;
          el('viewMode').value = view;
          el('colorMode').value = color;
          el('inputCoordinates').value = 'standard';
          el('full').checked = full;
          el('imag').checked = false;
          el('real').checked = false;
          el('zeros').checked = true;
          run('updateViewLabels()');
          assert.equal(context.graph.hidden, view === 'input', 'Input-only mode hides the 3D plot');
          if (view === 'input') assert.equal(el('playRotation').disabled, true, 'Input-only mode has no 3D video');
          close(run('inputOffset()'), 0, 'Standard coordinates have no centering offset');
          await run('drawInputPlane()');
          const standardCall = inputPlaneCall;
          const heatmap = standardCall.traces[0];
          const rows = data.t.map((t, i) => i).filter(i =>
            data.t[i] >= range[0] && data.t[i] <= range[1] && i % (full ? 1 : 2) === 0);
          const zeros = data.zeros.filter(p => p.t >= range[0] && p.t <= range[1]);
          assert.equal(heatmap.x.length, data.sigma.length);
          assert.equal(heatmap.z.length, rows.length);
          assert.strictEqual(heatmap.colorscale, palettes[color]);
          assert.equal(heatmap.showscale, view === 'input');
          close(heatmap.x[0], 0, 'Standard heatmap begins at sigma=0');
          close(heatmap.x.at(-1), 1, 'Standard heatmap ends at sigma=1');
          close(heatmap.x[col], .5, 'Critical column at sigma=0.5');
          assert(standardCall.layout.xaxis.range[0] <= 0 && standardCall.layout.xaxis.range[1] >= 1);
          assert.equal(standardCall.traces.filter(trace => trace.mode === 'lines').length, 0,
            'Unchecked zero contours add no white or mint line traces');
          for (const position of [0, .5, 1]) {
            const line = standardCall.layout.shapes.find(shape => shape.x0 === position);
            assert(line, 'Standard edge and critical lines are explicit');
            close(line.x1, position, 'Standard reference line is vertical');
            close(line.y0, range[0], 'Standard line lower parameter');
            close(line.y1, range[1], 'Standard line upper parameter');
          }
          const markers = standardCall.traces.find(trace => trace.mode === 'markers');
          assert(markers); assert.equal(markers.x.length, zeros.length);
          zeros.forEach((zero, i) => {
            close(markers.x[i], zero.sigma, 'Standard zero marker retains input sigma');
            close(markers.x[i], .5, 'Known critical-line zero shown at one half');
            close(markers.y[i], zero.t, 'Standard zero marker retains height');
          });
          for (let i = 0; i < rows.length; i++) {
            assert.equal(heatmap.z[i].length, data.sigma.length);
            for (let j = 0; j < data.sigma.length; j++) {
              close(heatmap.x[j], data.sigma[j], 'Standard horizontal input is sigma');
              close(heatmap.y[i], data.t[rows[i]], 'Standard vertical input is t');
              close(heatmap.z[i][j], data.gradient[rows[i]][j], 'All original color samples preserved');
              close(heatmap.customdata[i][j][0], data.sigma[j], 'Hover sigma retained');
              close(heatmap.customdata[i][j][1], data.re[rows[i]][j], 'Hover real value retained');
              close(heatmap.customdata[i][j][2], data.im[rows[i]][j], 'Hover imaginary value retained');
              standardInputSamples++;
            }
          }
          // Centering changes input coordinates only; colors, values and heights remain identical.
          el('inputCoordinates').value = 'centered';
          await run('drawInputPlane()');
          const centered = inputPlaneCall.traces[0];
          assert.equal(centered.z.length, heatmap.z.length);
          centered.x.forEach((x, j) => close(x + .5, heatmap.x[j], 'Centering translation'));
          for (let i = 0; i < rows.length; i++) {
            assert.deepEqual(Array.from(centered.z[i]), Array.from(heatmap.z[i]), 'Centering preserves all color values');
          }
          const centeredMarkers = inputPlaneCall.traces.find(trace => trace.mode === 'markers');
          centeredMarkers.x.forEach(x => close(x, 0, 'Centered critical-line markers at zero'));
          el('inputCoordinates').value = 'standard';
          for (const kind of ['imaginary-zero', 'real-zero']) {
            const contour = run(`stripContour('${kind}','#fff',${range[0]},${range[1]},true)`);
            let k = 0;
            for (const sourceContour of data.contours.filter(c => c.kind === kind)) {
              for (const p of sourceContour.points) {
                if (p[1] >= range[0] && p[1] <= range[1]) {
                  close(contour.x[k], p[0], 'Standard contour retains original sigma');
                  close(contour.y[k], p[1], 'Standard contour retains original t');
                } else assert.equal(contour.x[k], null);
                k++;
              }
              assert.equal(contour.x[k], null); k++;
            }
            assert.equal(contour.x.length, k);
          }
          standardInputResults.push({view, color, range, fullMesh: full, rows: rows.length,
            columns: data.sigma.length, samples: rows.length * data.sigma.length,
            zeroMarkers: zeros.length, criticalLineCoordinate: .5, standardEdges: [0, 1]});
        }
      }
    }
  }
  receipt.standardInputResults = standardInputResults;
  receipt.passed = true;
  receipt.summary = {
    curveCases,
    stripCases: stripResults.length,
    standardInputCases: standardInputResults.length,
    cases: curveCases + stripResults.length + standardInputResults.length,
    cameraLayoutChecks: cameraChecks,
    stripCameraLayoutChecks: stripCameraChecks,
    fullRangeNodes: expectedNodes.length,
    fullRangeZeroMarkers: data.zeros.length,
    maxRadiusError: Math.max(...receipt.results.map(r => r.radiusMaxError)),
    colorRange: [0, globalMax],
    totalStripSamplesChecked: totalStripSamples,
    totalStandardInputSamplesChecked: standardInputSamples,
    contourVerticesChecked,
    inverseMaxError,
  };
} catch (error) {
  receipt.error = {name: error.name, message: error.message, stack: error.stack};
  process.exitCode = 1;
} finally {
  fs.writeFileSync(path.join(root, 'curve-verification.json'), JSON.stringify(receipt, null, 2) + '\n', 'utf8');
  console.log(JSON.stringify({passed: receipt.passed, ...receipt.summary, error: receipt.error}, null, 2));
}
}
main().catch(error => { console.error(error); process.exitCode = 1; });
