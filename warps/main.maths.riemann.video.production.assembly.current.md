<!-- recur-trace-v1
defines: graph.riemann.video.production.assembly
consumer: graph.riemann.video.production.script
consumer: graph.riemann.video.animation
consumer: graph.riemann.video.app
-->
# Zeta narrated working cut

Implementation: research/zeta-video/assemble.py. Scientific chapters are taken
from the separately decoded native renders. The first ten seconds contain
clearly badged Runway artwork. The history insert region preserves source
citations outside it; generated historical scenes are explicitly non-archival.
The generated chalkboard background is defocused to avoid pseudo-equations
being mistaken for mathematical evidence. The first twelve seconds of the
outro include the actual embedded Graph2 Windows application screenshot.

The working cut was technically verified at 568.25 seconds, 1920 by 1080,
24 frames per second, H.264 video with AAC stereo voice. A full video/audio
decode passed. Final measured integrated loudness was -16.07 LUFS and true
peak -1.59 dBTP. See release/validation.json for the exact working-cut hash.

The production check caught loudnorm timestamp offsets before final delivery.
Resetting the post-filter sample clock and trimming by exact sample count
removed cumulative chapter drift. release/audio-timing.json checks each
chapter's expected sample count and its first 24,000 silent stereo frames,
giving the requested half-second narration delay. Continuous PCM narration
contains exactly 27,276,000 frames at 48 kHz, totaling 568.25 seconds.

Final publication remains open: root coordinates licensed stock replacements,
actual public source visibility, any revised outro speech, Julia evidence,
the final visual review, and YouTube publication. A working-cut QA receipt
does not establish publication or completion of these pending choices.
