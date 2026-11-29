# Graph2 Windows video-tour integration

**Historical implementation note:** the browser-launch workflow below records
the initial 1.1.0 attempt. The user subsequently required all views inside the
Windows app. Current 1.2.0 behavior and actual embedded-runtime evidence are in
[the embedded current capsule](main.app.windows.zeta.embedded.current.md).
The original receipts remain unchanged so their scope and hashes stay auditable.

consumer: graph.riemann.video.math.audit
defines: graph.riemann.video.app
publish: graph.riemann.video.app.verification

The Windows app adds **Zeta video tour**, a native guide opening five direct browser presets: actual ribbon, raw scale, first-zero neighborhood, prime comparison, and evidence. The existing **Zeta 3D surface** button and previous geometry modes remain available. The executable is `.artifacts/zeta-video-app/Graph2.exe` and reports its assembly informational version in the guide.

## Build check

`dotnet build windows-app/main.app.windows.winforms.csproj -c Release -o .artifacts/zeta-video-app` succeeded. The initial full compile had six existing unused-field warnings and no errors. The final incremental packaging build had no errors; `build.log` records it. `build-info.json` records the executable's actual asset discovery, version, and generated preset URIs.

## Preset check

`node research/zeta-video/app/check-presets.cjs` passes. It checks all five view states, invalid preset rejection, serialized requests, unchanged numerical inputs, and inclusion of the guided JS in the generated viewer. This is a contract-level state check, not browser/WebGL QA. `preset-checks.json` records its scope.

## Packaging and data check

`package-checks.json` verifies that packaged HTML, help, and video-link configuration match their sources byte for byte. It also checks that the original surface JSON, numerical array, and actual-output JSON retain their previous hashes. No numerical data were recomputed or changed. `viewer-generation.json` records the renderer's source and output hashes, including the new guided-video script and help page.

## Native and browser check

The root coordinator performs and records native-dialog and browser verification separately. This report does not claim those checks were already completed. Launch `Graph2.exe --zeta-video-tour`, then select a preset; alternatively use `Graph2.exe --zeta-surface-lab zeros`. Hash URLs also work for the self-contained HTML, for example `#tour=primes`.

## Publication link

After the final video is published and verified, set `videoUrl` in `windows-app/zeta-video-link.json` to its exact HTTPS YouTube URL and rebuild/repackage. The native watch button stays disabled when that value is blank or invalid. The same JSON is read beside the executable at dialog creation. No placeholder link is published as a real video.

## Resolution and evidence

The interactive viewer retains sigma step .02 and t step .05; its default surface uses .10 in t. The explainer renderer uses sigma step .04 plus .5, t step .25, and all 29 refined root-height rows. This difference is disclosed in the native tour's browser evidence panel and packaged help. Higher-height evidence consists of 20 isolated probes through t=10000 and two known-root neighborhoods; the interactive surface remains t=1–101.

## Narration audit

The script was reviewed against the mathematical audit. The coordinator accepted two precision edits: the human researcher announced the proof while working with Claude; the scale experiment increases the summation **cutoff** N, which includes a separate Euler–Maclaurin tail/corrections. All numerical claims in that reviewed script matched the recorded evidence.
