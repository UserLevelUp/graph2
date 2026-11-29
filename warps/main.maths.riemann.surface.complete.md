<!-- recur-trace-v1
defines: graph.riemann.surface.data
consumer: graph.riemann.surface
consumer: graph.riemann.surface.viewer
consumer: graph.riemann.surface.review
-->
artifact.type = warp
recur.gift = Reopen the checked imaginary-zeta 3D lab and reproduce the numerical geometry.
goals.now = Completed exploratory visualization; consult analysis before interpreting colors or crossings.
pull.first = ../research/zeta-surface/README.md; ../research/zeta-surface/main.maths.riemann.surface.analysis.md
pull.then = ../research/zeta-surface/validation.json; ../research/zeta-surface/render-manifest.json
verify = Numerical validation pass; Release build; browser controls, manual orbit, full mesh and embedded video verified.

# Imaginary-zeta surface: completed experiment

Scope: C:/src/graph2, based on eda163c on main. The original finite-polynomial
research Warp remains separate; none of its outstanding gates were accepted.

Surface: (sigma,t,Im zeta), sigma 0..1, t 1..101. All 102,051 evaluated points
retain complex zeta, analytic derivatives, gradient magnitude and local
Gaussian/mean curvature. Curvature-change estimates use coordinate-aware finite
differences. Continuous color is |zeta'|. Display stretching is explicit.

Outputs: offline WebGL HTML; front, side, top, perspective and detail images;
12-second MP4; NPZ/JSON numerical data; reproducible producer and renderer;
analysis and numerical validation. Windows Graph2 adds a lab button and
--zeta-surface-lab entry, with HTML copied to build output.

Observed features: corrugated saddle sheet; 29 located zeta-zero markers;
five stationary height saddles (zeta' approximately zero, zeta nonzero);
sectional ridges/valleys; distinct curvature-change patches. Plane crossings
are not sufficient for complex zeros. Apparent folds do not establish actual
self-intersection. This experiment does not claim mathematical novelty or RH proof.

Independent workers reviewed the geometry, produced and validated the data,
and integrated the native entry. Coordinator inspected rendered media and
browser behavior. Recur Watch observed matching file events, not worker
execution or mathematical acceptance.

During QA, per-frame Plotly reconstruction crashed the embedded browser.
That timer was removed. Automated rotation now plays the embedded MP4;
manual GPU orbit, full-resolution mesh, camera presets and overlays remain
interactive and were verified after the change. No pending animation timer.

The baseline preserves the initial contract. Current evidence is in
../research/zeta-surface/integration-review.json. Trace occurrence and
declared Warp acceptance are bookkeeping, not a certified zero-count proof.
