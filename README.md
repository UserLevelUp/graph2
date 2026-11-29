# Graph2

A Windows graphing application with an interactive, colorized exploration of the Riemann zeta function. The zeta lab runs inside the Windows application using WebView2.

Watch the **[9-minute narrated tour on YouTube](https://youtu.be/3QHGlRLvFTw)**: *A New Perspective on the Riemann Hypothesis: Zeta in Color and 3D*. It includes English captions, chapters, sources, and AI/stock-media disclosures.

The current experiment samples `s = σ + it` over `0 ≤ σ ≤ 1`, `1 ≤ t ≤ 101`. It provides both an imaginary-height surface and a complex-output ribbon view, derivative colors, reversible radial compression, linked input coordinates, zero inspections, and a finite prime-power comparison.

This is exploratory visualization and numerical validation. It does not claim a new theorem, an exact primality detector, or a new proof of the Riemann Hypothesis. External mathematical results are attributed separately from this project's computations.

## Run the Windows app

Download the [Graph2 1.2.0 Windows x64 package](https://github.com/UserLevelUp/graph2/releases/tag/v1.2.0), extract it, and run `Graph2.exe`. It requires the .NET 10 Desktop Runtime (x64) and Microsoft Edge WebView2 Runtime.

To build from source instead, install the .NET 10 SDK and WebView2 Runtime, then run:

```powershell
dotnet run --project windows-app/main.app.windows.winforms.csproj -- --zeta-surface-lab
```

The checked-in HTML contains the recorded data, so viewing the lab does not require Python, Julia, or a local web server. Use **Zeta video tour** in the main app to open the guided presets. See the [Windows guide](windows-app/main.app.windows.guide.md).

## Reproduce and check

- [Scientific implementation and data](research/zeta-surface/README.md)
- [Video, equations, attribution, and production methods](research/zeta-video/README.md)
- [Independent Julia checks](research/zeta-video/math/julia/README.md)

Julia checks use a pinned environment and an independent zeta implementation. They compare the complete stored grid, selected derivatives, and candidate-zero residuals. Reported grid differences include the data's decimal serialization. These checks are numerical, not interval-certified completeness or proof checking.

```powershell
julia --project=research/zeta-video/math/julia -e 'using Pkg; Pkg.instantiate()'
julia --project=research/zeta-video/math/julia research/zeta-video/math/julia/main.maths.riemann.video.julia.check.jl
```

## Credits and media

Mark Noon, independent researcher, guided the exploration and is the human co-creator. AI tools assisted implementation, numerical analysis, writing, narration, and video production. Scientific images are rendered from recorded numerical values; illustrative generated scenes and licensed stock footage are identified separately.

The Windows application carries its [MIT license](windows-app/main.app.windows.license.txt). Third-party stock footage is not included in the source repository or covered by that license. Media provenance and reproduction limits are documented with the video.
