<!-- recur-trace-v1
defines: graph.riemann.video.production.assembly
consumer: graph.riemann.video.production.script
consumer: graph.riemann.video.animation
consumer: graph.riemann.video.app
-->
# Zeta published cut

Implementation: research/zeta-video/assemble.py. Scientific chapters are taken
from the separately decoded native renders. The first ten seconds contain
clearly badged Runway artwork. The history insert region preserves source
citations outside it. The paper study is a generated non-archival recreation;
the chalk and computer scenes use separately licensed Adobe/Envato footage
with source credits and an illustrative/non-archival label. The first twelve seconds of the
outro include the actual embedded Graph2 Windows application screenshot.

The uploaded cut was technically verified at 569.208333 seconds, 1920 by 1080,
24 frames per second, H.264 video with AAC stereo voice. A full video/audio
decode passed. Final measured integrated loudness was -16.07 LUFS and true
peak -1.59 dBTP. See release/validation.json for the uploaded media hash.

The production check caught loudnorm timestamp offsets before final delivery.
Resetting the post-filter sample clock and trimming by exact sample count
removed cumulative chapter drift. release/audio-timing.json checks each
chapter's expected sample count and its first 24,000 silent stereo frames,
giving the requested half-second narration delay. Continuous PCM narration
contains exactly 27,322,000 frames at 48 kHz, totaling 569.208333 seconds.

Root published the unchanged MP4, description, thumbnail and English SRT to
https://youtu.be/3QHGlRLvFTw. The final publication receipt includes the saved
YouTube confirmation and source commit. Julia and visual evidence are linked
by release/production-acceptance.json. No frozen media was rewritten afterward.
