<!-- recur-trace-v1
defines: graph.riemann.surface.proof
defines: graph.riemann.surface.proof.review
consumer: graph.riemann.surface.strip
consumer: graph.riemann.surface.rootchecks
consumer: graph.riemann.surface.symmetry
consumer: graph.riemann.surface.viewer
consumer: graph.riemann.surface.review
-->
# Sourced RH theorem mode for the colored spiral

Completed scoped follow-up in C:/src/graph2 on 2026-11-29. The user accepted
the recently released Alpöge/Claude development as the working source and
requested a dedicated mode for t=1..101, preserving the multicolored spiral.

The source record pins community commit 450fa6a77a3526f227605c83aec24c1e6aa58de7.
The November 21 Lean FRO / Mathlib certification concerns the original proof;
this work inspected the later condensed source and did not build or independently
certify its Lean proof object. The proof notes explain why the source's eventual
prime-remainder bounds cannot be substituted for this imaginary-height interval.

Applied consequence: zeta(s)=0 implies sigma=1/2, hence X=Z=0 in our chosen
input embedding. The coordinate identity is radius=(t/10)*abs(sigma-1/2).
The converse is false. The entire colored strip remains present, and colors
remain the original abs(zeta-prime) samples. No prime labels or new gradient
bounds are inferred from the theorem.

The new button and mode show independent full-strip refinement results using
their actual sigma values, a 29-root focus selector, and an amber nonzero axis
point. Standard input coordinates retain sigma=1/2. Source and scope are available
in a dedicated dialog. Existing geometries and movies remain available. The
theorem mode uses manual camera orbit; its video button is disabled because the
existing movie lacks theorem annotations.

Browser testing found stale 3D axis ranges after changing the height window.
The renderer now recreates the WebGL scene when geometry, window, or camera
changes, and serializes pending redraws. Color-only changes retain the scene.
The corrected nonzero comparison window, first-root focus, source dialog and
user-selected fifth-root perspective were observed. The saved screenshot retains
the user's selected view. No local numerical arrays or prior movies were changed.

Evidence: research/zeta-surface/proof-verification.json (36 data/coordinate cases,
144 camera checks and four scene-routing checks); curve-verification.json
(72 existing cases); proof-review.json (hashes, browser observations and native
package equality). Release build passed with six existing CS0414 unused-field
warnings in unchanged WinForms code. The native launcher was not clicked.

Historical geometry-review.json and initial Warp acceptance remain historical.
This capsule records completion of this scoped addition, not a new formal gate
acceptance, a local Lean verification, or a certified numerical root count.
