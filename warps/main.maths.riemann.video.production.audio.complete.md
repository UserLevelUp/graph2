<!-- recur-trace-v1
defines: graph.riemann.video.production.audio
consumer: graph.riemann.video.production.script
-->
# Published narration timing

release/audio-timing.json verifies 27,322,000 PCM frames at 48 kHz, with
24,000 silent frames at the beginning of each chapter. This implements the
half-second narration delay without accumulating loudnorm timestamp offsets.
The AAC delivery measured -16.07 LUFS and -1.59 dBTP; the complete audio/video
decode passed. No music or source-footage audio is included.
