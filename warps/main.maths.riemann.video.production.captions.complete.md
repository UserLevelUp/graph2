<!-- recur-trace-v1
defines: graph.riemann.video.production.captions
consumer: graph.riemann.video.production.script
consumer: graph.riemann.video.production.audio
-->
# Captions and timing evidence

research/zeta-video/captions.en.srt and release/captions.en.srt follow the
current narration script using sentence/word weights within each measured
audio duration. They are approximate timings, not forced word alignment.
release/timeline.json records chapter and voice boundaries; chapter metadata
is embedded in the MP4 and also retained in release/chapters.ffmetadata.

Regenerate these files whenever narration or chapter durations change.
