<!-- recur-trace-v1
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.viewer
publish: graph.riemann.surface.review
-->
# What the 3D experiment shows

## Follow-up: a precise fact about the spiral coordinates

For the filled-strip display, let `R(t)=t/20`, `phi(t)=2*pi*(t-1)/10`,
and `u=sigma-1/2`. The map

`F(sigma,t) = (2R(t)u cos(phi(t)), t, 2R(t)u sin(phi(t)))`

is one-to-one for t>0. To prove this, write a displayed point as `(X,Y,Z)`.
Its unique preimage is

`t=Y`,
`sigma=1/2 + [X cos(phi(Y)) + Z sin(phi(Y))]/[2R(Y)]`.

Substitution gives `u*(cos(phi)^2+sin(phi)^2)=u`; the denominator is nonzero.
Thus two input points cannot acquire the same displayed coordinates. The
critical line sigma=1/2 maps to X=Z=0, but every nonzero zeta value on that
critical line maps there too. Applying zeta to the recovered input gives
exactly the same zero condition as before the coordinate change.

This is an elementary coordinate fact, not a new theorem about zeta. It proves
that the chosen mathematical embedding does not lose input positions. It does
not certify the sampled interpolation, identify zeros from geometry alone,
or establish that all nontrivial zeros lie on the critical line.

The numerical follow-up independently discovered 29 roots in the tested strip
and obtained 29 boundary turns at four resolutions. `root-checks.json` records
the independent search and its non-certified status. `symmetry-checks.json`
records agreement with the established completed-zeta reflection identity.
Both are finite numerical consistency checks, not proof of RH.

## Original imaginary-height surface

The rendered height is `v(sigma,t)=Im(zeta(sigma+i*t))`. The imaginary
component remains an actual spatial dimension. The real component remains
available for distinguishing plane intersections from complex zeros.

The full-range views show a corrugated sheet: alternating positive and negative
excursions across t, curved transversal profiles in sigma, and variable spacing
and amplitude. Stronger warm-colored bands occur toward the sigma=0 edge in
this particular window. Rotation makes the relative height, bending and
occlusion of neighboring sections easier to inspect than in a single line plot.
These features are not mathematically inaccessible to all 2D representations:
contour, derivative and sectional plots can also encode this information.

## Plane crossings and zeros

A zero of zeta necessarily lies on the xy-plane because its imaginary part
vanishes. The converse is false. The white intersection curves are
`Im(zeta)=0`. The optional mint contours are `Re(zeta)=0` drawn on the surface.
A zeta zero satisfies both conditions simultaneously.

For a concrete comparison on sigma=1/2:

| t | Re(zeta) | Im(zeta) | Interpretation |
| --- | --- | --- | --- |
| 14.1347251417 | approximately 0 | approximately 0 | First positive-height nontrivial zero |
| 17.8455995404 | approximately 2.3401816685 | approximately 0 | Plane intersection, not a zeta zero |

