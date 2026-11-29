<!-- recur-trace-v1
defines: graph.riemann.video.production.reproduction
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.video.math.audit
consumer: graph.riemann.video.animation
consumer: graph.riemann.video.app.embedded.runtime
publish: graph.riemann.video.production.visual_review
-->
# Graph2: Zeta in Color and 3D

[Watch the published video on YouTube](https://youtu.be/3QHGlRLvFTw) — published
29 November 2026, runtime **9:29**. The [publication receipt](release/publication-receipt.json)
binds the observed YouTube confirmation to the uploaded media hash, captions,
thumbnail, and unchanged description. Source `main` and the feature branch
were both at `785d2f034d0927ae08b3b20eac0587e294a6ef9c` at publication.

This 11-chapter, approximately 9½-minute explainer combines recorded zeta values, derivative colors, numerical checks, and a classical prime-power comparison. Mark Noon directed the exploration and is the human co-creator. AI tools assisted coding, analysis, writing, narration, and production. The release is dated **29 November 2026**. The source project is [UserLevelUp/graph2](https://github.com/UserLevelUp/graph2), on branch `graph/zeta-spiral-versions-20261129`; repository visibility was verified public by the coordinator on that date.

The film is an exploratory and educational instrument. It does not claim a new theorem, a newly invented zeta visualization, or an exact primality detector. Its contribution is the reproducible integration of views and evidence so a visual impression can become a testable question.

## What the scientific graphics show

For `s = σ + it`, with `0 ≤ σ ≤ 1` and `1 ≤ t ≤ 101`, the output surface uses

```
(X, Y, Z) = (Re ζ(s), t, Im ζ(s)).
```

Holding σ fixed gives a curve; joining neighboring sampled curves makes the ribbon-like surface. Its projection can overlap and does not uniquely identify every input. The ribbons are not individual primes. A linked input view in the application preserves the input coordinate σ.

The raw radial distance is `r = sqrt((Re ζ)² + (Im ζ)²) = |ζ|`. Therefore, reaching the output axis requires both components to vanish; crossing only one coordinate plane is insufficient. The optional radial map `r_display = asinh(r)` preserves phase and zeros and has inverse `sinh`, but changes lengths, slopes, and curvature. The camera also stretches axis proportions.

Color encodes `g = |ζ′(s)| = |grad Im ζ(s)|` in the **original input coordinates**, by the Cauchy–Riemann equations. The fixed palette runs from cool to warm over `0 ≤ g ≤ 17.4268371959`. Optional brightness is `0.35 + 0.65 (2/π) atan(g)`. Hue and grayscale are two encodings of the same measured quantity, not independent measurements.

The video mesh uses Δt = 0.25 and Δσ = 0.04, retaining σ = 0.5 and all 29 refined root-height rows. Zero zooms use the finer existing Δt = 0.05 samples. Video geometry updates 12 times per second and is encoded at 24 fps. Root markers and the critical trace are foreground guides. The interactive viewer keeps the denser underlying data, Δσ = 0.02 and Δt = 0.05; its default displayed surface uses Δt = 0.10. These render resolutions are separate from arithmetic precision.

The finite prime comparison is

```
ψ_K(x) = x − log(2π) − ½ log(1 − x⁻²)
         − 2 Re Σ[j=1…K] x^ρ_j / ρ_j.
```

The target is the weighted **prime-power** staircase ψ; at jumps, ψ₀ is the midpoint of its two sides. The paired zero sum uses K = 0, 5, 10, or 29. The reference through 100 contains 25 primes and 10 higher prime powers, verified independently by integer arithmetic. The main plot subtracts x from both curves to expose oscillations; its final zoom shows ψ itself. Arithmetic cutoff x is not zero height t. A finite zero sum can overshoot, and its error need not improve at every point.

## Evidence and scope

- [Output data and validation](../zeta-surface/output-validation.json) record 29 numerical roots, 122 high-precision sample comparisons, Hardy Z sign checks, 52 finite-sum comparisons, and the integer reference checks. These are finite numerical checks, not an interval-certified exhaustive zero census.
- [Mathematical audit](math/audit-notes.md) explains the exact identities, numerical limits, and prior work. [Higher-height probes](math/scale-check.json) compare five σ values at each of t = 101, 500, 1000, and 10000 with 50-digit references. At t = 10000, a summation cutoff N = 5064, with Euler–Maclaurin tail/corrections, gives a maximum observed ζ error of about 4.56 × 10⁻¹⁰ across those five points. This does not validate a complete surface at that height or supply an all-height error bound.
- [Independent Julia validation](math/julia/README.md) uses SpecialFunctions.jl rather than the project's Python evaluator: all 102,051 original grid nodes, 55 derivative probes, and all 29 supplied root candidates passed the recorded tolerances. The maximum grid discrepancy, about 7.07 × 10⁻¹¹, is consistent with the stored export's ten-decimal rounding; it is not a raw evaluator-error measurement. The check covers finite nodes, not the continuum or a complete zero census.
- [Native render validation](renders/validation.json) records durations, dimensions, hashes, and full decoding checks. [Release validation](release/validation.json) checks the assembled video, audio, chapters, and loudness. [Visual review](release/visual-review.json) identifies the final file and sampled frames actually inspected.
- [Media manifest](media-manifest.json) records the archived production inputs and their hashes. A trace-ID occurrence identifies lineage; execution evidence comes from the linked records.

The external RH update is attributed to the [Alpöge announcement](https://alpo.ge/remark.pdf), the [Lean community and Mathlib statement](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) dated 21 November 2026, and [Andrew Sutherland's independent verification record at MIT](https://math.mit.edu/~drew/grh/). The sources report certification of the original formal proof. This project **did not rebuild that proof locally**; inspection of a later pinned condensed source is not a substitute for such a rebuild. The theorem constrains nontrivial zero locations; it neither computes this mesh nor supplies its color rule.

Established visualization and arithmetic sources include [NIST DLMF graphics](https://dlmf.nist.gov/25.3), [Wegert's phase plots](https://arxiv.org/abs/1007.2295), [Stopple's zeta visualizations](https://web.math.ucsb.edu/~stopple/zeta.html), [Belovas and Sabaliauskas on 3D visualization](https://journals.sagepub.com/doi/10.15388/20-INFOR434), [NIST prime-distribution definitions](https://dlmf.nist.gov/25.16), and [Montgomery–Vaughan's explicit formula](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf). The history scenes compare established methods; they do not assert historical firsts.

## Reproduce the scientific clips

Run these commands in PowerShell from the repository root. The tested environment is recorded in [environment.json](../zeta-surface/environment.json): Python 3.14.6, NumPy 2.5.3, SciPy 1.18.1, mpmath 1.4.1, Matplotlib 3.11.2, Pillow 13.0.0, and imageio-ffmpeg 0.6.0. This production used its bundled FFmpeg 7.1 executable. The renderer expects Segoe UI and DejaVu Sans font files in `C:/Windows/Fonts`; install the missing DejaVu fonts or change the font paths and repeat visual QA. The current commands and paths target Windows.

```powershell
python -m venv .artifacts/zeta-surface-venv
.artifacts/zeta-surface-venv/Scripts/python.exe -m pip install -r research/zeta-surface/requirements.txt
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/render.py --stills
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/render_batch.py --ids 01_overview 01b_history 02_geometry 03_coloring 04_zeros 05_compression 06_proof 07_primes 08_scale 09_novelty 10_outro
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/verify_renders.py
```

The existing `surface-data.json`, `output-data.json`, `math/scale-check.json`, `script.json`, and `audio/receipts.json` are sufficient for the silent scientific clips; the original MP3s are unnecessary for this step. `render_batch.py` uses receipt durations and permits at most two rendering workers. For one chapter or a short preview:

```powershell
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/render.py --chapter 04_zeros --duration 12 --out research/zeta-video/renders/zero-preview.mp4
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/render.py --chapter 06_proof --preview --out research/zeta-video/renders/proof-preview.png
```

The scientific frames are deterministic for the recorded inputs, code, fonts, and library versions. Different renderer, font, codec, or platform versions may change rasterization or encoded bytes. The requirements file contains minimum versions, not a lockfile; use the recorded versions when comparing results closely. Validation records hashes of the actual produced files rather than promising universal byte identity.

To recompute the numerical evidence in a separate checkout, run the following before rendering. These commands replace generated data and receipts, so compare the new residuals and source hashes rather than silently treating them as the archived run.

```powershell
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.compute.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.rootchecks.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.outputdata.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/math/scale-check.py
```

The independent Julia check has a pinned environment and does not rewrite the scientific inputs:

```powershell
julia --startup-file=no --project=research/zeta-video/math/julia -e "using Pkg; Pkg.instantiate()"
julia --startup-file=no --project=research/zeta-video/math/julia research/zeta-video/math/julia/main.maths.riemann.video.julia.check.jl
```

## Restore recorded media and assemble

Large/generated media are not all committed to Git. Restore the archived production files, checking their hashes against `media-manifest.json`:

| Required files | Provenance |
| --- | --- |
| `audio/<chapter-id>.mp3`, for all 11 chapter IDs in `script.json` | [Audio receipts](audio/receipts.json): Eleven v4, Leslie, through Runway |
| `renders/runway-intro.mp4` | [Runway receipts](runway-receipts.json), intro task |
| `renders/history-paper.mp4` | Same receipt file, generated paper-study illustration |
| `assets/adobe-378028503.mov` | Separately licensed stokkete / Adobe Stock asset 378028503, Enhanced license |
| `assets/envato-computer.mov` | Separately licensed seventyfourimages / Envato asset 1f7eff1f-19ab-40d8-865c-8560424073ec |
| `app/embedded-window.png` | Observed Graph2 1.2.0 native window used in the outro |
| `renders/<chapter-id>.mp4` | Regenerate using the scientific renderer or restore the archived clips |

The receipts identify provider tasks and local filenames; they are not embedded download credentials or permanent media URLs. When archived generated copies are unavailable, retrieve the recorded outputs through the authorized Runway account using those task IDs. Availability is controlled by the provider. Fresh AI generations may differ in imagery, speech, and duration; they are **not** claimed to reproduce the originals byte for byte. If narration changes, update its measured duration and the 24-fps-rounded chapter duration in `audio/receipts.json`, rerender the affected silent clips, and regenerate the assembly timeline and captions.

The two stock clips require separate permission or licenses from their providers. They are not part of the public source license and their raw files are not redistributed in Git. [Production edits](production-edits.json) records redacted asset provenance and the selected inserts. Checkout/license-confirmation screenshots remain private. Scientific scene reproduction is self-contained and does not require those stock assets; full reproduction of this particular edit does. The earlier generated chalk/computer alternatives remain documented in the Runway receipts but are not the final two inserts.

```powershell
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/assemble.py prepare
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/assemble.py illustrations
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/assemble.py assemble
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-video/assemble.py verify
```

The final file is `release/graph2-zeta-in-color-and-3d.mp4`. Assembly replaces the first ten seconds with a labeled artistic introduction and places three labeled eight-second illustrations inside the history chapter at local times 0, 20, and 40 seconds: generated paper study, Adobe chalkboard footage, and Envato computer footage. These scenes are not archival footage or mathematical evidence; labels distinguish AI generation from licensed stock. The first twelve seconds of the outro display the observed native application. Source-footage audio is discarded. Voice narration is normalized, delayed 0.5 seconds per chapter, and supplied with embedded English captions plus a separate SRT. Caption timing is approximate sentence weighting, not word-aligned transcription. The soundtrack is voice-only, without music.

`assemble.py prepare` regenerates publication metadata and resets its preparation status; it does not upload or publish. Current upload status and any verified public link belong in `publication.json`, not an inferred URL. A successful local assembly does not establish a successful YouTube upload.

## Explore in the Windows application

**Graph2 1.2.0 hosts the zeta lab inside the native Windows application using embedded WebView2.** It does not require launching an external browser for the tour. Use the **Zeta 3D surface** button or **Zeta video tour** guide to inspect the actual output ribbon, raw scale, a zero neighborhood, the prime comparison, and the evidence panel.

```powershell
dotnet build windows-app/main.app.windows.winforms.csproj -c Release -o .artifacts/zeta-video-app-embedded
.artifacts/zeta-video-app-embedded/Graph2.exe --zeta-surface-lab
.artifacts/zeta-video-app-embedded/Graph2.exe --zeta-video-tour
```

The build targets .NET 10 for Windows and uses the WebView2 runtime. [Final embedded runtime evidence](app/main.app.windows.zeta.embedded.runtime.final.json) records successful local-page loading, a visible WebGL canvas, and all five preset states in version 1.2.0. [Packaging evidence](app/main.app.windows.zeta.embedded.package.json) records the final build. The coordinator separately observed the native window and graph; this is not a claim that every native button was manually activated. The older `app/README.md` and `app/build-info.json` describe the historical 1.1.0 external-browser build; use [the current embedded capsule](app/main.app.windows.zeta.embedded.current.md) for the updated workflow. The native watch-video button uses `windows-app/zeta-video-link.json`; it stays disabled until a verified publication URL is configured.

## Coordination and trace lineage

The principal lanes are `graph.riemann.video.production`, `graph.riemann.video.math.audit`, `graph.riemann.video.animation`, `graph.riemann.video.app.embedded`, and `graph.riemann.video.production.visual_review`. Production receipts, bounded worker updates, and review outcomes are under `coordination/`, with the current Recur/Eventness capsule at the project level. Gemini Hydrogen supplied recorded reviews through Antigravity. The Carbon attempt timed out and is not credited as a completed review. No filename, trace occurrence, or attractive frame is itself evidence that a mathematical proof or external publication succeeded.
