<!-- recur-trace-v1
consumer: maths.riemann.handoff
consumer: maths.riemann.legacy.baseline
consumer: maths.riemann.external.status
consumer: maths.polynomial.collision.priority
consumer: maths.publication.finite
consumer: maths.verification.julia
-->
# main.maths.riemann slice-final (todo)

Gate `integrated-handoff`. This slice depends on `paper-scope`.

## Eventness path

| Artifact | Before | After |
| --- | --- | --- |
| `main.maths.riemann.handoff` | `.current.recur.md` | `.complete.recur.md` |
| `main.maths.riemann.slice-0.baseline` | — | `.complete.md` (done) |
| `julia-verification` | — | checked layer (done) |
| `main.maths.riemann.priority` | `.todo.current.md` | `.comparison.complete.md` |
| `main.maths.riemann.paper-scope` | `.todo.md` | `.decision.complete.md` |
| `main.maths.riemann.slice-final` | `.todo.md` | `.complete.md` |

## Acceptance checks

- `recur warp slices main.maths.riemann` reports all five slices covered.
- `recur tree main.maths.riemann -d warps` shows no `.todo`/`.current` leftovers
  except intentionally deferred ones, such as the legacy submission.
- `recur trace-id 'maths.**' --scope '**' --declared` resolves each topic ID to
  exactly one `defines` site.
- `julia julia-tests/runtests.jl` passes, and `--failure-demo` exits 1.
- The completion record separates four things:
  - proved: the C2/C3 human proofs, C4/C5 exact algebra;
  - computed: the Julia checks;
  - conditional: the RH consequences via the external proof;
  - deferred: submission, legacy RH slice.
