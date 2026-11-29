publish: graph.riemann.video.app.embedded
consumer: graph.riemann.video.app.embedded.runtime
consumer: graph.riemann.video.app.native.qa

# Embedded viewer implementation and evidence

The user's correction requires the scientific lab to remain inside Graph2. The
previous external-browser launch is replaced with `ZetaSurfaceViewer`, a native
WinForms window using Microsoft.Web.WebView2 1.0.4370.26. Main surface controls,
tour presets and the CLI use the same host. Popup requests and source/video links
stay inside the application. The CLI keeps a WinForms message loop alive.

The implementation defines and publishes `graph.riemann.video.app.embedded` in
`main.app.windows.riemann.surface.viewer.cs`. The launcher consumes that ID.
`main.app.windows.riemann.surface.viewer.smoke.cs` publishes the separate runtime
evidence ID. Recur's scoped trace query recognizes these roles; role presence is
not runtime proof.

Actual WebView2 runtime 158.0.4370.45 successfully loaded the packaged document,
fired DOMContentLoaded, rendered a WebGL canvas, and completed all five preset
state checks. `main.app.windows.zeta.embedded.runtime.json` and its PNG preview
record that run. Native CUA input/appearance verification remains a separate root
coordinator check. No parent Warp acceptance is asserted here.

Build output: `.artifacts/zeta-video-app-embedded/Graph2.exe`, version 1.2.0 with
the source base commit embedded by the SDK. Final publication URL remains unset.
The mathematical data were not changed. Earlier package and browser receipts
remain historical evidence with their original scope and hashes.

Final rebuild and packaging: `main.app.windows.zeta.embedded.final.build.log`
records 0 warnings and 0 errors. The final runtime rerun again passed all five
presets (`main.app.windows.zeta.embedded.runtime.final.json`). The package receipt
is `main.app.windows.zeta.embedded.package.json`; original scientific-data hashes
remain unchanged. Root observed the native window, toolbar and actual WebGL
graph (`embedded-window.png`). Native CUA input did not change state, so successful
native button activation is not claimed; actual runtime state checks and source
wiring are separate evidence.

`main.app.windows.zeta.public-source.json` lists candidate source/receipt files
and verifies there are no unignored changed files above 50 MiB and no new branch
objects above GitHub's 100 MiB limit. Production media/logs/caches are excluded by
the coordinator's scoped ignore file. No worker staging, commit or push occurred.

Next: root acceptance, final package fingerprints after the source commit, and
exact published-video URL configuration when available.
