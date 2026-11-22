<!-- recur-trace-v1
defines: maths.riemann.legacy.baseline
defines: maths.riemann.external.status
consumer: maths.riemann.handoff
consumer: graph.riemann
consumer: graph.riemann.paper.claims
consumer: graph.riemann.paper.submission
-->
# main.maths.riemann slice-0: baseline review (complete)

Recorded 2026-11-22. Gate `baseline-review`. This is a declared review, not a
proof or test result.

## Legacy inventory (`maths.riemann.legacy.baseline`)

Observed with `recur warp list --all -d C:\src\graph` on branch
`graph/nature-white-paper` (head `dd41a23`):

- 31 bubbles discovered; 29 complete.
- `graph.riemann` is incomplete: `slice-0` complete, `slice-final` pending. Its goal,
  "global exclusion of zeta derivative zeros in the left half of the critical
  strip", is equivalent to RH by Speiser (1934). It is not a bounded slice.
- `graph.riemann.paper.submission` is incomplete: `prepare` complete, `submit`
  pending. Claim C10 (Nature-level significance) is recorded as unmet.
- Claim register `../graph/research/nature-submission/claims.json`:

| Claim | Status in register | New topic trace |
| --- | --- | --- |
| C1 root ODE, gap identity | established prior work | `maths.polynomial.collision.priority` |
| C2 static bound | project derivation, priority unestablished | `maths.polynomial.collision.bound` |
| C3 dynamic bound | project derivation, priority unestablished | `maths.polynomial.collision.bound` |
| C4 quartic collision at 2/3 | exact calibration | `maths.polynomial.collision.calibration` |
| C5 frozen forecast fails | exact counterexample | `maths.polynomial.collision.forecast` |
| C6 25 configurations | finite checks | `maths.verification.julia.certificate` |
| C9 RH via Lambda | prior work, no project transfer | `maths.riemann.external.status` |
| C10 significance | unmet | `maths.publication.finite` |

## External status (`maths.riemann.external.status`)

Primary source checked: <https://math.mit.edu/~drew/grh/> (Sutherland, updated
2026-11-22 14:10 UTC). It records Alpöge's announcement
(<https://alpo.ge/remark.pdf>, 2026-11-20) of a Lean proof of RH. All 175,187
modules compile. The headline theorems use only the standard axioms, and the
nanoda and con-leche independent kernels accept the export. The
`lake comparator` run and the Lean-kernel export replay were still in progress
at that time.

Status: **reported, with strong independent machine checks in progress; not
treated as settled here.** Conditional consequences, if accepted:

- Speiser's theorem would then exclude zeros of the zeta derivative from
  `0 < Re s < 1/2`. That would discharge the legacy `graph.riemann` goal by an
  external result, not by this project.
- Combined with Rodgers–Tao (Λ ≥ 0), the de Bruijn–Newman constant would be Λ = 0.
- C2–C5 are unaffected: they concern finite polynomials.

## Recommendation for the legacy lane

Do not edit `graph.riemann` contracts or accepted layers. When the external
status settles, record a new decision in this bubble, for example
`main.maths.riemann.legacy.decision.complete.md`. It should either retire the
legacy global-proof slice or cite the external proof through Speiser.
`graph.riemann.paper.submission/submit` stays pending.
