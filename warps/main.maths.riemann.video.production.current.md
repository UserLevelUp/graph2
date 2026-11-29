<!-- recur-trace-v1
defines: graph.riemann.video.production
consumer: graph.riemann.video.math
consumer: graph.riemann.video.animation
consumer: graph.riemann.video.app
-->
# Zeta video production coordination

Baseline slice accepted using coordination/baseline.json. Root coordinator
owns narration, Runway, final video assembly, QA and YouTube publication.

Worker reports and their exact invocation provenance are under
research/zeta-video/coordination. Durable topic graph.riemann.video.reviews
has coordinator, carbon and hydrogen subscribers and explicit drain receipts.
The topic reconciles Eventness artifacts; actual workers are launched by the
bounded run-worker.py adapter, not by a fictional watch dispatch.

Keep the final acceptance gate open until real final media and publication
evidence have been checked. A review report, rendered still or preview does
not establish that the requested final video was published.
