<!-- recur-trace-v1
defines: graph.riemann.video.rotation.math
publish: graph.riemann.video.rotation.math.acceptance
consumer: graph.riemann.video.rotation.baseline
consumer: graph.riemann.video.rotation.math.data
consumer: graph.riemann.video.rotation.math.julia
consumer: graph.riemann.video.rotation.math.audit
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.surface.rootchecks
consumer: graph.zeta.origins
consumer: graph.zeta.contours
-->
# Video 2 mathematical rotation audit — complete

Both `slice-0` (`baseline`) and `slice-final` (`acceptance`) of `main.maths.riemann.video.rotation.math` are accepted with SHA-256-fingerprinted receipts:
- Acceptance report: `research/zeta-video-rotation/math/main.maths.riemann.video.rotation.math.acceptance.json` (`756ebd56898247352e4f669f46fd0ed843de9aac5b38b343bfc0a895fe187113`), refreshed after the `t = 20.65` wording sync in `main.maths.riemann.video.rotation.math.acceptance.v2.json`.
- Computed rotation evidence: `research/zeta-video-rotation/math/rotation-data.json`.
- Independent Julia check: `research/zeta-video-rotation/math/julia/main.maths.riemann.video.rotation.julia.results.json` (`passed = true`).
- Mathematical derivations and claim boundaries: `research/zeta-video-rotation/math/audit-notes.md`.

Verified findings:
1. Horizontal 3D orbit around `(0, t, 0)` keeps Zero #1 within `3.03 × 10⁻¹⁵` of the centerline across all 145 tested angles, while unmasking the Gram point (`t ≈ 17.8456`, `0` at `90°` vs `+2.3402` at `0°`) and the `Re ζ = 0` point (`t ≈ 19.07`).
2. Radial `asinh(|ζ|)` compression preserves complex phase within `1.43 × 10⁻¹⁶` radians across all 102,051 stored grid samples, and Hardy `Z(t)` decomposition matches on the critical line within `10⁻¹³`.
3. Local-origin phase windings (`r = 0.08, 0.04, 0.01`) agree across Python and Julia (`SpecialFunctions.jl`), forwards and backwards: `1 / 1 / 1` at Zero #1, `2 / 2 / 2` around `ζ(c)` (and `0 / 0 / 0` around `0`) at `ζ′(c) = 0` saddles (`Re(c) > 1/2`), and `2 / 2 / 1` when shifted `+0.01` off the derivative zero.
4. Counterclockwise strip boundary `[0, 1] × [1, 101]` accumulates `29` full turns, matching the `29` interior cell-winding root discoveries.
