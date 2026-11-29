# consumer: graph.riemann.surface.data
# consumer: graph.riemann.surface.outputdata
# defines: graph.riemann.video.math.julia
# publish: graph.riemann.video.math.julia
# An independent Julia-library check; no Python evaluator is imported or called.
using JSON3
using SpecialFunctions
using SHA
using Dates

const HERE = @__DIR__
const ROOT = normpath(joinpath(HERE, "..", "..", "..", ".."))
const SURFACE = joinpath(ROOT, "research", "zeta-surface")
sha(path) = bytes2hex(sha256(read(path)))
complex_json(z) = (re=real(z), im=imag(z))

"""Cauchy integral / discrete Fourier estimate of the complex derivative.

Uses only independent SpecialFunctions.zeta values on a radius-r circle. All
circles in this audit avoid the pole. Doubling the circle-node count checks
quadrature sensitivity; it is not a rigorous truncation or roundoff bound.
"""
function cauchy_first(s; radius=0.15, nodes=64)
    coefficient = 0.0 + 0.0im
    for j in 0:nodes-1
        phase = cis(2π*j/nodes)
        coefficient += zeta(s + radius*phase) * conj(phase)
    end
    coefficient / (nodes*radius)
end

function hardy_z(t)
    theta = imag(loggamma(0.25 + 0.5im*t)) - 0.5*t*log(π)
    real(cis(theta)*zeta(0.5 + im*t))
end

