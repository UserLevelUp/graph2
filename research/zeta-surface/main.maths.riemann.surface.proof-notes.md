<!-- recur-trace-v1
consumer: graph.riemann.surface.strip
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.checks
-->
# Applying the cited RH theorem to the spiral display

Source inspected on 2026-11-29: the community repository at commit
`450fa6a77a3526f227605c83aec24c1e6aa58de7`.
`rh-proof-source.json` records the author, dates, links and scope of inspection.

The [Lean FRO / Mathlib joint statement](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/)
reports verification of Alpöge's original November 20 proof. Its discussion
includes statement comparison and checks of an inert exported proof.
The current repository is a later condensed community edition. We inspected
its statements and relevant source files; we did not compile this pinned
edition or independently check its full proof object locally.

## Exact theorem used

In [the pinned Main.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/450fa6a77a3526f227605c83aec24c1e6aa58de7/src/Main.lean),
`riemannZeta_eq_zero_re` has type `RiemannZetaZerosOnLine`.
[Statements.lean](https://github.com/leanprover-community/riemann-hypothesis/blob/450fa6a77a3526f227605c83aec24c1e6aa58de7/src/Statements.lean)
defines that proposition: a zeta zero has real part 1/2 after excluding
the negative even integers and the exceptional input s=1.

Our displayed inputs satisfy 0 <= sigma <= 1 and 1 <= t <= 101, so neither
excluded kind of input occurs. The applicable implication is therefore

`zeta(sigma+i*t)=0  =>  sigma=1/2`.

Its contrapositive makes each off-center part of this displayed strip
zero-free. It does not give a positive numerical lower bound for abs(zeta),
and it does not say that every point on the critical line is a zero.

## Translation into the chosen spiral coordinates

The filled ribbon uses

`R(t)=t/20`, `phi(t)=2*pi*(t-1)/10`, `u=sigma-1/2`,

`(X,Y,Z)=(2R*u*cos(phi), t, 2R*u*sin(phi))`.

Since R>0 throughout the displayed domain,

`sqrt(X^2+Z^2)=2R*abs(sigma-1/2)`.

Thus the cited theorem translates exactly to

`zeta(sigma+i*t)=0  =>  X=0 and Z=0`.

This is a theorem overlay on an independently chosen representation.
The inverse coordinate formula already documented in the analysis shows
that no input positions are lost. The standard input panel must retain
the label sigma=1/2; geometric X=Z=0 does not redefine that input as sigma=0.

Do not reverse the implication: a nonzero zeta value on sigma=1/2 is also
drawn on the central axis. Also, X=0 alone can result from cos(phi)=0 away
from the critical line. Root markers still represent points where both
complex components vanish, with numerical provenance displayed separately.

## What the quantitative source bounds do and do not provide

The source's `New.star_inequality` compares lattice/covolume quantities and
a weighted prime-sum remainder, under its admissible-data hypotheses.
Its bound has the form `m*rem <= f*a*(log b)^5`.
The subsequent `eventually_primeRemainder_le_mul_rpow` gives an eventual
upper bound `R_q(y) <= (128*totient(q)+32)*y^(-1/2+epsilon)`, under its
stated arithmetic hypotheses and for every positive epsilon.

Here y is a prime-sum cutoff, not our imaginary-height coordinate t.
The theorem is eventual, with no explicit small cutoff supplied by the
inspected statement. Substituting t=1..101 into that bound would therefore
be an unjustified application. The responsible immediate visualization is
the zero-free off-line region and the critical-line restriction; it is not
an invented bound on gradient, curvature, cone radius or prime locations.

The proof chain visible in the source is: the remainder bound supplies
zero-free half-planes for Dirichlet L-functions; reflection then confines
critical-strip zeros to the line; the modulus-one case yields the zeta
statement. Our display illustrates that conclusion without reproducing the
lattice and analytic arguments behind it.
