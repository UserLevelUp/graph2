<!-- recur-trace-v1
defines: graph.riemann.video.rotation.animation
publish: graph.riemann.video.rotation.animation.acceptance
consumer: graph.riemann.video.rotation.baseline
consumer: graph.riemann.video.rotation.math
consumer: graph.riemann.video.rotation.production.script
consumer: graph.riemann.video.rotation.animation.validation
consumer: graph.riemann.video.rotation.production.visual_review
consumer: graph.riemann.surface.outputdata
-->
# Video 2 scientific animation & rotation scenes — complete

Both `slice-0` (`baseline`) and `slice-final` (`acceptance`) of `main.maths.riemann.video.rotation.animation` are accepted:
- Acceptance receipt: `research/zeta-video-rotation/renders/animation-acceptance.json` (`66a239c029928cc9549e7671fabca238fb470cd9cb262248aa404ca5b9ecb735`), followed by turntable/equation revision receipt `research/zeta-video-rotation/renders/animation-acceptance.v2.json` (`c501098cb9fd80b66e99a6f4a497d98c94a75e600c1f92181483f8808556ab40`).
- Native 14-chapter decode validation: `research/zeta-video-rotation/renders/validation.json`.
- Visual QA across 20 sampled frames: `research/zeta-video-rotation/release/visual-review.v2.json` and `contact-sheet.png`.

All 14 `1920×1080` 24-fps H.264 chapters passed full FFmpeg decode and duration alignment, including the three dedicated rotation chapters (`02b_rotation_pivot`, `04b_endon_winding`, `06b_local_origins`) and live orbit compasses across all 3D views.
