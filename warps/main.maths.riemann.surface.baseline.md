<!-- recur-trace-v1
defines: graph.riemann.surface
defines: graph.riemann.surface.viewer
defines: graph.riemann.surface.review
consumer: graph.riemann.surface.data
-->
artifact.type = warp
recur.gift = Recover the 3D imaginary-zeta visualization, numerical checks, and geometric interpretation.
goals.now = Render the user's specified surface, inspect multiple camera angles, and report exploratory geometry.
pull.first = main.maths.riemann.surface.warp-map.json; ../research/zeta-surface/README.md
verify = Numerical validation.json; application build; rendered views and interactive camera inspection.

# Imaginary-zeta surface experiment

Project: C:/src/graph2, initial HEAD eda163c, initially clean main (4 commits ahead of origin/main).
This work is independent of the older finite-polynomial publication priority gates.

Surface: (sigma, t, Im zeta(sigma+it)), sigma in [0,1], t in [1,101].
Every sample retains both components of zeta, original-coordinate gradient,
gradient magnitude, and curvature. Colors encode gradient magnitude, not height.
The z=0 plane is Im zeta=0, not by itself the complex-zero condition.
Numerically refined zeros are separately marked with residuals. No RH proof is sought.

The physical coordinates are retained in all calculations; any display stretching
is labelled. Apparent folds are camera occlusion of a smooth graph. Sectional
ridges/valleys and rapid curvature changes receive explicit numerical definitions.

Work allocation: numerical generator and validation; independent mathematical
review; native app entry; coordinator rendering, UI inspection and integration.
Workers use disjoint files. Recur Watch observes main.maths.riemann.surface.**
artifacts; it does not execute workers or prove gate acceptance.

Next: inspect the generated dataset and renderer, bind actual numerical and visual
evidence, then record completion without modifying the legacy RH research gates.