function main()
    started = time_ns()
    surface_file = joinpath(SURFACE, "surface-data.json")
    output_file = joinpath(SURFACE, "output-data.json")
    before = Dict("surface-data.json"=>sha(surface_file), "output-data.json"=>sha(output_file))
    data = JSON3.read(read(surface_file, String))
    output = JSON3.read(read(output_file, String))
    # Thresholds fixed before evaluation; binary64 numerical agreement only.
    tolerances = (value=1e-9, gradient=2e-8, derivativeCircleDoubling=2e-8,
                  rootResidual=1e-9, control=1e-13)

    grid_start = time_ns()
    maximum_error, maximum_scaled, worst = 0.0, 0.0, nothing
    finite = true
    count = 0
    for (i,t) in enumerate(data.t), (j,sigma) in enumerate(data.sigma)
        s = ComplexF64(sigma,t)
        reference = zeta(s)
        recorded = ComplexF64(data.re[i][j],data.im[i][j])
        err = abs(reference-recorded)
        finite &= isfinite(real(reference)) && isfinite(imag(reference))
        if err > maximum_error
            maximum_error = err
            worst = (sigma=Float64(sigma),t=Float64(t),julia=complex_json(reference),recorded=complex_json(recorded),absoluteError=err)
        end
        maximum_scaled = max(maximum_scaled,err/max(1,abs(reference)))
        count += 1
    end
    grid_seconds = (time_ns()-grid_start)/1e9
    println("Julia zeta grid: ", count, " points; maximum absolute discrepancy = ", maximum_error)

    gradient_rows = Any[]
    for i in (1,21,101,264,401,701,1001,1401,1801,1981,2001), j in (1,11,26,41,51)
        s = ComplexF64(data.sigma[j],data.t[i])
        first32 = cauchy_first(s; nodes=32)
        first64 = cauchy_first(s; nodes=64)
        dsigma_error = abs(imag(first64)-data.dsigma[i][j])
        dt_error = abs(real(first64)-data.dt[i][j])
        magnitude_error = abs(abs(first64)-data.gradient[i][j])
        push!(gradient_rows,(sigma=real(s),t=imag(s),juliaDerivative=complex_json(first64),
            inputGradient=(dsigma=imag(first64),dt=real(first64),magnitude=abs(first64)),
            absoluteErrors=(dsigma=dsigma_error,dt=dt_error,magnitude=magnitude_error),
            circleDoublingDifference=abs(first64-first32)))
    end
    gradient_max = maximum(max(row.absoluteErrors.dsigma,row.absoluteErrors.dt,row.absoluteErrors.magnitude) for row in gradient_rows)
    circle_max = maximum(row.circleDoublingDifference for row in gradient_rows)
    println("Julia gradient: ",length(gradient_rows)," points; maximum discrepancy = ",gradient_max)

    root_rows = Any[]
    for row in output.roots
        s = ComplexF64(row.sigma,row.t)
        value = zeta(s)
        stored = ComplexF64(row.re,row.im)
        zminus, zplus = hardy_z(row.t-0.02), hardy_z(row.t+0.02)
        push!(root_rows,(index=Int(row.index),sigma=real(s),t=imag(s),juliaValue=complex_json(value),
            residual=abs(value),recordedValueDifference=abs(value-stored),
            hardyBracket=(halfWidth=0.02,zMinus=zminus,zPlus=zplus,signChange=zminus*zplus<0)))
    end
    root_max = maximum(row.residual for row in root_rows)
    sign_changes = Base.count(row->row.hardyBracket.signChange,root_rows)
    controls = [
        (name="zeta(2)=pi^2/6",error=abs(zeta(2.0)-π^2/6)),
        (name="zeta(0)=-1/2",error=abs(zeta(0.0)+0.5)),
        (name="zeta(-2)=0",error=abs(zeta(-2.0)))
    ]
    control_max = maximum(row.error for row in controls)
    unchanged = before == Dict("surface-data.json"=>sha(surface_file),"output-data.json"=>sha(output_file))
    passed = finite && count==102051 && length(root_rows)==29 && maximum_error<tolerances.value &&
        gradient_max<tolerances.gradient && circle_max<tolerances.derivativeCircleDoubling &&
        root_max<tolerances.rootResidual && sign_changes==29 && control_max<tolerances.control && unchanged
    special_source = joinpath(dirname(pathof(SpecialFunctions)),"gamma.jl")
    report = (
        traceId="graph.riemann.video.math.julia",passed=passed,completedUtc=string(now(UTC)),
        environment=(julia=string(VERSION),specialFunctions=string(pkgversion(SpecialFunctions)),json3=string(pkgversion(JSON3)),arithmetic="ComplexF64 / binary64"),
        independentImplementation=(library="SpecialFunctions.jl",method="Independent library zeta implementation with reflection and its own finite sum/Stirling tail. It shares asymptotic-summation ideas with Euler–Maclaurin; this is implementation independence, not independence of every mathematical ingredient.",
            gradient="Cauchy-circle discrete Fourier derivative using only SpecialFunctions.zeta values; 32 versus 64 nodes, radius .15.",
            pythonCalled=false,mpmathCalled=false),
        serializedGridRounding=(decimalPlaces=10,componentHalfUnit=5e-11,complexEuclideanRoundingScale=sqrt(2)*5e-11,
            interpretation="Grid matrices are rounded to 10 decimals before JSON export. Reported discrepancies include this quantization as well as evaluator/roundoff differences; they are not raw evaluator-error estimates. Refined roots retain float64 values."),
        thresholds=tolerances,
        grid=(pointCount=count,sigmaColumns=length(data.sigma),heightRows=length(data.t),maxAbsoluteDiscrepancy=maximum_error,maxScaledDiscrepancy=maximum_scaled,allFinite=finite,worstPoint=worst,elapsedSeconds=grid_seconds),
        gradients=(probeCount=length(gradient_rows),maxComponentOrMagnitudeDiscrepancy=gradient_max,maxCircleDoublingDifference=circle_max,probes=gradient_rows),
        roots=(count=length(root_rows),maxResidual=root_max,hardySignChanges=sign_changes,checks=root_rows),
        controls=controls,originalDataUnchanged=unchanged,
        hashes=(input=before,script=sha(@__FILE__),project=sha(joinpath(HERE,"Project.toml")),manifest=sha(joinpath(HERE,"Manifest.toml")),specialFunctionsGammaSource=sha(special_source)),
        sources=["https://github.com/JuliaMath/SpecialFunctions.jl/tree/v2.9.2", "https://specialfunctions.juliamath.org/latest/functions_list/", "https://dlmf.nist.gov/25.10"],
        limitations=["This is floating-point comparison, not interval-certified arithmetic or a proof of RH.",
            "The value comparison covers all stored original-grid nodes, not the continuum between them or the inserted refined-root rows away from sigma=.5.",
            "Gradient checks cover 55 selected input points; circle-node doubling is empirical and not a certified quadrature bound.",
            "The 29 root coordinates are existing candidates, not roots independently discovered by this Julia run.",
            "Root checks use binary64 coordinates. This run does not verify the separate 50-digit decimal-root residual claims.",
            "Numerical Hardy Z sign changes are cross-checks, not a complete or interval-certified zero census.",
            "The current Julia audit covers t=1..101; it does not validate an entire higher-height mesh."],
        elapsedSeconds=(time_ns()-started)/1e9)
    path = joinpath(HERE,"main.maths.riemann.video.julia.results.json")
    open(path,"w") do io; JSON3.pretty(io,report); end
    println(JSON3.write((passed=passed,gridMax=maximum_error,gradientMax=gradient_max,rootResidualMax=root_max,hardySignChanges=sign_changes,output=path)))
    passed || error("Julia validation exceeded a declared tolerance; inspect the results file.")
end

main()
