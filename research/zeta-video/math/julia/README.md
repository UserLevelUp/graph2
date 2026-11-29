# Independent Julia validation

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.outputdata
publish: graph.riemann.video.math.julia

This check uses Julia 1.12.0 and **SpecialFunctions.jl 2.9.2** to independently
evaluate the data displayed by Graph2. It calls neither the project's Python
Euler–Maclaurin code nor mpmath. `Project.toml` and `Manifest.toml` pin the Julia
dependency environment.

From the repository root:

```powershell
julia --startup-file=no --project=research/zeta-video/math/julia -e "using Pkg; Pkg.instantiate()"
julia --startup-file=no --project=research/zeta-video/math/julia research/zeta-video/math/julia/main.maths.riemann.video.julia.check.jl
```

The process exits nonzero if a declared tolerance fails. The results JSON records
all thresholds, input/script/environment hashes, the worst value discrepancy,
55 derivative probes and all 29 root checks. The original inputs are hashed again
at the end to verify that this read-only check did not change them.

## What was checked

| Check | Scope | Observed maximum |
|---|---|---:|
| Zeta values | All 102,051 original grid nodes | 7.07396 × 10⁻¹¹ discrepancy |
| Input gradient components and magnitude | 55 selected points | 5.00542 × 10⁻¹¹ discrepancy |
| Cauchy derivative quadrature, 32 versus 64 nodes | The same 55 points | 4.35479 × 10⁻¹³ difference |
| Zeta residual at recorded root coordinates | All 29 candidates | 5.89046 × 10⁻¹⁴ |
| Hardy Z on each side, t ± .02 | All 29 candidate brackets | 29 observed sign changes |

All declared checks passed. Three known real values, ζ(2), ζ(0) and ζ(−2), also
serve as simple controls. The measured computational section took approximately
2.5 seconds in this run; that excludes Julia process startup and is not a
cross-platform performance claim.

## Why the grid differences are near 10⁻¹¹

The existing export rounds grid matrices to ten decimal places. This alone can
change each real component by about 5 × 10⁻¹¹, or a complex value by about
√2 × 5 × 10⁻¹¹ in Euclidean magnitude. The observed differences are consistent
with that quantization plus small evaluation/roundoff differences. They should
not be described as the raw errors of either evaluator. Refined root records
retain binary64 values and are checked separately.

## Independent derivative method

The Julia check estimates ζ′ using Cauchy's integral formula, expressed as a
discrete Fourier coefficient on a radius .15 circle:

\[
\zeta'(s)\approx\frac{1}{Mr}\sum_{j=0}^{M-1}
\zeta(s+r e^{2\pi i j/M})e^{-2\pi i j/M}.
\]

Only independent library ζ values enter this estimate. All circles avoid the
pole at s=1. Values at M=32 and M=64 are compared. The resulting derivative is
checked against the stored input-gradient components
∂σ Im ζ = Im ζ′, ∂t Im ζ = Re ζ′, and magnitude |ζ′|.

SpecialFunctions uses reflection and its own sum/asymptotic-tail implementation.
It shares mathematical summation ideas with Euler–Maclaurin, so this is an
independent implementation check, not a claim that every underlying mathematical
ingredient is different. Its installed source file is fingerprinted.

## Limits and provenance

These are binary64 numerical comparisons. No interval arithmetic, complete zero
census, analytic remainder bound, or RH proof is supplied. All stored original
grid nodes are checked, but the continuum between nodes is not. Gradient probes
are finite. The root coordinates were supplied by the existing dataset; Julia
re-evaluates them rather than independently discovering them. This run does not
recheck the separate high-precision decimal-root claims or validate a whole
higher-height mesh.

Primary references: [SpecialFunctions.jl source](https://github.com/JuliaMath/SpecialFunctions.jl/tree/v2.9.2),
[library documentation](https://specialfunctions.juliamath.org/latest/functions_list/),
and [NIST DLMF §25.10](https://dlmf.nist.gov/25.10) for Hardy Z.

The Windows lab remains embedded in Graph2 and loads its self-contained local
HTML. These Julia tests do not start a server or open an external browser.
