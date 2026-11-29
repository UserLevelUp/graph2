publish: graph.riemann.video.math.acceptance
consumer: graph.riemann.video.math.audit
consumer: graph.riemann.video.math.scale
consumer: graph.riemann.video.math.julia

# Accepted mathematical review

`main.maths.riemann.video.math` is complete after a previewed and confirmed
slice-final acceptance. The live gate query reports both slices complete,
`declared-gates-satisfied`, no pending/conflicting/stale gates. This is a
source-bound human/agent acceptance of recorded evidence, not an automatic
mathematical proof by Recur.

- Exact elementary derivations and scoped scientific claims: `audit-notes.md`.
- Bounded scale experiment: `scale-check.py` and `scale-check.json`.
- Independent Julia checks: `julia/Project.toml`, `Manifest.toml`,
  `main.maths.riemann.video.julia.check.jl` and its results JSON.
- Acceptance report and all current source hashes:
  `main.maths.riemann.video.math.acceptance.json`.
- Preview, persisted completion and live gate evidence: the neighboring
  `main.maths.riemann.video.math.gate.*.json` files.

No new theorem or priority claim is made. The recent formal proof is credited
to its sources and was not rebuilt locally. The plots independently evaluate
zeta; color measures raw input-gradient magnitude. The finite explicit sum is
a prime-power comparison, not a primality detector. The higher-height checks
are sparse; the Julia grid comparison is finite and uses rounded export data.

Gemini Carbon's two timed-out attempts are preserved and do not count as an
approval. The acceptance rests on direct mathematical review, source inspection,
and executed numerical checks.

The app final gate remains open for the exact published-video URL and final
release integration. Production finishing and public publication are outside
this math slice. Legacy Warp contracts and accepted historical layers were not
modified.
