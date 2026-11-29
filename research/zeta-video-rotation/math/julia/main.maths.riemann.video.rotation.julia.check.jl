# consumer: graph.riemann.surface.data
# consumer: graph.riemann.surface.outputdata
# consumer: graph.riemann.video.rotation.math.data
# defines: graph.riemann.video.rotation.math.julia
# publish: graph.riemann.video.rotation.math.julia
# Independent Julia SpecialFunctions.jl check of Video 2 rotation, pivot, local-origin, and boundary claims.

using JSON3
using SpecialFunctions
using SHA
using Dates

const HERE = @__DIR__
const MATH_DIR = normpath(joinpath(HERE, ".."))
const PROJECT = normpath(joinpath(HERE, "..", "..", "..", ".."))
const SURFACE = joinpath(PROJECT, "research", "zeta-surface")

sha(path) = bytes2hex(sha256(read(path)))
cjson(z) = (re=real(z), im=imag(z), abs=abs(z))

function hardy_theta(t::Float64)
    imag(loggamma(0.25 + 0.5im * t)) - 0.5 * t * log(π)
end

function loop_winding_julia(center::ComplexF64, radius::Float64, samples::Int; subtract_anchor::Bool=true)
    n = abs(samples)
    anchor = subtract_anchor ? zeta(center) : 0.0 + 0.0im
    first_pt = zeta(center + radius) - anchor
    prev = first_pt
    turn = 0.0
    max_inc = 0.0
    min_mag = abs(first_pt)
    for k in 1:n
        z = k == n ? first_pt : (zeta(center + radius * cis(2π * k / samples)) - anchor)
        min_mag = min(min_mag, abs(z))
        inc = angle(z * conj(prev))
        max_inc = max(max_inc, abs(inc))
        turn += inc
        prev = z
    end
    turns = turn / (2π)
    w = round(Int, turns)
    abs(turns - w) < 1e-7 || error("Julia loop did not close cleanly: $turns")
    min_mag > 1e-11 || error("Julia loop approached zero too closely: $min_mag")
    max_inc < 0.75π || error("Julia loop undersampled: $max_inc")
    return (radius=radius, samples=samples, turns=turns, winding=w, maxAdjacentRadians=max_inc, minMagnitude=min_mag)
end

function rect_winding_julia(s0::Float64, s1::Float64, t0::Float64, t1::Float64, n_s::Int, n_t::Int; shift::Float64=0.0)
    pts = ComplexF64[]
    for k in 0:n_s-1; push!(pts, ComplexF64(s0 + (s1 - s0) * k / n_s - shift, t0)); end
    for k in 0:n_t-1; push!(pts, ComplexF64(s1 - shift, t0 + (t1 - t0) * k / n_t)); end
    for k in 0:n_s-1; push!(pts, ComplexF64(s1 - (s1 - s0) * k / n_s - shift, t1)); end
    for k in 0:n_t-1; push!(pts, ComplexF64(s0 - shift, t1 - (t1 - t0) * k / n_t)); end
    push!(pts, pts[1])
    vals = [zeta(p) for p in pts]
    turn = 0.0
    for k in 1:length(vals)-1
        turn += angle(vals[k+1] * conj(vals[k]))
    end
    turns = turn / (2π)
    w = round(Int, turns)
    abs(turns - w) < 1e-7 || error("Rectangle winding did not close: $turns")
    return (turns=turns, winding=w)
end

