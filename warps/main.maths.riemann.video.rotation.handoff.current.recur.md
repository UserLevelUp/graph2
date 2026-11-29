<!-- recur-trace-v1
defines: graph.riemann.video.rotation
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.surface.rootchecks
consumer: graph.riemann.surface.winding
consumer: graph.zeta.origins
consumer: graph.zeta.contours
consumer: graph.riemann.video.production.reproduction
consumer: graph.riemann.video.rotation.math
consumer: graph.riemann.video.rotation.animation
consumer: graph.riemann.video.rotation.production
-->
artifact.type = warp
recur.gift = Recover the Video 2 rotation explainer workflow from Eventness capsules, Warp gates, and trace IDs without disturbing Video 1 receipts.
agent = inspect first; distinguish 3D camera rotation around the zero-output axis from complex phase winding around points; never claim RH proof or an unobserved external upload.
goals.now = Video 2 editorial finish published publicly at https://youtu.be/YTLX0il9wKI; source and checks are on main. See research/zeta-video-rotation/release/finished/publication-receipt.json and publication.json.
pull.first = recur warp show main.maths.riemann.video.rotation.finishing -d warps; read research/zeta-video-rotation/release/finished/publication-receipt.json
pull.then = warps/main.maths.riemann.video.rotation.math.complete.md; warps/main.maths.riemann.video.rotation.animation.complete.md; warps/main.maths.riemann.video.rotation.production.complete.md
verify = julia --startup-file=no --project=research/zeta-video/math/julia research/zeta-video-rotation/math/julia/main.maths.riemann.video.rotation.julia.check.jl; .artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/verify_renders.py; .artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/assemble.py verify
do.not.disturb = research/zeta-video/ accepted layers and frozen hashes; C:\src\graph graph.* names and layers
skills.focused = recur-expert, recur-eventness, recur-warp, recur-trace-id

# Video 2: Zeta in Color, 3D, and Rotation

This Reveal capsule coordinates the improved full-edition second video (`research/zeta-video-rotation/`) building on *A New Perspective on the Riemann Hypothesis: Zeta in Color and 3D* (`https://youtu.be/3QHGlRLvFTw`).

## Three distinct rotation concepts demonstrated

1. **3D Orbit Around the Zero-Output Axis `(Re ζ = 0, Im ζ = 0)` and Zero Pivots**:
   - Rotating `(X, Y, Z) = (Re ζ(s), t, Im ζ(s))` horizontally by camera angle `α` measures `Re(e^{-iα} ζ(s))`.
   - Any single static projection has false centerline crossings (such as the Gram point `t ≈ 17.8455995404` on `σ = 1/2`, where `Im ζ = 0` so one view crosses the centerline, while `Re ζ ≈ 2.34018` swings wide under a `90°` rotation).
   - A genuine zero `ζ(s) = 0` (`r = √(u² + v²) = 0`) is the **unique fixed pivot** under rotation around the vertical output axis from every viewing angle `α ∈ [0, 2π)`.
2. **End-On Complex Winding vs. Prescribed Coordinate Spiral `φ(t)`**:
   - Looking end-on along `t` projects `(Re ζ, t, Im ζ)` onto `(Re ζ, Im ζ)`, showing `ζ(1/2 + it) = e^{-iθ(t)} Z(t)` rotating across all four quadrants and passing through the single origin `(0, 0)` at all 29 critical-line zeros.
   - Contrasts with the earlier prescribed twisting strip `φ(t) = 2π(t - 1)/10`, which rotated input coordinates around `σ = 1/2` even where `ζ ≠ 0`.
   - Radial `asinh(|ζ|)` compression scales radius while leaving `arg ζ(s)` and the zero pivots unchanged.
3. **Rotating Around Points in the Input Plane (`graph.zeta.origins`, `graph.zeta.contours`, `rootchecks.py`)**:
   - Walking a small circle `s = c + r e^{iθ}` around a chosen center `c` measures the net phase turns `Δ arg(ζ(s) - ζ(c)) / (2π)`:
     - **1 turn** around a simple zero `ρ_1 ≈ 0.5 + 14.134725i` (around output `0`) and around ordinary points `ζ′(c) ≠ 0` (around `ζ(c)`).
     - **2 turns** around a derivative zero / stationary saddle `ζ′(c) = 0` (such as the strip saddles and control `c ≈ 2.463162 + 23.298320i`), connecting to Speiser's theorem (`ζ′(s) ≠ 0` on `0 < Re(s) < 1/2` ⇔ RH) while noting constant-shift invariance `(ζ + C) - (ζ(c) + C) = ζ - ζ(c)` and finite-radius preimage caveats (`2 / 2 / 1` when shifted by `0.01`).
     - **29 counterclockwise turns** around the `[0, 1] × [1, 101]` strip boundary, matching the 29 unconstrained cell-winding root discoveries.

## Editorial publication revision

Published 2026-11-29: https://youtu.be/YTLX0il9wKI (13:32). The supplied Gemini master remains unchanged. The published cut is `release/finished/graph2-zeta-rotation-finished.mp4`, with revised phase/Speiser explanations and quiet transition cues. Phase ray direction is not uniformly clockwise at low heights. Two local turns describe simple derivative zeros; Speiser excludes all derivative zeros in the open left half-strip. See the finishing Warp and its separate acceptance evidence.
