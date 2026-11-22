#!/usr/bin/env julia
"""
main.maths.riemann Julia verification entry point.

    julia julia-tests/runtests.jl                 # all exact finite-maths checks
    julia julia-tests/runtests.jl --failure-demo  # deliberately false claim; must exit 1
    julia julia-tests/runtests.jl --result FILE   # also write warp-external-result-v1

Uses only Julia stdlib. Checks are exact finite regressions of C2-C5; they do
not prove the all-parameter theorems and say nothing about RH.
"""
# consumer: maths.verification.julia
# consumer: main.maths.riemann.julia-verification
using Test

include("main.maths.riemann.exact.jl")
using .MathsExact

failure_demo = "--failure-demo" in ARGS
result_path = let i = findfirst(==("--result"), ARGS)
    i === nothing ? nothing : ARGS[i + 1]
end

function counts(ts)
    p, f, e, b = ts.n_passed, 0, 0, 0
    for r in ts.results
        if r isa Test.DefaultTestSet
            cp, cf, ce, cb = counts(r); p += cp; f += cf; e += ce; b += cb
        elseif r isa Test.Fail
            f += 1
        elseif r isa Test.Error
            e += 1
        elseif r isa Test.Broken
            b += 1
        end
    end
    p, f, e, b
end

passed = failed = errored = broken = 0
outcome_ok = true
try
    ts = @testset "main.maths.riemann" begin
        include("main.maths.riemann.quartic.test.jl")
        include("main.maths.riemann.certificate.test.jl")
        if failure_demo
            @testset "failure-demo" begin
                # False on purpose: a lower guarantee must not reach the exact collision.
                @test dynamic_bound([-3, -1, 1, 3]) >= 2 // 3
            end
        end
    end
    global passed, failed, errored, broken = counts(ts)
catch err
    err isa Test.TestSetException || rethrow()
    global passed, failed, errored, broken = err.pass, err.fail, err.error, err.broken
    global outcome_ok = false
end

if result_path !== nothing
    total = passed + failed + errored + broken
    open(result_path, "w") do io
        print(io, """{
  "schema": "warp-external-result-v1",
  "kind": "test",
  "outcome": "$(outcome_ok ? "passed" : "failed")",
  "exit_code": $(outcome_ok ? 0 : 1),
  "tests": {
    "discovered": $total,
    "executed": $total,
    "passed": $passed,
    "failed": $(failed + errored),
    "skipped": $broken
  }
}
""")
    end
end
exit(outcome_ok ? 0 : 1)
