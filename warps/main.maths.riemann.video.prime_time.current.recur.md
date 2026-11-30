<!-- recur-trace-v1
defines: graph.riemann.video.prime_time
consumer: graph.riemann.surface.outputdata
publish: graph.riemann.video.prime_time.data
publish: graph.riemann.video.prime_time.validation.math
-->
# Prime-time visualization short

User request: graph a modified prime t in conjunction with primes from 1 to 101,
explore the result, and add it to a video short. Coordinate through this single
Recur Warp; leave accepted Edition 1 and Edition 2 media and receipts intact.

Compare unchanged zeta values under original height t and a piecewise linear
prime-rank coordinate q(1)=0, q(p_k)=k. Show actual prime-height samples separately.
There are 26 primes and 29 previously evaluated zeros in the window. Also show
the explicit artificial alignment h(gamma_k)=p_k for the first 26 zeros, restricted
to [gamma_1,gamma_26]. Its prime/zero correspondence is constructed by definition.
The remaining three zeros are unpaired, not omitted from the original experiment.

Use fixed original derivative colors and radial asinh compression. Only change
height coordinates. Label the resulting slope changes as coordinate dependent.
Check with independent Julia SpecialFunctions evaluations and mapping invariants.
Produce a portrait short, captions, evidence, and reproducible source under
research/zeta-prime-time-short. Publication is outside this new short's scope.

## Observed completion

Created `research/zeta-prime-time-short/release/graph2-zeta-prime-time-short.mp4`:
73.8333 seconds, 1080x1920, 24 fps, 1772 frames. Final full decode and five encoded
frame comparisons passed. Narration and quiet pause-only cues measure -16.23 LUFS
and -1.43 dBTP. English captions and an upload description are provided locally.
SHA-256: `61a7b9bbb4f0c63952453c4b817e167de5b49864da0a5c3b72bdc0c07dbc0c8a`.

Math evidence: `research/zeta-prime-time-short/julia-validation.json`.
Media evidence: `research/zeta-prime-time-short/release/validation.json`.
Julia independently checked all 101 integer samples (maximum discrepancy
4.10e-14), the 29 supplied numerical zero residuals, and the height mappings.
The closest prime-height sample is 53 (magnitude 0.0722183); the closest integer
sample is composite 48 (0.00809541). No new prime detector or RH result is claimed.

Initial exports failed inside Pillow's polygon rasterizer and were rejected by
the frame-count check. Passing builtin integer polygon coordinates and builtin
RGB values eliminated the observed crash; the final export completed normally.
The final receipt refers only to the complete validated artifact. Earlier movie
exports were not changed. No YouTube upload was performed for this new short.
