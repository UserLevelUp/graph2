<!-- recur-trace-v1
defines: graph.riemann.video.rotation.production
publish: graph.riemann.video.rotation.production.acceptance
publish: graph.riemann.video.rotation.production.publish
consumer: graph.riemann.video.rotation.baseline
consumer: graph.riemann.video.rotation.math
consumer: graph.riemann.video.rotation.animation
consumer: graph.riemann.video.rotation.production.script
consumer: graph.riemann.video.rotation.production.audio
consumer: graph.riemann.video.rotation.production.assembly
consumer: graph.riemann.video.rotation.production.validation
consumer: graph.riemann.video.rotation.production.media
consumer: graph.riemann.video.rotation.production.captions
consumer: graph.riemann.video.rotation.production.visual_review
-->
# Video 2 production, narration, and assembly — complete

Both `slice-0` (`baseline`) and `slice-final` (`acceptance`) of `main.maths.riemann.video.rotation.production` are accepted for local assembly and QA readiness:
- Acceptance receipt: `research/zeta-video-rotation/release/assembly-acceptance.json` (`8e0b8ba3992ecafe239da35dc8ad7cc75cab998da94cce61286edd3d8208dfdc`), followed by turntable/equation revision receipt `research/zeta-video-rotation/release/assembly-acceptance.v2.json` (`2484a5a9d60ce5f3b8835f909a1144d001e6883d68b965c8403c17509a56fd37`).
- Final video: `research/zeta-video-rotation/release/graph2-zeta-rotation-in-color-and-3d.mp4` (`0ac1b224df30c1c984bcafc79882f4a909ead2b336641e4bc9a3ef78b1271838`), `811.92s` (`13:32`), `1920×1080` at `24 fps`, `128,243,910` bytes.
- Audio & loudness: Uniform `en-US-AvaNeural` local synthesis, `38,972,000` stereo samples at `48 kHz` (`0.5s` silent chapter prefixes verified), `-16.02 LUFS` integrated loudness, `-1.60 dBTP` true peak, full decode passed.
- Captions, chapters, thumbnail, description: `release/captions.en.srt`, `release/verified.ffmetadata` (14 chapters), `release/thumbnail.png`, `release/youtube-description.txt`.

External YouTube Studio upload remains recorded as `status = assembled_verified_not_uploaded` in `research/zeta-video-rotation/publication.json` until uploaded by the user, keeping local assembly strictly distinct from external publication. Video 1 (`research/zeta-video/release/publication-receipt.json`) remains 100% unchanged.
