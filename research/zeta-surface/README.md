<!-- recur-trace-v1
consumer: graph.riemann.surface
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.viewer
-->
# Graph2: zeta geometry and the filled critical strip

Open **Zeta 3D surface** in Graph2. The lab stays inside the Windows application
using an embedded WinForms WebView2 control. The packaged HTML contains its data
and Plotly runtime and works offline; it makes no server calls to calculate
zeta. **Zeta video tour** opens direct presets and evidence in the same native
host. See [the current guide](guided-video-help.html) for the actual-output mode,
zero checks, prime comparison and resolution differences from the video.

The current default is the actual output surface `(Re ζ, t, Im ζ)`, with optional
zero-preserving radial asinh compression. A linked input plane retains σ. The
following prescribed-strip mode is an earlier view, preserved in the selector.

The prescribed-strip view wraps the **whole input strip** into a filled twisting ribbon.
Write `u = sigma - 1/2`, `R = t/20`, and `phi = 2*pi*(t-1)/10`. Its coordinates are
`(X,Y,Z) = (2*R*u*cos(phi), t, 2*R*u*sin(phi))`. All 51 sigma columns are used.
The colored input plane defaults to the original `x=sigma` coordinate, with
the critical line visibly at **x=1/2**. The Input x-y only mode expands this
plane. An optional centered-coordinate selector shows literal lines at
`u=-1/2,0,+1/2`; these correspond to `sigma=0,1/2,1`. Gold and lavender ribbon edges carry the two
boundary lines into 3D. The entire sheet receives color and grayscale, not just
its perimeter. This is a two-dimensional sheet embedded in 3D, not a filled
three-dimensional volume.

The spiral is a chosen, reversible arrangement of the input coordinates; it is
not a claim that the zeta output forms a cone. The center contains the whole
critical line, including its nonzero values. Both Re(zeta) and Im(zeta) must
vanish to give a zero. White and mint contours show those two conditions across
the full strip; their numerical intersections are candidates, not certificates.
The 29 marked roots are independently refined known critical-line zeros, not
an exhaustive search for off-line roots. Mirroring `sigma` to `1-sigma` exchanges
radial sides, but does not imply equal zeta values or colors.

The original surface remains available as `(sigma, t, Im(zeta(sigma+i*t)))`, with sigma in `[0,1]` and
t in `[1,101]`. Color encodes the magnitude of the height gradient, `|zeta'|`,
on one fixed continuous blue-to-red scale. Re(zeta) is retained in the data and
hover readout. One real height does not encode all four real dimensions of
`(s,zeta(s))`; this is exactly the requested imaginary-height surface.

## Explore

- Choose **Filled critical strip**, **Input x-y plane**, **Imaginary-height surface**, **Actual zeta
  winding curve**, or **Outline cone**. The winding curve uses
  `(1/2+Re(zeta(1/2+it)), t, Im(zeta(1/2+it)))`. Its radius really is `|zeta|`.
  The outline cone is a prescribed radius/angle with critical-line zeta colors;
  its pink markers lie on the spiral at zero parameters rather than on its axis.
- The input plane uses the same global color scale as the 3D plot and the same
  selected t window. It complements the 3D view; it does not replace its geometry.
- Choose hue plus grayscale, hue only, or grayscale only. With `g=|zeta'|`,
  brightness is `b=.35+.65*(2/pi)*atan(g)`. Combined mode multiplies each sRGB
  channel of the slope palette by `b`; it is independent of camera lighting.
  Hue and brightness are redundant encodings of g. Combined perceived brightness
  need not increase monotonically because hue also matters; gray-only is monotone.
  The same 256-stop palettes are used by WebGL and scientific exports.
- Hue only is the default. White/mint zero contours are off by default so their
  many lines do not obscure the multicolor field. Enable them to inspect the
  two separate zero conditions. Pink root markers remain visible.
- **Numerical checks** opens the independent root-count and symmetry results.
  **Inspect a nonzero axis point** shows a counterexample at sigma=1/2,
  t approximately 17.8456, where |zeta| is approximately 2.34018.
- Front, side, top, and perspective cameras inspect the same 3D mesh. The top
  camera does not replace the underlying surface with a heatmap.
- Play the full-range rotating video, drag the live surface to orbit, scroll to
  zoom, or select a smaller t-window. Video playback is embedded in the offline HTML.
- Pink points mark 29 numerical zeta zeros. White curves show Im(zeta)=0;
  many white-curve points are not zeta zeros.
- Enable the mint Re(zeta)=0 curves to see the two zero conditions meet.
- Near-zero samples use the explicitly selected threshold `|zeta| < 0.1`.
  This is an exploratory neighborhood, not a certified root inclusion test.
- Lime diamonds identify five located stationary saddles of the height,
  where zeta' is approximately zero while zeta is nonzero.
- Sectional ridge/valley overlays use `Re(zeta')=0`, classified by the sign
  of `-Im(zeta'')`. These are t-section extrema, not full surface maxima/minima.
- Rapid curvature change highlights the top 1% of sampled `|grad K|`.

All gradients and curvatures use the original numerical coordinates. Display
axes are stretched because a unit-wide strip is 100 units long. Apparent
angles in a screenshot therefore are not measurements of the original slope.
The original two-dimensional Graph2 slope palette remains unchanged; this lab
uses gradient magnitude and a new continuous palette appropriate to a surface.

## Files

