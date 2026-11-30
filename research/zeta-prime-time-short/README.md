# Zeta on prime time

<!-- recur-trace-v1
defines: graph.riemann.video.prime_time.documentation
consumer: graph.riemann.video.prime_time.data
consumer: graph.riemann.video.prime_time.validation.math
publish: graph.riemann.video.prime_time.short
-->

A 74-second portrait experiment requested by Mark Noon: modify the height `t`
using primes from 1 through 101, compare the graphics, and make a short.
This is an exploratory visualization, not a primality test or an RH argument.
The interval includes 26 primes (2 through 101); 1 is a boundary anchor, not a prime.

## What is evaluated

The original surface is `(Re ζ(σ+it), t, Im ζ(σ+it))`, with `0 ≤ σ ≤ 1`
and `1 ≤ t ≤ 101`. It reuses Graph2's evaluated data and its 29 numerically located
zeros. Direct integer-height samples `ζ(1/2+in)`, for `n=1,…,101`, are freshly
evaluated at 50-digit working precision with mpmath. Julia SpecialFunctions
independently evaluates the same samples and checks the mappings.

## A prime-based input function

Let `p_k` be the kth prime, for `k=1,…,26`. Define the continuous, increasing
piecewise linear function `P` by `P(0)=1` and `P(k)=p_k`. Between integer anchors,

```
P(u) = p_k + (u-k)(p_(k+1)-p_k),   k ≤ u ≤ k+1.
```

The initial interval is `P(u)=1+u`, for `0 ≤ u ≤ 1`. The modified function is

```
F(σ,u) = ζ(σ + i P(u)),       0 ≤ u ≤ 26.
```

At each integer `u=k≥1`, this samples the original function at prime height `p_k`.
There is no interpolation of zeta values in this definition: interpolation defines
the input height; zeta is then evaluated there. The movie reuses the original
sampled mesh and moves each vertex to `u=q(t)=P⁻¹(t)`. Thus its vertex values agree
with this definition. As in ordinary mesh rendering, polygons approximate the
surface between evaluated vertices; pixels are not independent zeta evaluations.

On each open prime-gap interval, `q′(t)=1/(p_(k+1)-p_k)`. Wide prime gaps therefore
compress more on the rank scale. Conversely, the chain rule gives

```
∂F/∂u = i (p_(k+1)-p_k) ζ′(σ+iP(u)).
```

The original `|ζ′(s)|` color stays fixed to each vertex throughout the animation.
It is **not** the derivative magnitude with respect to the new coordinate `u`.
`P` and `q` have corners at the anchors; these are introduced by the mapping.
This elementary chain-rule identity describes the experiment, not a new theorem.

## A separate, deliberately constructed alignment

Let `γ_k` be the kth numerical zero height. Define `h(γ_k)=p_k`, interpolated
linearly for the first 26 zeros only. Display
`(Re ζ(σ+it), h(t), Im ζ(σ+it))` for `γ_1 ≤ t ≤ γ_26`.
This makes these zeros line up with primes **by definition**. It uses both known
lists; it does not discover a correspondence or predict another prime. The last
three zeros of the original window are explicitly labeled as unpaired. There is
no extrapolation, clipping of those zeros into the paired range, or claim that
the 26/29 count mismatch disproves some broader relation.

## Finite observations

- There are 26 primes and 29 numerically located zeros in the original window.
- No prime-height sample satisfies `|ζ(1/2+ip)| < 10^-10`.
- Among these prime samples the minimum is at `p=53`, with magnitude
  `0.0722183222555068`. This is near, but not at, a numerical zero.
- Across all 101 integer samples, the minimum instead occurs at the composite
  height `t=48`, with magnitude `0.008095412515523908`. A small magnitude by itself
  therefore does not single out primes in this experiment. Gray control samples
  are included in the short's magnitude plot.
- Julia and mpmath agree on the 101 integer samples within `4.1e-14`.
- The prime-rank map and inverse recover 1001 tested heights within `1.5e-14`.
- Because the maps are strictly increasing, their exact definitions preserve
  the order of zero heights. They change spacing, not the underlying zero values.

These are finite numerical checks, not interval-certified bounds. Existing zero
metadata are inputs to this experiment; counting them again does not constitute
a new proof of completeness. No statistical significance or new prime/zero
relationship is claimed. Prime anchors and input zero lists are explicitly used.

## Rendering and use

The five scenes show the original ribbon; original versus prime-rank height; all
integer samples with primes highlighted; the forced alignment; and the comparison
conclusion. The ribbon rotates slowly around the vertical axis. Radial distance
uses `asinh(|ζ|)` with phase preserved. The fixed cool-to-warm palette is indexed
by `sqrt(|ζ′| / Gmax)`, where `Gmax` is the global maximum of the source mesh.
That nonlinear color transfer improves contrast without changing across views.

Original scientific frames are rendered with Python/Pillow, native 1080×1920 at
24 fps. Narration uses Edge TTS Ava; synthesized quiet airy cues occupy the leading
pause of each scene. Captions use approximate sentence timing, not word alignment.
No stock, third-party music, Adobe project, or generated scientific imagery is used.
Mark Noon directed the experiment; AI assisted the code, explanation, narration,
and production. The earlier two movies and their accepted exports are preserved.

This can serve as a reusable coordinate comparison: substitute another explicit
monotone input function, keep the same samples and palette, and compare spacing.
Any future claim of a prime correlation needs a defined statistic and suitable
control sequences; visual alignment from `h` alone supplies no such evidence.

## Reproduce

From `C:\src\graph2`, using the existing environment:

```powershell
.artifacts\zeta-surface-venv\Scripts\python.exe research/zeta-prime-time-short/experiment.py
julia --project=research/zeta-video/math/julia research/zeta-prime-time-short/check.jl
.artifacts\zeta-surface-venv\Scripts\python.exe research/zeta-prime-time-short/produce.py audio
.artifacts\zeta-surface-venv\Scripts\python.exe research/zeta-prime-time-short/produce.py stills
.artifacts\zeta-surface-venv\Scripts\python.exe research/zeta-prime-time-short/produce.py render
.artifacts\zeta-surface-venv\Scripts\python.exe research/zeta-prime-time-short/validate.py
```

`produce.py audio` needs network access for TTS once; later runs reuse the cached
MP3s. Scientific data, maps and rendering are local. The data JSON records source
hashes; `julia-validation.json` records the independent checks. MP4 and audio are
local ignored artifacts. The release includes English SRT captions and a contact
sheet. Root trace ID: `graph.riemann.video.prime_time`.
