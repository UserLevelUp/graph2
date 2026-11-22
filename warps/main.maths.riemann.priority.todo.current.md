<!-- recur-trace-v1
defines: maths.polynomial.collision.priority
defines: maths.polynomial.collision.bound
consumer: maths.riemann.handoff
consumer: graph.riemann.paper.claims
-->
# main.maths.riemann priority (todo, current)

Gate `prior-art-comparison`, slice `priority`, depends on `slice-0` (accepted).

Goal: decide whether C2/C3 (`maths.polynomial.collision.bound`) are new,
equivalent to, or weaker than published results.

1. Normalize conventions first: this project uses `dQ/du = d2Q/dz2` with
   `u = -t`; Tao and Hall–Ho use other signs and factors of 1/2.
2. Compare equation by equation against Csordas–Smith–Varga (1994), Tao (2017
   blog), Polymath15 / Rodgers–Tao, Hall–Ho (2025), Cuenca–McSwiggen (2026),
   and literature on mesh preservation and minimum-gap results.
3. For each source record the operator, time direction, hypotheses, constant,
   and whether its bound implies, matches, or is weaker than C2/C3.
4. Write `main.maths.riemann.priority.comparison.complete.md`. Accept the slice
   with a layer. A search with no match is "no match found", not novelty.

Starting evidence: `../graph/research/nature-submission/literature-review.md`,
`../graph/research/nature-submission/mathematical-review.md`.
