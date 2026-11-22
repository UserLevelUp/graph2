<!-- recur-trace-v1
defines: maths.riemann.handoff
defines: maths.polynomial.collision.calibration
defines: maths.polynomial.collision.forecast
consumer: maths.riemann.legacy.baseline
consumer: maths.riemann.external.status
consumer: maths.polynomial.collision.bound
consumer: maths.polynomial.collision.priority
consumer: maths.verification.julia
consumer: maths.publication.finite
consumer: graph.riemann
consumer: graph.riemann.collision.verify
consumer: graph.riemann.gap.verify
consumer: graph.riemann.paper.claims
-->
artifact.type = warp
recur.gift = Recover the finite-polynomial Riemann research from Eventness files and topic trace IDs, not from chat memory.
agent = inspect first; finite results are not RH progress; never close legacy gates silently.
goals.now = slice `priority`: compare C2/C3 with prior art (`maths.polynomial.collision.priority`).
pull.first = main.maths.riemann.warp-map.json; recur warp slices main.maths.riemann
pull.then = warps/main.maths.riemann.priority.todo.current.md; warps/main.maths.riemann.slice-0.baseline.complete.md
verify = julia julia-tests/runtests.jl (expect exit 0); julia julia-tests/runtests.jl --failure-demo (expect exit 1)
do.not.disturb = C:\src\graph graph.* names, accepted layers, UUIDs and evidence; graph.riemann.paper.submission/submit
skills.focused = recur-expert, recur-eventness, recur-warp, recur-trace-id

# main.maths.riemann: from the initial Warp to the final Warp

**Eventness (where files live):** every new artifact is named
`main.maths.riemann.<subject>.<suffix>[.eventness].<ext>`. `main` is the shared
root, `maths` is the domain, and `riemann` is this bubble. Suffixes in use are
`.todo`, `.current`, and `.complete`.

**Trace IDs (what the artifacts are about):** IDs are independent of the
`main` prefix, so one topic can link new files, Julia tests, and legacy `graph.*`
evidence. Each is defined once and consumed elsewhere.

| Trace ID | Defined in | Legacy links |
| --- | --- | --- |
| `maths.riemann.handoff` | this file | `graph.riemann` |
| `maths.riemann.legacy.baseline` | `main.maths.riemann.slice-0.baseline.complete.md` | `graph.riemann`, `graph.riemann.paper.*` |
| `maths.riemann.external.status` | same | C9 |
| `maths.polynomial.collision.bound` | `main.maths.riemann.priority.todo.current.md` | C2, C3, `graph.riemann.gap.verify` |
| `maths.polynomial.collision.priority` | same | C1, literature-review.md |
| `maths.polynomial.collision.calibration` | this file | C4, `graph.riemann.collision.verify` |
| `maths.polynomial.collision.forecast` | this file | C5 |
| `maths.verification.julia` (`.exact`, `.quartic`, `.certificate`) | `main.maths.riemann.julia-verification.complete.md`; used by `julia-tests/*.jl` | C6 |
| `maths.publication.finite` | `main.maths.riemann.paper-scope.todo.md` | C10, `graph.riemann.paper.submission` |

## Warp path

| Slice | State | Evidence |
| --- | --- | --- |
| `slice-0` baseline-review | accepted (declared) | `main.maths.riemann.slice-0.baseline.complete.md` |
| `julia-verification` julia-checks | accepted (checked) | `main.maths.riemann.julia-verification.complete.md`; 83 exact checks pass |
| `priority` prior-art-comparison | **current** | `main.maths.riemann.priority.todo.current.md` |
| `paper-scope` publication-decision | todo | `main.maths.riemann.paper-scope.todo.md` |
| `slice-final` integrated-handoff | todo | `main.maths.riemann.slice-final.todo.md` |

## Commands (run from `C:\src\graph2`)

```powershell
recur reveal main.maths.riemann.handoff.current
recur warp slices main.maths.riemann
recur tree main.maths.riemann -d warps
recur trace-id 'maths.**' --scope '**' --declared --unique-defines
recur trace-id maths.polynomial.collision.bound --scope '**' --format full
recur trace-id graph.riemann --scope '**' -d ..\graph --ext .md   # legacy side
julia julia-tests/runtests.jl
```
