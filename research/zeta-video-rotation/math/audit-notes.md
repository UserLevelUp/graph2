<!-- recur-trace-v1
defines: graph.riemann.video.rotation.math.audit
publish: graph.riemann.video.rotation.math.audit
consumer: graph.riemann.video.rotation.math.data
consumer: graph.riemann.video.rotation.math.julia
consumer: graph.riemann.video.math.audit
-->
# Mathematical audit for Video 2: Rotation, Zero Pivots, and Phase Winding

Audited 29 November 2026. Extends `research/zeta-video/math/audit-notes.md` with exact derivations and independent Python + Julia numerical checks for how rotation operates in `Graph2`'s 3D output display, end-on complex projection, and input-plane local-origin / contour loops.

## 1. Horizontal 3D rotation around the zero-output axis `(Re ζ = 0, Im ζ = 0)`

Write `s = σ + it` and `ζ(s) = u(σ, t) + i v(σ, t)`. In the raw output display `F(σ, t) = (u, t, v)`, rotating the horizontal `(u, v)` plane around the central `t`-axis `(0, t, 0)` by azimuth angle `α` produces horizontal screen coordinate `sx(α)` and depth `dz(α)`:

\[
sx(\alpha) = u\cos\alpha + v\sin\alpha = \Re\bigl(e^{-i\alpha}\zeta(s)\bigr), \qquad
dz(\alpha) = -u\sin\alpha + v\cos\alpha = \Im\bigl(e^{-i\alpha}\zeta(s)\bigr).
\]

By orthogonality of 2D rotation,

\[
sx(\alpha)^2 + dz(\alpha)^2 = u^2 + v^2 = |\zeta(s)|^2 \qquad \text{for every } \alpha \in [0, 2\pi).
\]

**Consequences for interpreting the video:**
- **Single-angle false crossings:** At a fixed camera angle `α`, `sx(α) = 0` tests only one real component `Re(e^{-iα} ζ(s)) = 0`. For example, at the critical-line Gram point `t ≈ 17.8455995404` (`σ = 1/2`), `v = Im ζ ≈ 0` so `sx(π/2) ≈ 0` (the curve crosses the vertical centerline in the imaginary-axis projection), yet `u = Re ζ ≈ +2.340182`, so rotating by `90°` to `α = 0` swings the point out to `sx(0) ≈ 2.340182`. Dually, at `t ≈ 16.10` where `Re ζ = 0` on `σ = 1/2`, `sx(0) = 0` while `sx(π/2) = Im ζ ≠ 0`.
- **Rotation-invariant zero pivot:** `sx(α) = 0` for **all** `α` (equivalently, for any two non-collinear angles such as `α = 0` and `α = π/2`) if and only if `u = v = 0`, i.e., `ζ(s) = 0`. Thus, as the 3D camera orbits `360°` around `(0, t, 0)`, nonzero points trace horizontal circles of radius `|ζ(s)|` (projected to sinusoids `|ζ| cos(α - arg ζ)` on screen), while true zeros remain stationary pivots on the central axis.
- **Prescribed spiral contrast:** The earlier input-strip embedding `(2 R(t)(σ - 1/2)\cos\phi(t), t, 2 R(t)(σ - 1/2)\sin\phi(t))` placed **every** point with `σ = 1/2` on its rotation axis `(0, t, 0)`, including `t ≈ 17.8456` where `|ζ| ≈ 2.340182`. Switching to `(Re ζ, t, Im ζ)` makes the rotation axis test `ζ(s) = 0` rather than `σ = 1/2`.

## 2. End-on winding along `t` and radial `asinh` phase invariance

Looking end-on along the `t`-axis projects `(u, t, v)` onto the complex output plane `(u, v) = (Re ζ, Im ζ)`. On the critical line `s = 1/2 + it`,

\[
\zeta\!\left(\tfrac12 + it\right) = e^{-i\theta(t)} Z(t), \qquad
\theta(t) = \Im\log\Gamma\!\left(\tfrac14 + \tfrac{it}{2}\right) - \tfrac{t}{2}\log\pi,
\]

