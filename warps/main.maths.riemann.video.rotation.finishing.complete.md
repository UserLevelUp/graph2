<!-- recur-trace-v1
defines: graph.riemann.video.rotation.finishing
consumer: graph.riemann.video.rotation.production
consumer: graph.riemann.video.rotation.revision.stationary_pivots
publish: graph.riemann.video.rotation.finishing.validation
publish: graph.riemann.video.rotation.production.publish
-->
# Edition 2 finishing and publication

Authorized: review the Gemini movie, edit if needed, add subtle transition sound,
and publish a separate YouTube video. Edition 1 and accepted historical receipts
remain untouched. Coordination is single-threaded through this Recur Warp.

Baseline: `research/zeta-video-rotation/release/graph2-zeta-rotation-in-color-and-3d.mp4`,
SHA-256 `0ac1b224df30c1c984bcafc79882f4a909ead2b336641e4bc9a3ef78b1271838`,
verified directly against the supplied handoff. Source duration 811.9167 seconds,
14 chapters. Existing production acceptance covers local assembly, not publication.

Review: inspected the 20-frame contact sheet and complete narration; external
proof attribution checked directly against the Alpoge announcement, Lean community
statement, and MIT verification page on 2026-11-29. No local formal-proof rebuild.

Corrections: qualify phase rotation direction across the low-height interval;
Speiser excludes all derivative zeros in the open left half-strip. A two-turn
local difference is the simple derivative-zero case (nonzero second derivative).
Revise those two narration chapters and right-side panels, keep chapter timing,
and regenerate matching approximate captions. Add quiet synthesized airy cues at
chapter boundaries, tapering before speech starts. Preserve the supplied master.

Finish script: `research/zeta-video-rotation/finish.py`. Final evidence belongs in
`research/zeta-video-rotation/release/finished/`. Publication remains pending until
the separate YouTube upload and its settings are observed in Studio.

## Observed completion

Published: https://youtu.be/YTLX0il9wKI. YouTube Studio showed Video published; copyright and Community Guidelines checks both reported No issues found. English subtitles, 14 chapters, thumbnail, Education category and AI disclosure saved.

Final cut SHA-256: `641b0811cb2a9e17c277045ad2f7363ca4ab58c9af93b073c975675a71136450`. Full audio/video decode passed; 19486 frames at 24 fps; audio -16.02 LUFS and -1.59 dBTP. Evidence: `research/zeta-video-rotation/release/finished/validation.json` and `publication-receipt.json`. Original Gemini master and Edition 1 receipt hashes unchanged. Source pushed to main and saved version branch.