| File | Purpose |
| --- | --- |
| `zeta-surface.html` | Self-contained interactive WebGL lab |
| `zeta-strip-perspective.png`, `zeta-strip-detail.png` | Filled full-strip views |
| `zeta-strip-rotation.mp4` | Rotating filled strip, 12 seconds |
| `zeta-winding-*.png`, `zeta-winding-rotation.mp4` | Actual critical-line output trajectory |
| `zeta-cone-perspective.png`, `zeta-cone-rotation.mp4` | Chosen outline cone with zeta-derived colors |
| `curve-verification.json` | Reversible mapping, palette assignment and trace-construction checks |
| `geometry-review.json` | Follow-up integration observations and artifact hashes |
| `root-checks.json`, `zeta-root-checks.png` | Independent full-strip root discovery and boundary winding |
| `symmetry-checks.json`, `zeta-symmetry-checks.png` | Completed-zeta reflection diagnostics |
| `zeta-rotation.mp4` | 12-second rotating perspective, 1280x800, 12 fps |
| `zeta-camera-overview.png` | Four camera views together |
| `zeta-front.png`, `zeta-side.png`, `zeta-top.png`, `zeta-perspective.png` | Separate camera images |
| `zeta-detail.png` | Closer view of t=12..28 |
| `surface.npz` | Full-precision complex values, derivatives and geometry |
| `surface-data.json` | Browser arrays, contour vertices, zero markers, features |
| `validation.json` | Accuracy, convergence and interpolation observations |
| `findings.json` | Numerical locations and feature statistics |
| `render-manifest.json` | Hashes and display-resolution information |
| `main.maths.riemann.surface.analysis.md` | Mathematical interpretation and observed structures |

## Reproduce (PowerShell, repository root)

```powershell
python -m venv .artifacts/zeta-surface-venv
.artifacts/zeta-surface-venv/Scripts/python.exe -m pip install -r research/zeta-surface/requirements.txt
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.compute.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.winding.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.cone.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.strip.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.rootchecks.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.symmetry.py
.artifacts/zeta-surface-venv/Scripts/python.exe research/zeta-surface/main.maths.riemann.surface.render.py
node research/zeta-surface/main.maths.riemann.surface.curves.test.cjs
dotnet build windows-app/main.app.windows.winforms.csproj -c Release
dotnet run --project windows-app/main.app.windows.winforms.csproj -c Release -- --zeta-surface-lab
```

Use `--skip-video` for static views and HTML, or `--html-only` to refresh the
browser lab. Regenerate all outputs after changing the numerical dataset;
HTML-only regeneration is for viewer changes with the same dataset. The final
manifest catalogs existing output files, not a claim that each was regenerated
by an HTML-only invocation. The renderer uses Matplotlib for scientific images
and FFmpeg through `imageio-ffmpeg` for the MP4.

The computed mesh has 51 x 2001 = 102,051 points, with delta sigma=.02 and
delta t=.05. Default interactive/static rendering uses every other t row
(delta t=.10); the Full mesh switch displays all computed points. The rotating
MP4 uses delta t=.25 for rendering speed. No interpolation is asserted to be
exact. Manual browser orbit speed depends on the GPU and selected mesh/window.

Continuous Plotly scene reconstruction proved unstable in the embedded browser
during QA. Automated orbit therefore uses the exported video; manual orbit and
explicit camera changes remain live WebGL interactions. This avoids repeatedly
rebuilding GPU geometry on an animation timer.

The WebGL renderer uses depth occlusion. Static image/video contours and zero
markers are explicitly foreground annotation guides so they remain readable;
their coordinates are unchanged, but annotations can remain visible through
the sheet. This distinction is stated in the image footer. Line-only winding
and cone views use delta t=.05 plus the 29 independently refined zero parameters.
Their source derivatives are not the geometric slope of a prescribed cone.

The initial accepted review remains a historical receipt in `integration-review.json`.
Its initial renderer and manifest are preserved under `history/initial-render/`.
Current follow-up evidence is in `geometry-review.json` and the current manifests.

## What the numerical checks found

Full-strip cell scans at delta t=.1 and .05 found 29 candidate cells. An even
52-node sigma grid puts sigma=1/2 inside a cell instead of on a cell edge.
Unconstrained complex refinement began at asymmetric interior points, not on
the critical line and not from the existing root labels. All 29 resulting
roots matched the previous labels after discovery; the largest double-precision
sigma deviation was 3.25e-13. Independent 55-digit refinement gave a largest
reported residual below 3.18e-60. These are numerical residuals, not interval
enclosures or exact equality proofs.

The counterclockwise boundary of the entire rectangle gave 29 phase turns
at steps .1, .05, .025 and .0125. A separate trapezoidal zeta'/z contour
integral converged toward 29. This agreement is useful finite numerical
evidence; sampled phase unwrapping does not certify the whole boundary.

For xi(s)=s(s-1)*pi^(-s/2)*Gamma(s/2)*zeta(s)/2, the known functional equation
implies xi(1-sigma+it)=conjugate(xi(sigma+it)). The full 102,051-point grid
matched this identity with maximum pair-relative residual 2.61e-11, and 40
independent 50-digit references checked the evaluation. Raw zeta magnitudes
and derivative colors need not mirror in the same way. See the primary
[NIST reflection formulas](https://dlmf.nist.gov/25.4) and
[critical-line/zero discussion](https://dlmf.nist.gov/25.10).

No new theorem, primality detector, or RH proof is claimed. The reusable
contribution here is the reproducible visualization and the checks linked to it.

This is a geometric visualization experiment. It is not an RH proof,
exhaustive root certification, or claim of a newly discovered zeta structure.