The second example is a Gram point. On the critical line,
`zeta(1/2+it)=exp(-i theta(t))*Z(t)`, with real Hardy Z. Thus the imaginary
height vanishes when either Z=0 or sin(theta)=0. This accounts for additional
plane crossings without inventing an extra zero criterion.
[NIST DLMF 25.10](https://dlmf.nist.gov/25.10.E1)

The experiment marks 29 numerical critical-line zeros between heights
14.1347251417 and 98.8311942182. They come from mpmath's zero locator, followed
by evaluation with the separate Euler-Maclaurin implementation. The maximum
double-precision complex residual is 6.14e-14. This workflow does not certify
an exhaustive zero count throughout the rectangle. The additional near-zero
sample overlay tests both components with the disclosed threshold 0.1.

## Gradient and curvature

Analyticity on this rectangle gives the exact relationships

\[
\nabla v=(\operatorname{Im}\zeta',\operatorname{Re}\zeta'),
\qquad |\nabla v|=|\zeta'|,
\]

\[
D^2v=\begin{pmatrix}\operatorname{Im}\zeta''&\operatorname{Re}\zeta''\\
\operatorname{Re}\zeta''&-\operatorname{Im}\zeta''\end{pmatrix}.
\]

The surface's Gaussian curvature is

\[
K=\frac{v_{\sigma\sigma}v_{tt}-v_{\sigma t}^2}
{(1+v_\sigma^2+v_t^2)^2}
=-\frac{|\zeta''|^2}{(1+|\zeta'|^2)^2}\le0.
\]

Its upward-normal mean curvature is

\[
H=\frac{(1+v_t^2)v_{\sigma\sigma}-2v_\sigma v_t v_{\sigma t}
+(1+v_\sigma^2)v_{tt}}
{2(1+v_\sigma^2+v_t^2)^{3/2}}.
\]

These are standard graph-curvature formulas, not new theorems from this
project. Harmonicity implies nonpositive Gaussian curvature and no strict
interior maxima or minima of the full height surface. Saddle-like bending is
therefore expected. A harmonic graph need not have zero mean curvature.
[Talenti, 1982, equations 2-4](https://msp.org/pjm/1982/101-2/pjm-v101-n2-p13-s.pdf)

## Located features

Five stationary saddles were numerically located where zeta' is approximately
zero. These are especially cool, locally level patches with opposite bending
directions; they are not zeta zeros. Their nonzero zeta magnitudes make that
distinction quantitative.

| sigma | t | Im(zeta) | abs(zeta) | K |
| --- | --- | --- | --- | --- |
| .964686 | 48.847160 | -.090520 | .577643 | -.596000 |
| .848735 | 60.140846 | .128334 | .504644 | -1.184317 |
| .864623 | 76.362808 | -.136739 | .515618 | -1.240080 |
| .864104 | 88.177517 | .182207 | .598586 | -1.729671 |
| .780628 | 95.292968 | .077852 | .436500 | -2.054192 |

This is a numerical feature search, not a proof that no other stationary
points exist. High-precision re-evaluation of these locations gives a maximum
first-derivative residual below 3.9e-14.

The largest sampled gradient is approximately 17.42684 at `(sigma,t)=(0,90.8)`.
It is a boundary observation, not an interior maximum claim. Across the 29
marked zeta zeros the gradient ranges from approximately .79316 to 3.51577:
zero locations have neither a unique slope magnitude nor a single special
color. Steepness alone does not detect zeros.

The largest sampled curvature-change magnitude occurs near `(.66,95.30)`.
Its finite-difference estimate of `|grad K|` is 25.1188. Halving both coordinate
steps gives 25.2273, then halving again gives 25.2545. The coarse estimate is
about .54% below the finest of these three local estimates. This supports the
existence of a rapidly changing patch at the sampled location, not a uniform
error bound or exact global maximum. Other prominent patches occur near
t=60.15, 76.35 and 88.20. The overlay highlights the top 1% of the original
sampled curvature-change values, at approximately 11.1667 or greater.

## Ridges, folds, and manifold structure

The ridge/valley overlay is explicitly sectional: solve `v_t=Re(zeta')=0`,
then classify the sign of `v_tt=-Im(zeta'')`. It describes maxima and minima
along t at fixed sigma. It does not contradict the absence of strict extrema
of the full harmonic height surface.

The map `(sigma,t) -> (sigma,t,v(sigma,t))` is a smooth embedded graph.
Its first two coordinates uniquely identify each point, and its differential
has rank two. Consequently, it has no literal self-intersection, overhang, or
topological reconnection in this experiment. It is a two-dimensional manifold
with boundary/corners over the specified rectangle. Apparent folding or
merging in an image is bending and camera occlusion. Its contact with z=0 is
a level-set intersection, not two independent surfaces becoming reattached.

## Numerical evidence and limitations

The implementation uses Euler-Maclaurin analytic continuation with cutoff
N=128 (terms 1 through 127) and 12 Bernoulli corrections, differentiating every
term analytically.
The naive defining Dirichlet sum is not convergent on the requested strip and
is not used without its continuation terms.
[NIST DLMF 25.2](https://dlmf.nist.gov/25.2)

- At 60 fixed/seeded points, comparison against 40-digit mpmath gives maximum
  absolute errors 4.24e-13 for zeta, 1.70e-12 for zeta', and 7.01e-12 for zeta''.
- Across the full grid, changing the Euler-Maclaurin sum length from 128 to
  256 changes the second derivative by at most 2.19e-11.
- Finite differences of height converge toward the analytic gradient and
  Hessian as the step is halved.
- All 19 reported feature locations receive additional high-precision checks;
  maximum K/H discrepancies are 5.05e-13 and 2.33e-13 respectively.
- Edge-root refinement reduces contour-vertex residuals below 2.0e-11.
  Straight segments between vertices and contour connectivity still depend
  on the finite mesh.
- At all 100,000 cell centers, comparing exact evaluation with bilinear
  interpolation gives maximum height discrepancy .00972 and 95th percentile
  .00327. This measures those centers, not every unsampled location.
- The images/video use disclosed mesh decimation. The full grid is selectable
  interactively and retained in NPZ. No interval arithmetic certificate is claimed.

Independent mathematical review also checked curvature using 50-digit height
finite differences and a directly constructed metric/second fundamental form
at four representative locations. Two successive step halvings gave
second-order convergence of H and K. This review is recorded as a reviewer
observation; the reproducible stored producer checks are in validation.json.

The outcome is a reusable geometric inspection tool with identified features
and numerical controls. It neither establishes novelty nor supplies a prime
test or a proof of the Riemann Hypothesis.
