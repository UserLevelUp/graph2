<!-- recur-trace-v1
defines: graph.riemann.surface.output
defines: graph.riemann.surface.outputdata
defines: graph.riemann.surface.outputdata.review
defines: graph.riemann.surface.primes
defines: graph.riemann.surface.output.review
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.rootchecks
consumer: graph.riemann.surface.symmetry
consumer: graph.riemann.surface.viewer
consumer: graph.riemann.surface.shading
-->
# Actual zeta output geometry and prime comparison

Completed in C:/src/graph2 on 2026-11-29, following baseline 7e65be4. The user
requested a beautiful spiral using actual zeta, numerical checks of zeros at
sigma=1/2, and a comparison with primes. Earlier surface, prescribed-strip,
theorem, winding and cone modes remain available. The new default is output.

## Geometry and evidence

The full parameterized output surface is (Re zeta(sigma+i*t),t,Im zeta(sigma+i*t)),
for sigma=0..1 and t=1..101. It is allowed to overlap; it is not asserted to be
a globally embedded manifold or an injective encoding of all input positions.
The raw radial distance is abs(zeta). Both output components must vanish for an
axis intersection. This differs from the old prescribed input ribbon, whose
entire critical line was placed on its axis by construction.

An optional asinh radius (default) makes small detail visible while retaining
complex phase and the exact zero set. Multiply the two radial components by
asinh(r)/r, with the limiting factor 1 at zero. The inverse radius is sinh.
Compression changes distances and geometry; color remains original abs(zeta-prime),
with the prior global scale and optional grayscale. Raw scale is selectable.

All 51 sigma columns remain. Twenty-nine additional rows are evaluated at the
independently refined zero heights, so the mesh includes these heights rather
than only interpolating across them. The highlighted critical trajectory uses
the finer t resolution. Root markers retain actual complex evaluations at the
stored float inputs, without clamping to the axis. Hover and the synchronized
input plane retain sigma. Adjacent sigma=.4/.6 curves can be shown separately.

The producer checked 122 new-row values and derivatives against mpmath at 50
digits. Maximum zeta discrepancy was 3.94e-13; maximum derivative discrepancy
was 1.84e-12. The largest root residual at the displayed float input was 2.10e-14.
The stored higher-precision decimal coordinates have separate residual evidence.
All 29 Hardy Z brackets (+/-0.02 in t) change sign numerically. These are finite
floating-point checks, not interval inclusion or an exhaustive zero certificate.

## Connection to primes

The separate comparison uses the classical explicit formula for psi0(x):

psi_K(x) = x - log(2*pi) - (1/2)*log(1-x^(-2))
           - 2*Re(sum_{j=1}^K exp(rho_j*log(x))/rho_j).

Here x is an arithmetic cutoff, not zero height t. Controls select K=0,5,10,29
conjugate zero pairs. The exact comparison data use an integer sieve checked
against trial division: 25 primes and 10 higher prime powers through 100.
Each prime power p^k contributes log(p). The psi staircase takes a full jump;
psi0 takes half the jump at its location. The explicit sum is compared against
the midpoint at jumps and against the ordinary value elsewhere. The reference
starts at 0; the explicit formula is displayed only for x>=2.

The pair contribution includes its amplitude and phase shift:
-2*x^sigma*(sigma*cos(t*log(x))+t*sin(t*log(x)))/(sigma^2+t^2).
Each zero pair affects the whole arithmetic range. No loop is identified with
one prime. The dialog shows a single selected pair as well as the collective
finite approximation. Truncation causes ringing and overshoot; it is not an
instant primality test. Prime positions are independent comparison data and
are not used to fit the zero-based approximation.

Source: Montgomery and Vaughan, Multiplicative Number Theory I, section 12.1,
equation (12.1) and Theorem 12.5. Primary links are stored in output-data.json
and output-validation.json. No numerical bound for the omitted-zero tail is claimed.
On 98 half-integers 2.5..99.5, the 29-pair RMS discrepancy is 0.64722 versus
1.54470 for the baseline. This is an empirical comparison, not monotone pointwise
convergence. Fifty-two high-precision finite-sum checks agree within 2.85e-14.

The detrended staircase is built with explicit jump vertices before subtracting
x, preserving slope -1 between jumps. The 90..100 detail view recomputes both
y ranges from visible data so the jump at 97 remains readable.

## Verification and preservation

Evidence owners: outputdata.py/output-validation.json (numeric producer),
output.test.cjs/output-verification.json (production JS), output-review.json
(coordinator integration), existing curve and proof test receipts. Browser checks
observed full output, raw first-zero focus, off-axis nonzero comparison with
neighbors, full prime comparison and the 97 detail. The live view was restored
to the full colored output surface. Screenshots are saved alongside the lab.

The Node output tests passed with --jitless. Native V8/VM irregularities in prior
runs are recorded in their receipt; browser observations and independent Python
numeric checks are separate evidence. Release build passed with six pre-existing
CS0414 unused-field warnings. Packaged HTML must match the browser artifact.

Original numerical data and movies are preserved. This addition uses interactive
camera controls, with no new annotated rotation video. Historical review and
Warp acceptance records remain historical; this is a scoped completion record,
not local Lean verification or new number-theoretic proof.
