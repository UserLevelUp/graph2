<!-- recur-trace-v1
defines: graph.riemann.video.coordination.handoff
consumer: graph.riemann.video.math.carbon
consumer: graph.riemann.video.animation.hydrogen
consumer: graph.riemann.video.app
-->
# Worker and published-video handoff

Published on 29 November 2026: https://youtu.be/3QHGlRLvFTw. The final
production acceptance is backed by release/production-acceptance.json and
the observed YouTube confirmation in release/publication-receipt.json.
The frozen MP4, description, captions and thumbnail were not changed after
upload. Root owns the final source/documentation commit and app distribution.

Actual host: Antigravity CLI `agy` 1.5.14, discovered at
C:/ProgramData/chocolatey/bin/agy.exe. Its live catalog includes the selected
Gemini Carbon and Hydrogen medium model IDs. Catalog stdout is retained in
antigravity-model-catalog.txt. No upgrade was needed to run it.

Gemini Hydrogen through Antigravity returned two reviews. The second inspected
the narration snapshot and reports inspection of four renderer stills. It
identified actionable narration/visual synchronization issues already sent
to the root coordinator: detrended psi-minus-x chart narration, early radial
compression labeling, missing gradient/legend glyphs, and hue/gray timing.

Gemini Carbon through Antigravity was attempted twice. Each was bounded by
the host's 170-second print deadline; both returned exit 3 with no report,
DEADLINE_EXCEEDED, and retryable=false. Retries stopped. No Carbon scientific
approval is claimed. See each stderr.txt and status.json, and reviews.json.

The script snapshot is script-review-input.json. A review applies to that
version and the inspected stills, not automatically to later narration or a
finished movie. Root owns final math review, media, UI QA, and publication.

The four new bubbles are main.maths.riemann.video.math, .animation, .production
and .app. All four final gates are accepted. Production completion binds the
published video to its observed evidence; app acceptance has its own recorded
build/runtime evidence. Earlier bubbles are untouched. Preview
and confirm each completion only against its real evidence file, using:

    recur-warp complete <warp> slice-final --attempt-id <unique-attempt> --result-hash <sha256> --evidence acceptance=<evidence-path> -d C:/src/graph2 --json

Add --confirm only after inspecting the preview and verifying the evidence.

The durable Eventness topic is graph.riemann.video.reviews, filter
graph.riemann.video.**, eventness directory research/zeta-video/coordination/eventness.
Coordinator, carbon and hydrogen subscriptions were created and drained.
Future bounded reviews drain notifications before launching. The adapter
explicitly launches actual workers; topic subscriptions alone do not do so.

    recur-watch topic drain graph.riemann.video.reviews --id coordinator --max-events 20 --confirm -d C:/src/graph2 --json

No host review process remains intentionally active after the four attempts.
Root performed the actual publishing and Git operations. This worker records
publication evidence and production acceptance without claiming the UI action.
