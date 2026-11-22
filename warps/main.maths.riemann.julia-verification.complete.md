<!-- recur-trace-v1
defines: maths.verification.julia
defines: maths.verification.julia.exact
defines: maths.verification.julia.quartic
defines: maths.verification.julia.certificate
consumer: maths.polynomial.collision.bound
consumer: maths.polynomial.collision.calibration
consumer: maths.polynomial.collision.forecast
consumer: graph.riemann.collision.verify
consumer: graph.riemann.gap.verify
-->
# main.maths.riemann julia-verification (complete)

Gate `julia-checks`, checked evidence at `warps/julia-verification/evidence.json`
(result `warps/julia-verification/result.json`). Run it with:

```powershell
julia julia-tests/runtests.jl --result warps/julia-verification/result.json   # exit 0
julia julia-tests/runtests.jl --failure-demo                                  # exit 1
```

| Trace ID | File | What it checks (exact `Rational{BigInt}`) |
| --- | --- | --- |
| `maths.verification.julia` | `julia-tests/runtests.jl` | entry point, failure propagation, result artifact |
| `.exact` | `julia-tests/main.maths.riemann.exact.jl` | heat flow `exp(uD²)P₀`, Sturm root counts, C2/C3 formulas, virial bound |
| `.quartic` | `julia-tests/main.maths.riemann.exact.test.jl` (`quartic` testset) | C4: `(z²−1)(z²−9)` collides exactly at u = 2/3; T ≈ 0.530024 < T_dyn ≈ 0.539719 < 2/3 < 5/6. C5: forecast at u = 9/20 gives 243/100 > 0 |
| `.certificate` | `julia-tests/main.maths.riemann.exact.test.jl` (`certificate` testset) | C2/C3 on six configurations, n = 4..8: n simple real roots just inside T and T_dyn; fewer than n past the virial bound |

Tests pair with their source by Eventness name (`exact.jl` → `exact.test.jl`), so
`recur tree main` shows `test` under `exact`.

Scope: these are finite regressions that could falsify C2–C5, not proofs of the
all-parameter theorems. They say nothing about RH. The legacy Python verifiers
in `C:\src\graph\research` remain the historical evidence. They are linked via
`graph.riemann.collision.verify` and `graph.riemann.gap.verify`, not replaced.