function main()
    started = time_ns()
    rot_file = joinpath(MATH_DIR, "rotation-data.json")
    surf_file = joinpath(SURFACE, "surface-data.json")
    out_file = joinpath(SURFACE, "output-data.json")
    before = Dict("rotation-data.json" => sha(rot_file), "surface-data.json" => sha(surf_file), "output-data.json" => sha(out_file))

    rot = JSON3.read(read(rot_file, String))

    # 1. Check 3D horizontal rotation invariance & false crossings vs true zero #1
    s_zero1 = ComplexF64(rot.pivotComparison.zero1.sigma, rot.pivotComparison.zero1.t)
    s_gram = ComplexF64(rot.pivotComparison.gramFalseCrossing.sigma, rot.pivotComparison.gramFalseCrossing.t)
    s_re0 = ComplexF64(rot.pivotComparison.realZeroFalseCrossing.sigma, rot.pivotComparison.realZeroFalseCrossing.t)

    z_zero1 = zeta(s_zero1)
    z_gram = zeta(s_gram)
    z_re0 = zeta(s_re0)

    alphas = Float64.(rot.pivotComparison.alphasRadians)
    sx_zero1_max = maximum(abs(cos(a) * real(z_zero1) + sin(a) * imag(z_zero1)) for a in alphas)
    sx_gram_90 = cos(π / 2) * real(z_gram) + sin(π / 2) * imag(z_gram)
    sx_gram_0 = real(z_gram)
    sx_re0_0 = real(z_re0)
    sx_re0_90 = imag(z_re0)

    # 2. Check Riemann-Siegel phase decomposition along critical line
    surf = JSON3.read(read(surf_file, String))
    crit_idx = findfirst(x -> Float64(x) == 0.5, surf.sigma)
    max_hardy_err = 0.0
    for i in 1:10:length(surf.t)
        t = Float64(surf.t[i])
        zf = zeta(ComplexF64(0.5, t))
        th = hardy_theta(t)
        hz = real(cis(th) * zf)
        rec = cis(-th) * hz
        max_hardy_err = max(max_hardy_err, abs(zf - rec))
    end

    # 3. Check all local-origin loop windings independently with SpecialFunctions.zeta
    radii = Float64.(rot.localOrigins.radii)
    center_checks = Any[]
    all_windings_match = true
    for c in rot.localOrigins.centers
        sc = ComplexF64(c.sigma, c.t)
        zval = zeta(sc)
        local_w = [loop_winding_julia(sc, r, 256; subtract_anchor=true).winding for r in radii]
        local_rev = [loop_winding_julia(sc, r, -256; subtract_anchor=true).winding for r in radii]
        orig_w = [loop_winding_julia(sc, r, 256; subtract_anchor=false).winding for r in radii]
        py_local = Int.(c.localDifferenceWindings)
        py_orig = Int.(c.fixedZeroOriginWindings)
        matched = (local_w == py_local) && (orig_w == py_orig) && (local_rev == -local_w)
        all_windings_match &= matched
        push!(center_checks, (
            name=String(c.name), sigma=real(sc), t=imag(sc), juliaZeta=cjson(zval),
            juliaLocalWindings=local_w, pythonLocalWindings=py_local,
            juliaOriginWindings=orig_w, pythonOriginWindings=py_orig,
            matched=matched
        ))
    end

    # 4. Check band windings & full-strip 29-turn boundary winding
    edges = [0.26, 0.46, 0.54, 0.74]
    bands_zeta = [rect_winding_julia(edges[i], edges[i+1], 13.94, 14.33, 32, 32; shift=0.0).winding for i in 1:3]
    bands_shift = [rect_winding_julia(edges[i], edges[i+1], 13.94, 14.33, 32, 32; shift=0.12).winding for i in 1:3]
    strip_40 = rect_winding_julia(0.0, 1.0, 1.0, 101.0, 40, 4000)

    unchanged = before == Dict("rotation-data.json" => sha(rot_file), "surface-data.json" => sha(surf_file), "output-data.json" => sha(out_file))
    passed = (sx_zero1_max < 1e-13) && (abs(sx_gram_90) < 1e-11) && (sx_gram_0 > 2.34) &&
             (abs(sx_re0_0) < 1e-12) && (abs(sx_re0_90) > 0.25) &&
             (max_hardy_err < 1e-13) && all_windings_match &&
             (bands_zeta == [0, 1, 0]) && (bands_shift == [0, 0, 1]) &&
             (strip_40.winding == 29) && unchanged

    report = (
        traceId="graph.riemann.video.rotation.math.julia",
        passed=passed,
        completedUtc=string(now(UTC)),
        environment=(julia=string(VERSION), specialFunctions=string(pkgversion(SpecialFunctions))),
        pivotChecks=(
            zero1MaxScreenX=sx_zero1_max,
            gramScreenXAt90=sx_gram_90,
            gramScreenXAt0=sx_gram_0,
            realZeroScreenXAt0=sx_re0_0,
            realZeroScreenXAt90=sx_re0_90
        ),
        hardyPhaseDecompositionMaxError=max_hardy_err,
        localOriginChecks=center_checks,
        boundaryChecks=(
            bandsZeta=bands_zeta,
            bandsShifted=bands_shift,
            fullStripTurns=strip_40.turns,
            fullStripWinding=strip_40.winding
        ),
        inputsUnchanged=unchanged,
        hashes=before,
        limitations=[
            "Floating-point sampled loop windings, not interval-certified ball arithmetic enclosures.",
            "Confirms agreement between independent SpecialFunctions.jl and the Python Euler-Maclaurin evaluator on the stated loops and points.",
            "Finite local winding and boundary counts in [0,1]x[1,101] do not supply an all-heights proof of Speiser's criterion or RH."
        ],
        elapsedSeconds=(time_ns() - started) / 1e9
    )

    out_json = joinpath(HERE, "main.maths.riemann.video.rotation.julia.results.json")
    open(out_json, "w") do io; JSON3.pretty(io, report); end
    println(JSON3.write((passed=passed, stripWinding=strip_40.winding, allWindingsMatch=all_windings_match, output=out_json)))
    passed || error("Julia rotation verification failed!")
end

main()
