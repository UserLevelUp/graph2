<!-- recur-trace-v1
defines: graph.riemann.surface.shading
consumer: graph.riemann.surface.viewer
consumer: graph.riemann.surface.data
-->
# Surface steepness in grayscale brightness

Interpretation: z is the dependent height Im(zeta), so its slopes are dz/dsigma
and dz/dt. Their combined magnitude g=|zeta'| already drives the hue. Add a
camera-invariant grayscale brightness mask as a second visual encoding of g.
No third independent dz derivative or additional mathematical measurement is
introduced.

Mask b(g)=0.35+0.65*(2/pi)*atan(g); multiply the base RGB channels by b.
Expose combined, hue-only and grayscale-only modes. Use the transformed palette
in the legend and share dense palette stops between browser and static/video
exports. The final combined color is not promised to be perceptually monotone;
the grayscale-only mode provides an unambiguous monotone brightness comparison.

Keep the numerical producer/data unchanged. Preserve earlier acceptance records
as historical observations and record new source/output hashes in geometry-review.json.
Verify color anchors, camera invariance by construction, actual browser controls,
updated scientific images/video and the packaged native app artifact.

Completed: 256-stop shared palettes (the browser surface requires at most 256),
all three color modes, full-sheet and input-plane coverage, and matching static
exports. Hue only is the final default at the user's request; grayscale remains
available. Integration evidence is recorded in geometry-review.json.
