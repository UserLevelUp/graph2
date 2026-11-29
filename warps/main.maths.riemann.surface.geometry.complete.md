<!-- recur-trace-v1
defines: graph.riemann.surface.winding
defines: graph.riemann.surface.cone
defines: graph.riemann.surface.strip
defines: graph.riemann.surface.checks
defines: graph.riemann.surface.rootchecks
defines: graph.riemann.surface.symmetry
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.viewer
consumer: graph.riemann.surface.shading
consumer: graph.riemann.surface.review
-->
# Full critical-strip geometry and numerical checks

Current scope: C:/src/graph2. Follow-up to the accepted initial imaginary-height
surface; that historical acceptance is not rewritten to imply acceptance of
these new display choices.

The user clarified that the full input strip, literal centered lines at -1/2
and +1/2, and interior colors must be retained. A critical-line-only cone lost
the surrounding sigma dimension. The current default restores all 51 sigma
columns with u=sigma-1/2 and embeds the strip as a filled twisting diameter:
X=2Ru*cos(phi),Y=t,Z=2Ru*sin(phi),R=t/20,phi=2*pi*(t-1)/10.
The synchronized input plane defaults to original sigma coordinates with the
critical line at sigma=1/2; optional centered coordinates make u=-1/2,0,+1/2
explicit. The user clarified that the half-line must remain visible in original
coordinates. A separate input-plane-only mode provides this view. Both views color
every sample by |zeta'| and apply the same optional grayscale mask.

The map is reversible for the entire displayed t>=1 domain. Its center is
the whole critical line, not a zero detector. Root evidence still requires
both complex components to vanish. The earlier prescribed cone and actual
complex-output trajectory remain labeled comparison modes.

Requested follow-up: search the entire numerical strip for root candidates,
compare with a closed-boundary argument count, and check completed-xi reflection
symmetry. Stable floating-point results are not certified global or finite RH
proofs. No prime labels are inferred from crossings or colors.

Evidence owners: main.maths.riemann.surface.curves.test.cjs / curve-verification.json;
main.maths.riemann.surface.rootchecks.py / root-checks.json;
main.maths.riemann.surface.symmetry.py / symmetry-checks.json;
geometry-review.json (coordinator integration).

Retain initial numerical data, numerical validation and accepted receipt hashes.
Current display hashes live in render-manifest.json and the individual media
manifests. Before handoff, verify the browser, native packaged HTML, final
palette sizes and all evidence hashes; then collapse this capsule to completion.

Completed numerical outcomes: 29 independently discovered roots; 29 boundary
turns at four resolutions; completed-xi symmetry checked over 102,051 samples
and against 40 high-precision references. Original sigma coordinates and hue
colors are the default, with centered and grayscale options retained. Browser
controls and the numerical-check dialog were observed; the final browser view
was restored to the multicolored filled strip. Release build passed. The native
launcher button itself was not clicked during this follow-up.

Version preservation: graph/zeta-spiral-versions-20261129 contains the original
surface, winding curve, outline cone, filled strip, and their scripts/media.
The elementary inverse-coordinate proof is in the analysis document; no new
number-theoretic theorem or RH proof was established.
