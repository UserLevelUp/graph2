<!-- recur-trace-v1
defines: maths.publication.finite
consumer: maths.polynomial.collision.priority
consumer: maths.verification.julia
consumer: graph.riemann.paper.submission
-->
# main.maths.riemann paper-scope (todo)

Gate `publication-decision`, slice `paper-scope`. This slice depends on
`priority` and `julia-verification`.

Decide, under `maths.publication.finite`:

- Venue or hold. Candidates are *Experimental Mathematics* and *Mathematics of
  Computation*. Nature is off the table unless C10 changes.
- Framing: finite collision-time bounds (C2/C3), exact calibration (C4), and the
  forecast counterexample (C5), with Λ and RH only as context.
- Whether to formalize C2 in Lean. This is distinct from the Julia regression
  checks.
- Author facts, approval of the exact version, and a receipt are required before
  any submission. `graph.riemann.paper.submission/submit` stays pending until
  then.
