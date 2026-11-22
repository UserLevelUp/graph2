# C2/C3: falsification checks of the finite collision-time certificates.
# Exact Sturm counts at a rational time just inside each bound must still show
# n distinct real roots. Passing samples are regressions, not a general proof.
# consumer: maths.verification.julia.certificate
# consumer: maths.verification.julia
# consumer: maths.polynomial.collision.bound
# consumer: graph.riemann.gap.verify
using Test
using .MathsExact

const CONFIGS = [
    [-3, -1, 1, 3],
    [0, 1, 3, 7],
    [-2, 0, 1, 5, 6],
    [0, 2, 3, 4, 9, 10],
    [-5, -4, 0, 1, 2, 8, 9],
    [0, 1, 2, 3, 4, 5, 6, 7],
]

below(x) = Q(floor(BigInt, 0.999 * x * 4096), 4096)

@testset "main.maths.riemann.certificate" begin
    for roots in CONFIGS
        n, m = length(roots), min_gap(roots)
        D0 = maximum(roots) - minimum(roots)
        T, Tdyn = static_bound(roots), dynamic_bound(roots)
        @testset "roots=$(roots)" begin
            @test D0 >= (n - 1) * m              # packing keeps logs defined
            @test T > m^2 / 8                    # C2 strict improvement
            @test Tdyn > T                       # C3 strict comparison
            @test Tdyn < big(D0)^2 / (16n - 24)  # T_dyn < d/B
            @test Tdyn < virial_upper(roots)     # lower bound below classical upper
            P0 = poly_from_roots(roots)
            @test distinct_real_roots(P0) == n
            @test distinct_real_roots(heat(P0, below(T))) == n
            @test distinct_real_roots(heat(P0, below(Tdyn))) == n
            # Real-rootedness persists in the separating direction, so n simple
            # real roots past the virial bound would contradict it.
            @test distinct_real_roots(heat(P0, virial_upper(roots) + 1)) < n
        end
    end
end
