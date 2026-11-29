# Graph2 for Windows

The WinForms app includes the graphing window, prime-phase experiments, and
Riemann zeta visualizations from [Graphics](https://github.com/UserLevelUp/Graphics)
at commit `dd41a2377a831490bcd20b6c3799097549e2ce5b`. The original MIT
license is in `main.app.windows.license.txt`.

Open `main.app.windows.solution.slnx` in Visual Studio with the .NET desktop
development workload, or run from the repository root with the .NET 10 SDK:

```powershell
dotnet run --project .\windows-app\main.app.windows.winforms.csproj
```

Add `-- --prime-lab`, `-- --prime-quadrant-lab`, `-- --zero-lab`,
`-- --switch-lab`, or `-- --continuation-lab` to open a specific lab.

The **Zeta 3D surface** button opens the zeta geometry lab inside a Graph2
Windows window. The equivalent command is:

```powershell
dotnet run --project .\windows-app\main.app.windows.winforms.csproj -- --zeta-surface-lab
```

The **Zeta video tour** button opens a native guide with direct links to the
actual ribbon, raw scale, first-zero neighborhood, prime comparison, and
evidence panel. It shows the version embedded in the app build. Launch it with
`--zeta-video-tour`, or open a specific in-app preset with
`--zeta-surface-lab output` (also `raw`, `zeros`, `primes`, or `evidence`).
The existing **Zeta 3D surface** button and earlier geometry modes remain available.

The final video link comes from `zeta-video-link.json` beside the executable.
Set `videoUrl` to the verified HTTPS YouTube URL after publication and rebuild
to package it; an empty or invalid value disables the watch button. No network
request is made merely by opening the tour. `--zeta-tour-info <output.json>`
exports the actual build version, packaged HTML path and preset URLs without
opening a viewer.

The default WebGL view draws actual complex outputs `(Re(zeta), t, Im(zeta))`,
with optional invertible radial asinh compression. Other modes retain the filled
prescribed spiral and the original `(Re(s), Im(s), Im(zeta(s)))` surface. A synchronized
colored input plane defaults to `x=Re(s)` with the critical line at `1/2`;
optional centered coordinates mark `u=Re(s)-1/2` at `-1/2,0,+1/2`. Optional views show
the actual lifted zeta trajectory and a prescribed outline cone. Every view
offers derivative hue, hue plus grayscale, and grayscale only. Graph2 embeds the
WebGL lab with WinForms WebView2; it does not launch a separate browser. The
self-contained HTML artifact is at
`research/zeta-surface/zeta-surface.html`. Follow
[`research/zeta-surface/README.md`](../research/zeta-surface/README.md) to generate
or update the data and viewer. Ordinary app builds do not require Python or the
generated HTML. When that HTML exists before the build, it is copied into the
output and publish directories. A missing artifact produces generation guidance
instead of attempting to install dependencies or compute data at launch.

The installed Microsoft Edge WebView2 Runtime supplies the embedded rendering
engine. Runtime data are stored under `%LOCALAPPDATA%/UserLevelUp/Graph2/WebView2`.
Source/help links and popup requests stay inside the app, with native ribbon,
raw scale, zero, prime and evidence controls available above the content.
If the runtime is missing, the app shows an initialization error and recovery
guidance rather than opening an external browser. `--zeta-viewer-smoke <report.json>`
runs the packaged page in the actual embedded engine, checks its five preset
states and WebGL canvas, saves a preview, and exits. This is an app integration
check; it does not replace native input/appearance QA.

The 3D lab colors by the gradient magnitude of `Im(zeta)`, independently of the
original graph window's directional slope hues. In the original imaginary-height
surface, the `z = 0` intersection marks `Im(zeta) = 0`; a zeta zero also requires
`Re(zeta) = 0`. In actual-output mode, both components vanish on the vertical
output axis, while the linked input panel retains sigma.

The packaged [tour guide](../research/zeta-surface/guided-video-help.html)
explains the checks and sampling differences. Interactive data have sigma step
.02 and t step .05 (default surface .10); the explainer mesh uses sigma step
.04 plus .5, t step .25, and all refined root-height rows. The high-height audit
checks 20 isolated points through t=10000; the live graph remains t=1–101.

Search the app source without including generated build files:

```powershell
recur tree main.app.windows -d .\windows-app
recur files 'main.app.windows.primes.**' -d .\windows-app --ext .cs
recur files 'main.app.windows.riemann.**' -d .\windows-app --ext .cs
```

For a repository-wide tree that includes the solution but excludes build
outputs, use `git ls-files | recur tree main --stdin`. The filenames use
`main.*` for discovery; existing `graph.*` trace IDs and export formats
are unchanged.
