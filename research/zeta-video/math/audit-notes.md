# Scientific audit for the Graph2 video

consumer: graph.riemann.video
defines: graph.riemann.video.math.audit
publish: graph.riemann.video.math.audit

Audited 29 November 2026. These notes separate exact coordinate identities, external mathematics, and local numerical evidence. They concern the actual-output mode, not the earlier prescribed conical strip. No original surface data were changed.

## What is being drawn

Write s=σ+it and ζ(s)=u(σ,t)+iv(σ,t). The raw output display is

\[
F(σ,t)=(u(σ,t),t,v(σ,t)),\qquad 0\le σ\le1,\quad1\le t\le101.
\]

Both output components are spatial coordinates. The vertical coordinate is the **input** height t. This is a map from a two-dimensional parameter domain into three-dimensional space, not the complete four-dimensional graph (σ,t,u,v). Different σ values may overlap in the output view. The linked input panel retains σ and is essential for interpreting the critical line.

The full critical-line path does not lie on the output axis. It meets that axis only at its zeros. In the separate input panel, that path lies on σ=1/2 by definition. The original imaginary-height surface (σ,t,v) meets its z=0 plane whenever v=0, including points with u≠0. Such a plane intersection alone is not a zeta zero.

## Exact identities used by the display

These short derivations are elementary consequences of the definitions and holomorphic differentiation. They are not new number-theoretic theorems.

**1. Radius is a zero test in exact arithmetic.** The distance of F(σ,t) from the vertical output axis is

\[
r=\sqrt{u^2+v^2}=|ζ(s)|.
\]

Consequently r=0 if and only if ζ(s)=0. A small rendered radius or small numerical residual is approximate evidence, not exact equality. The display must preserve both u and v; u=0 alone, v=0 alone, or a purple region is insufficient.

**2. Radial compression preserves phase and zeros.** Define

\[
C(w)=\begin{cases}\frac{\operatorname{asinh}|w|}{|w|}w,&w\ne0,\\0,&w=0.\end{cases}
\]

For r>0, asinh(r)/r is positive, so multiplication leaves the complex direction unchanged. Its radius is asinh(r), which vanishes exactly when r=0. The limit of the multiplier at zero is 1. Since asinh is strictly increasing and has inverse sinh on nonnegative radii, this compression is invertible as a radial map. It preserves the zero set and phase but changes Euclidean distances, derivatives of the drawn surface, curvature and apparent aspect ratios. The hue is computed from the **uncompressed** function, not from this transformed surface.

**3. The coloring quantity is an exact input-gradient magnitude.** Holomorphicity gives

\[
\partial_σζ=ζ',\qquad \partial_tζ=iζ'.
\]

Taking imaginary parts yields

\[
v_σ=\Im ζ',\qquad v_t=\Re ζ',\qquad
|\nabla_{σ,t}v|=\sqrt{(\Im ζ')^2+(\Re ζ')^2}=|ζ'|.
\]

Thus the scalar color encodes how rapidly the imaginary component can change per unit input displacement. It is not a sign of slope, a primality flag, or an intrinsic curvature of the compressed surface. The same identity holds for |∇u|. For a complex increment δs,

\[
ζ(s+δs)=ζ(s)+ζ'(s)δs+O(|δs|^2).
\]

This also interprets |ζ′| as the local scale factor of the analytic map. A simple zero generally has ζ′≠0 and can be brightly colored; a zero need not be a cool-color minimum. Conversely ζ′=0 need not imply ζ=0.

**4. The output parameterization is not necessarily a globally embedded manifold.** With ζ′=a+ib,

\[
F_σ=(a,0,b),\qquad F_t=(-b,1,a).
\]

Their dot product is zero, with squared lengths a²+b² and 1+a²+b². Therefore F has rank two exactly where ζ′≠0. At a zero of ζ′ it loses rank, and distinct parameter points may also overlap globally. A critical-line trajectory alone has no exact self-intersection in this 3D display because its t coordinate is strictly increasing. Apparent intersections in a camera projection are not necessarily spatial intersections.

**5. Curvature terminology depends on the chosen surface.** For the original graph z=v(σ,t), harmonicity gives vσσ+vtt=0. In terms of ζ″,

\[
v_{σσ}=\Im ζ'',\quad v_{σt}=\Re ζ'',\quad v_{tt}=-\Im ζ''.
\]

