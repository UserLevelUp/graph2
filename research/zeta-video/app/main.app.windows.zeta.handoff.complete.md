publish: graph.riemann.video.app.handoff
consumer: graph.riemann.video.app.acceptance

# Native app release handoff

The app Warp is complete: preview, confirm and live progress receipts are
`main.app.windows.zeta.gate.*.json`. Evidence mode is declared, with actual
runtime and native observations bound by the acceptance receipt. Historical
1.1.0 external-browser and earlier embedded receipts were preserved.

Release ZIP: `.artifacts/releases/20261129T151540309Z/Graph2-v1.2.0-win-x64.zip`

SHA256: `d3351b2ac463b828eae935cbebeb699275dd251ec0955def9ea401646f8a2003`

Size: 22,260,397 bytes. Version: 1.2.0 plus source base commit785d2f0. The final
packaging/config/evidence commit belongs to the coordinator; no worker commit,
push or GitHub release publication was performed. Public source exists on main
and the preserved feature branch. Video: https://youtu.be/3QHGlRLvFTw.

The release requires .NET 10 Windows Desktop Runtime x64 and Edge WebView2.
All five actual released viewer presets passed. Root observed the same released
native app, which was left open as PID2420. Manual CUA button activation remains
unverified because automation input did not change state; this is not concealed
by the successful app-owned runtime checks.

New current inventory: `main.app.windows.zeta.source-inventory.current.json`.
It fingerprints Windows source, bundled HTML, help, builder and third-party
licenses. The packaged manifest separately fingerprints every release file.
No source raw production media, logs or private prompts are included in the ZIP.

The updated README is current. Its prior version was copied to
`main.app.windows.zeta.browser-attempt.historical.md` to preserve the chronology.
