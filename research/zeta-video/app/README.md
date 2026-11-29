# Graph2 1.2.0: native Windows zeta tour

defines: graph.riemann.video.app
consumer: graph.riemann.video.math.audit
consumer: graph.riemann.video.math.julia
publish: graph.riemann.video.app.release

Graph2 opens its interactive zeta lab **inside a native Windows window**, using
WinForms and WebView2. The existing **Zeta 3D surface** button remains available;
**Zeta video tour** adds actual-output, raw-scale, first-zero, prime-comparison
and evidence presets. Source links and the video also open inside the app.

The [public project](https://github.com/UserLevelUp/graph2) contains the source,
numerical data, reproducible checks and video-generation code. Public source
commit `785d2f034d0927ae08b3b20eac0587e294a6ef9c` was pushed to `main` and
`graph/zeta-spiral-versions-20261129`; the coordinator's
[public-source receipt](../release/public-source.json) records this separately
from subsequent release packaging. The video is published at
<https://youtu.be/3QHGlRLvFTw>. The coordinator observed YouTube Studio's
publication confirmation; `../release/youtube-published.png` records it.
Configuring a URL does not itself prove public availability.

## Run the packaged app

Extract the entire `Graph2-v1.2.0-win-x64.zip` before running `Graph2.exe`.
The framework-dependent package requires the **.NET 10 Windows Desktop Runtime
x64** and **Microsoft Edge WebView2 Runtime**. Keep the accompanying DLLs,
`zeta-video-link.json`, and `research` directory together. No Python or Julia is
needed to use the bundled graph. Scientific data and help load from the local
self-contained HTML; viewing YouTube or GitHub needs a network connection.

```powershell
.\Graph2.exe --zeta-video-tour
.\Graph2.exe --zeta-surface-lab output
.\Graph2.exe --zeta-surface-lab zeros
```

The ZIP is a separate build artifact; its preparation does not publish a GitHub
release. [The release builder](main.app.windows.zeta.release.ps1) creates fresh
staging, checks the actual released executable, records hashes and builds a ZIP.
The final output path and checksum are in `main.app.windows.zeta.release.json`.

## Build and verify

From the repository root, with the .NET 10 SDK installed:

```powershell
dotnet build windows-app/main.app.windows.winforms.csproj -c Release -o .artifacts/zeta-video-app-embedded
powershell -NoProfile -ExecutionPolicy Bypass -File research/zeta-video/app/main.app.windows.zeta.release.ps1
```

The release script uses `dotnet publish -r win-x64 --self-contained false`.
It requires the real assigned YouTube URL in the config, runs
`--zeta-tour-info` and `--zeta-viewer-smoke`, verifies packaged source assets,
then archives the publish output with licenses and a file manifest. Receipts,
logs and screenshots stay outside the ZIP. Separate production MP4/MP3/WAV,
raw prompts and source code are not copied into it. The self-contained viewer
retains its existing embedded scientific rotating-study assets.

## Evidence and limits

Earlier embedded runtime checks loaded the packaged HTML with WebView2
158.0.4370.45, observed DOMContentLoaded and a WebGL canvas, and passed all five
presets. Root also observed the native window and toolbar. Native CUA input did
not change state, so this is **not** a claim that manual button activation was
verified. App-owned runtime checks and source wiring are separate evidence.
The final release rerun passed all five checks and is recorded in
`main.app.windows.zeta.release.runtime.json`. Its publish build succeeded with
six pre-existing unused-field warnings and no errors. The ZIP is 22,260,397
bytes; SHA256: `d3351b2ac463b828eae935cbebeb699275dd251ec0955def9ea401646f8a2003`.

The interactive numerical grid uses sigma step .02 and t step .05; its default
surface display uses .10 in t. The video renderer uses sigma step .04 plus .5,
t step .25, and all 29 refined zero-height rows. The independently checked
original data remain unchanged. Julia checks all 102,051 stored grid nodes,
55 derivative probes and 29 supplied zero candidates; these are floating-point
checks, not an interval proof. Higher-height experiments are sparse probes
through t=10000, not a full surface or a guarantee at every height.

See [the mathematical audit](../math/audit-notes.md),
[independent Julia check](../math/julia/README.md), and packaged help for exact
identities, sampling limits and prior work. The graph is an exploratory tool;
it does not create a new RH proof or an instant prime detector.

## Historical receipts

The [initial browser-based implementation](main.app.windows.zeta.browser-attempt.historical.md)
and its 1.1.0 receipts are preserved. The user then required in-app rendering;
the [embedded implementation capsule](main.app.windows.zeta.embedded.current.md)
records that correction and earlier 1.2.0 checks. Those historical receipts were
not rewritten to imply later tests or publication. Current source inventory,
release manifests and final acceptance are separate, timestamped artifacts.
