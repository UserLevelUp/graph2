<!-- recur-trace-v1
defines: graph.riemann.video.rotation.production.reproduction
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.video.rotation.math
consumer: graph.riemann.video.rotation.animation
consumer: graph.riemann.video.rotation.production
publish: graph.riemann.video.rotation.production.visual_review
-->
# Graph2 (Edition 2): Zeta in Color, 3D, and Rotation

This directory contains the reproducible second-edition explainer video expanding *[A New Perspective on the Riemann Hypothesis: Zeta in Color and 3D](https://youtu.be/3QHGlRLvFTw)* (preserved untouched in `../zeta-video/`).

Runtime: **13:32** (`811.917s`), **14 chapters**, `1920×1080` at `24 fps` (`H.264` + `-16.02 LUFS` `AAC` stereo + embedded English chapters and `mov_text` / `.srt` captions). Pure horizontal turntable projection (`el = 0.14` constant) locks all 29 pink zero markers pixel-stationary on the vertical axis while the full multicolored zeta ribbons swirl `360°` around them alongside live substitution into `X'(α) = u cos α + v sin α, Z'(α) = -u sin α + v cos α`.

## What Edition 2 adds: how rotation works and why it matters

1. **3D Horizontal Rotation Around the Zero-Output Axis (`02b_rotation_pivot` & `04_zeros`)**:
   - In `(X, Y, Z) = (Re ζ(s), t, Im ζ(s))`, orbiting around `(0, t, 0)` by horizontal angle `α` displays `sx(α) = u cos α + v sin α = Re(e^{-iα} ζ(s))`.
   - Any single camera angle sees only one real projection and has **false crossings**: on `σ = 1/2`, the Gram point `t ≈ 17.8456` has `Im ζ = 0` (so `sx(90°) = 0`) while `Re ζ ≈ +2.3402` swings wide at `α = 0°`; conversely `t ≈ 20.6540` has `Re ζ = 0` (`sx(0°) = 0`) while `Im ζ ≈ -0.42`.
   - Because `sx(α)² + dz(α)² = |ζ(s)|²`, **only a genuine zero `ζ(s) = 0` remains a stationary pivot on the rotation axis across all `360°`** (`max |sx(α)| = 3.03 × 10⁻¹⁵` at Zero #1). Unlike the earlier prescribed spiral `φ(t) = 2π(t - 1)/10` (which placed all of `σ = 1/2` on its axis), actual output coordinates make rotation a direct geometric zero test.
2. **End-On Winding Down the `t` Axis (`04b_endon_winding` & `05_compression`)**:
   - Sighting down `t` onto `(Re ζ, Im ζ)` shows `ζ(1/2 + it) = e^{-iθ(t)} Z(t)`: ray rotation from `-θ(t)` combined with passages **through `(0, 0)`** whenever real Hardy `Z(t)` changes sign. The ray changes direction at low heights before becoming clockwise; phase is undefined at a zero. All 29 critical-line zeros share the single 2D origin `(0, 0)` while `t` separates them in 3D.
   - Radial `asinh(|ζ|)` compression preserves complex phase within `1.43 × 10⁻¹⁶` radians across all 102,051 samples.
3. **Rotating Around Points in the Input Plane (`06b_local_origins`)**:
   - Walking counterclockwise loops `s = c + r e^{iθ}` (`r = 0.08, 0.04, 0.01`) and measuring `Δ arg(ζ(s) - ζ(c)) / (2π)` yields **`1 / 1 / 1` turns** around simple Zero #1, **`2 / 2 / 2` turns (`720°`)** around the tested simple derivative zeros (`σ ≈ 0.965, t ≈ 48.847` and `σ ≈ 2.463, t ≈ 23.298`, where fixed-zero winding is `0 / 0 / 0`), and **`2 / 2 / 1` turns** when shifted `+0.01` off-center. The heuristic threshold `r ≈ 2|d|` comes from a quadratic local approximation, not an exact general zeta identity. A zero of order m of ζ′ gives m+1 turns about ζ(c) on sufficiently small loops.
   - Connects directly to **Speiser's theorem** (1934: RH ⇔ `ζ′(s) ≠ 0` in `0 < Re(s) < 1/2`) while disclosing constant-shift invariance and finite-loop limits.
   - Counterclockwise boundary unwrapping around `[0, 1] × [1, 101]` accumulates **`29` full turns**, matching the `29` unconstrained cell-winding root discoveries.

## Reproduce from `C:\src\graph2`

```powershell
# 1. Inspect Recur capsules and Warp status
recur reveal main.maths.riemann.video.rotation.handoff.current
recur warp list --all -d .

# 2. Recompute rotation checks + independent Julia verification
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/math/rotation_checks.py
julia --startup-file=no --project=research/zeta-video/math/julia research/zeta-video-rotation/math/julia/main.maths.riemann.video.rotation.julia.check.jl

# 3. Synthesize local narration (cached by text SHA-256)
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/synthesize_audio.py

# 4. Render stills, 14 silent 1080p24 chapters, and verify decodes
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/render.py --stills
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/render_batch.py --workers 2
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/verify_renders.py

# 5. Prepare, assemble, normalize audio, and run full technical/visual QA
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video-rotation/assemble.py all
```

## Published editorial cut

Watch: https://youtu.be/YTLX0il9wKI

The final editorial cut is produced with `python research/zeta-video-rotation/finish.py`
using the same environment. It preserves the baseline master, revises two narration
chapters and their explanatory panels, and adds 13 quiet original transition cues
entirely within narration pauses. Use `release/finished/graph2-zeta-rotation-finished.mp4`,
`release/finished/captions.en.srt`, and `release/finished/youtube-description.txt`
for publication. Chapter times and the thumbnail are unchanged. The finishing cut
has external SRT captions; the baseline also has embedded captions. Captions are
approximately timed by sentence weights rather than word-aligned transcription.
`release/finished/validation.json` records the exact final hash and audio checks.
Publication is recorded in `publication.json` after observing YouTube Studio.

Baseline artifacts retained:

- Video MP4: `research/zeta-video-rotation/release/graph2-zeta-rotation-in-color-and-3d.mp4`
- Thumbnail: `research/zeta-video-rotation/release/thumbnail.png`
- Captions (SRT): `research/zeta-video-rotation/release/captions.en.srt`
- Description + chapters: `research/zeta-video-rotation/release/youtube-description.txt`
- Contact sheet QA: `research/zeta-video-rotation/release/contact-sheet.png`