Its Gaussian curvature is consequently

\[
K=\frac{v_{σσ}v_{tt}-v_{σt}^2}{(1+v_σ^2+v_t^2)^2}
=-\frac{|ζ''|^2}{(1+|ζ'|^2)^2}\le0.
\]

This explains saddle geometry in that particular uncompressed imaginary-height graph. It is not a formula for the output surface F or its radial-compressed version. A color overlay derived from these inputs should not be described as a measurement of output-surface curvature.

## Color implementation

The continuous hue palette uses raw |ζ′|, increasing from cool to warm, with the original data's fixed range 0 to approximately 17.4268371959. Optional grayscale modulation multiplies palette channel values by

\[
b=.35+.65\frac2π\arctan(|ζ'|).
\]

The grayscale factor increases with the same input gradient magnitude. It is not an independent signed derivative or a physical light model. Combined sRGB brightness is not guaranteed perceptually monotone across all hues. Values outside the original color range need explicit handling when extending the window; a saturated color cannot distinguish still larger derivatives.

## How primes enter, and what the finite sum means

The prime comparison uses the classical explicit formula, not colors. Let ψ(x)=Σ_{p^k≤x}log p and let ψ₀ use half the jump at a prime power. For x>1,

\[
ψ_0(x)=x-\log(2π)-\tfrac12\log(1-x^{-2})
-\lim_{T\to\infty}\sum_{|\Imρ|\le T}\frac{x^ρ}{ρ}.
\]

Zeros are counted with multiplicity and ordered by height in this limit. Pairing conjugates gives the implemented finite approximation

\[
ψ_K(x)=x-\log(2π)-\tfrac12\log(1-x^{-2})
-2\Re\sum_{j=1}^K\frac{x^{ρ_j}}{ρ_j}.
\]

The omitted zero terms leave an unbounded-by-this-project remainder. Each pair affects the entire x-axis; a loop is not assigned to one prime. With ρ=σ+it its pair contribution is

\[
-2x^σ\frac{σ\cos(t\log x)+t\sin(t\log x)}{σ^2+t^2}.
\]

This follows by expanding exp(it log x) and rationalizing 1/(σ+it). On the critical line the amplitude contains √x, while the oscillation uses t log x. The integer comparison coordinate x differs from the zero height t. Prime powers, including 4,8,9 and 25, produce jumps too. This is not an instant primality or next-prime algorithm.

Source: [Montgomery and Vaughan, *Multiplicative Number Theory I*, §12.1, (12.1) and Theorem 12.5](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf). The local explanatory algebra is elementary; the limiting explicit formula is prior mathematics. [NIST DLMF §25.16](https://dlmf.nist.gov/25.16) supplies the ψ definition and prime-distribution context.

## Recent proof: precise role and provenance

Alpöge's [announcement](https://alpo.ge/remark.pdf) credits work with Claude. The [Lean FRO and Mathlib Initiative statement of 21 November 2026](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) certifies the original RH theorem and proof after statement comparison, reproducible builds and independent proof-checker acceptance. [Andrew Sutherland's MIT verification record](https://math.mit.edu/~drew/grh/), updated 27 November 2026, records the completed checks and exact theorem scope. These live primary sources were inspected on 29 November 2026.

For this display the imported mathematical conclusion is simply: if ζ(σ+it)=0 in the shown strip and positive-height window, then σ=1/2. The theorem does **not** say that every point on that line is zero. It does not imply simplicity of every zero. It does not make a finite rendering an independent proof or certify a numerical evaluator's error.

The existing source manifest pins community commit `450fa6a77a3526f227605c83aec24c1e6aa58de7`, a later condensed source. We have not compiled that commit locally, and should not imply that the original-proof certification is our own check of this different artifact. The new output renderer evaluates ζ numerically without invoking Lean or using the proof as an evaluation algorithm. The theorem supplies context and an expected zero-location constraint. No detailed explanation of the proof's new mechanism is established by this visualization. The source's prime-sum cutoff is a separate variable; it must not be substituted for the displayed height t.

Suggested narration: “A recently certified proof establishes the zero-location theorem. Here we use that result as mathematical context. Our numerical computation is separate, and our picture illustrates the theorem rather than re-proving it.”

## Prior art and the contribution we can claim

- [Elias Wegert, *Phase Plots of Complex Functions: a Journey in Illustration* (2010)](https://arxiv.org/abs/1007.2295) develops color visualization of complex functions and explicitly discusses zeta. Its color is phase; our main hue is derivative magnitude.
- [Igoris Belovas and Martynas Sabaliauskas, *Series with Binomial-Like Coefficients for Evaluation and 3D Visualization of Zeta Functions* (2020)](https://journals.sagepub.com/doi/10.15388/20-INFOR434) includes zeta surfaces and three-dimensional curves. It establishes that 3D zeta visualization is prior art.
- [Jeffrey Stopple's zeta graphics](https://web.math.ucsb.edu/~stopple/zeta.html) show component contours, argument coloring, and animated complex-output curves. Use this reference for visualization history only; RH by itself does not imply the simplicity assertion appearing on that page.

No exhaustive novelty search has been performed. None of the coordinate identities above is claimed as new. The defensible contribution is a reproducible **integration** of actual complex-output geometry, raw derivative coloring, invertible radial compression, linked input coordinates, independent zero checks, a classical prime-power comparison, and traceable evidence. Others can reuse the software for teaching, inspecting numerical errors, designing adaptive meshes and comparing alternative encodings. That is an implementation and explanatory contribution, not a new theorem or a claim of priority for 3D coloring.

## Bounded higher-height experiment

`scale-check.py` reuses the existing Euler–Maclaurin evaluator with 12 Bernoulli corrections. It tests the 20 inputs formed by σ∈{0,.25,.5,.75,1} and t∈{101,500,1000,10000}, with independent mpmath references at 50 decimal digits. Results and hashes are in `scale-check.json`. N=128 is the existing window's configuration. The candidate rule is N₀=max(128,ceil(t/4)+32); each point is also evaluated at 2N₀.

| t | Fixed N=128 max ζ error | Candidate N₀ max ζ error | 2N₀ | Doubled-N max ζ error | Doubled-N max ζ′ error |
|---:|---:|---:|---:|---:|---:|
|101|3.67e−13|3.67e−13|256|3.72e−13|1.49e−12|
|500|3.60e−6|1.81e−8|314|2.08e−12|1.17e−11|
|1000|1.45e2|2.88e−7|564|7.77e−13|5.10e−12|
|10000|4.81e24|4.79e−6|5064|4.56e−10|3.32e−9|

All errors are absolute, maxima over the five tested σ values at that height. These observations reject reuse of fixed N=128 at these greater heights. Doubled N performed well on these probes, but its rule is empirical, not an all-height theorem. Single local five-point Euler–Maclaurin batches took less than one millisecond; this does not measure a full-grid render, browser frame rate, or stable benchmark performance. The whole audit also evaluates derivatives and 50-digit references.

Two known reference roots, indices 100 and 1000 (heights about 236.52423 and 1419.42248), are evaluated with the doubled-N policy and at σ=.49,.50,.51. These test zero-radius behavior beyond the original window; they start from known roots, so they are not independent discoveries. Binary64 input rounding sets a residual floor separate from evaluation error. Finite differences of Im ζ at four heights approach the analytic derivative prediction as h changes from .01 to .001. This checks the coloring interpretation, not all intervening geometry.

The exact coordinate and coloring identities hold at arbitrary finite height away from the pole. Reliable higher-height images additionally need evaluated error control, adaptive resolution, data-volume management and an appropriate color range. Sparse checks do not prove there are no missed features or zeros. No million-height surface, rigorous remainder bounds, or certified zero census was produced.

## Public claim checklist

Approved: “Actual zeta output”; “zero-preserving compression”; “derivative magnitude coloring”; “29 numerically checked roots in this window”; “classical finite zero-sum comparison”; “recent theorem used as context”; “sparse numerical checks up to t=10000”; “reproducible educational tool”.

Do not claim: “we proved RH”; “all roots numerically certified”; “one spiral loop equals one prime”; “negative slope detects primes”; “every point at σ=.5 is zero”; “RH proves zeros simple”; “new mathematics because the graph is colorful”; “fixed resolution works at every scale”; “finite zero sum exactly reconstructs primes”; “this locally checked the Lean proof”; “the compressed surface has the uncompressed graph's curvature”.