with `Z(t)` real (Hardy's function). Between zeros (`Z(t) ≠ 0`), `-θ(t)` rotates the ray around `(0, 0)`; at each simple zero where `Z(t)` changes sign, the trajectory passes **through the origin `(0, 0)`** onto the opposite ray. All 29 critical-line zeros in `1 ≤ t ≤ 101` therefore project onto the single origin `(0, 0)` in the end-on view while remaining separated vertically by `t` in 3D.

Under radial compression `C(w) = (\operatorname{asinh}|w| / |w|) w` (`C(0) = 0`), the positive scalar factor preserves complex argument (`\arg C(w) = \arg w` for `w ≠ 0`, verified across all 102,051 grid points to `< 10^{-15}` rad) and leaves `C(0) = 0` fixed. Thus rotation angles around the central axis and zero pivots are preserved, while Euclidean lengths and slopes change.

## 3. Rotating around points in the input plane: local origins, saddles, and boundary turns

Walking a small counterclockwise circle `s(θ) = c + r e^{iθ}` (`0 ≤ θ ≤ 2π`) around an input center `c` and tracking the complex difference `F_c(s) = ζ(s) - ζ(c)` measures local phase rotation:

\[
F_c(c + u) = \zeta'(c) u + \tfrac12 \zeta''(c) u^2 + O(|u|^3).
\]

- **Simple point / simple zero (`ζ′(c) ≠ 0`):** For all sufficiently small `r > 0`, the linear term dominates and `F_c` completes **1 counterclockwise turn** (`1 / 1 / 1` at `r = 0.08, 0.04, 0.01`). At a simple zero `c = ρ_1 ≈ 0.5 + 14.1347251417i`, `ζ(c) = 0`, so `ζ(s)` itself also winds **1 turn** around output `0`.
- **Derivative zero / stationary saddle (`ζ′(c) = 0, ζ″(c) ≠ 0`):** The quadratic term dominates and `F_c` completes **2 counterclockwise turns** (`720°`, cycling all four phase quadrants twice: `2 / 2 / 2` at `r = 0.08, 0.04, 0.01`), confirmed both at the strip stationary saddle `c ≈ 0.964686 + 48.847160i` (`|ζ| ≈ 0.5776`) and the right-of-strip control `c ≈ 2.463162 + 23.298320i` (`|ζ| ≈ 0.9296`). Crucially, testing `ζ(s)` around fixed output `0` gives **`0 / 0 / 0` turns** at both saddles because `ζ(c) ≠ 0`: a zero-gradient cool patch (`|ζ′| = 0`) is a saddle of height, not a zero of `ζ`.
- **Translation invariance & Speiser context:** Because `(ζ(s) + C) - (ζ(c) + C) = ζ(s) - ζ(c)`, local difference winding cannot by itself locate where `ζ(s) = 0`, whereas derivative zeros `ζ′(c) = 0` are invariant under constant shifts. By **Speiser's theorem** (1934; Levinson–Montgomery 1974), RH is equivalent to `ζ′(s)` having no zeros in the open left half-strip `0 < Re(s) < 1/2` (both derivative zeros above satisfy `Re(s) > 1/2`). Finite sampled loops do **not** prove global derivative exclusion.
- **Finite-radius caveat (`2 / 2 / 1`):** Shifting the center to `c + d` (`d = 0.01`) gives winding `2` at `r = 0.08, 0.04` (where `r > 2|d|` encloses the second preimage of `ζ(c+d)`) and drops to `1` at `r = 0.01 < 2|d|`. A finite-radius 2-turn count is therefore not by itself a proof that `ζ′(c) = 0`.
- **Closed-rectangle boundary turns:** Around the three sub-bands `[0.26, 0.46], [0.46, 0.54], [0.54, 0.74] × [13.94, 14.33]`, `ζ(s)` winds **`0 / 1 / 0`** turns (versus `0 / 0 / 1` for shifted control `ζ(s - 0.12)`). Around the full strip rectangle `[0, 1] × [1, 101]`, counterclockwise phase unwrapping and Julia `SpecialFunctions.zeta` both give **29 turns**, matching the 29 unconstrained interior cell-winding root discoveries. These remain finite floating-point checks, not interval-certified ball arithmetic enclosures.
