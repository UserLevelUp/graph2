# defines: graph.riemann.video.prime_time.julia
# consumer: graph.riemann.video.prime_time.data
# publish: graph.riemann.video.prime_time.validation.math
using JSON3, SpecialFunctions, SHA
const ROOT = @__DIR__
d = JSON3.read(read(joinpath(ROOT,"data.json"), String))
primes = [n for n in 2:101 if all(n % j != 0 for j in 2:isqrt(n))]
@assert primes == collect(d.primes)
@assert length(primes) == 26
errors = [abs(zeta(0.5+im*r.t) - complex(r.re,r.im)) for r in d.integerSamples]
@assert maximum(errors) < 2e-12
root_residuals = [abs(zeta(0.5+im*t)) for t in d.zeros]
@assert length(root_residuals) == 29
@assert maximum(root_residuals) < 2e-12
function interp(x, xs, ys)
    @assert xs[1] <= x <= xs[end]
    i = min(searchsortedlast(xs,x),length(xs)-1)
    ys[i] + (x-xs[i])/(xs[i+1]-xs[i])*(ys[i+1]-ys[i])
end
xs = Float64.(d.primeRankMap.t); ys = Float64.(d.primeRankMap.q)
@assert all(diff(xs).>0) && all(diff(ys).>0)
@assert all(interp(p,xs,ys)==k for (k,p) in enumerate(primes))
@assert maximum(abs.(interp.(Float64.(d.zeros),Ref(xs),Ref(ys)).-d.primeRankMap.zeroQ)) < 1e-12
# Inverse heights recover the original input; no zeta samples change.
inverse_error = maximum(abs(interp(interp(t,xs,ys),ys,xs)-t) for t in range(1,101,length=1001))
@assert inverse_error < 1e-12
fx = Float64.([r.originalZeroHeight for r in d.forcedMap.pairs]); fy = Float64.(primes)
@assert all(interp(x,fx,fy)==y for (x,y) in zip(fx,fy))
@assert length(d.forcedMap.unpairedZeros) == 3
result = (traceId="graph.riemann.video.prime_time.validation.math", status="passed",
    implementation="Independent Julia SpecialFunctions Float64 checks against 50-digit mpmath samples",
    integerSamples=length(errors), primeCount=length(primes), zeroCount=length(root_residuals),
    maxZetaDifference=maximum(errors), maxZeroResidual=maximum(root_residuals),
    inverseMapMaxError=inverse_error, primeMinimum=minimum(abs(zeta(0.5+im*p)) for p in primes),
    limitations="Finite floating-point validation, not interval certification or a theorem about primes.",
    dataSha256=bytes2hex(sha256(read(joinpath(ROOT,"data.json")))),
    checkerSha256=bytes2hex(sha256(read(@__FILE__))))
write(joinpath(ROOT,"julia-validation.json"),JSON3.write(result)*"\n")
println(JSON3.write(result))
