# Tests for main.maths.riemann.exact.jl (paired by Eventness name: exact -> exact.test).
# quartic: C4 exact quartic calibration and C5 frozen local forecast counterexample.
# certificate: C2/C3 falsification checks of the finite collision-time certificates.
# Exact Sturm counts at a rational time just inside each bound must still show
# n distinct real roots. Passing samples are regressions, not a general proof.
# consumer: maths.verification.julia.exact
# consumer: maths.verification.julia.quartic
# consumer: maths.verification.julia.certificate
# consumer: maths.verification.julia
# consumer: maths.polynomial.collision.calibration
# consumer: maths.polynomial.collision.bound
# consumer: graph.riemann.collision.verify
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

@testset "main.maths.riemann.exact" begin
    @testset "quartic" begin
        roots = [-3, -1, 1, 3]
        P0 = poly_from_roots(roots)
        @test P0 == Q[9, 0, -10, 0, 1]

        closed(u) = Q[9 - 20u + 12u^2, 0, -(10 - 12u), 0, 1]
        for u in (Q(0), Q(1, 7), Q(17, 32), Q(3, 5), Q(2, 3), Q(7, 10), Q(5, 6))
            @test heat(P0, u) == closed(u)
        end
        # dQ/du of the closed form equals d2Q/dz2 (checked at u = 1/3).
        u = Q(1, 3)
        @test Q[-20 + 24u, 0, 12] == deriv(deriv(closed(u)))

        @test heat(P0, Q(2, 3)) == poly_from_roots([-1, -1, 1, 1])
        disc(u) = (10 - 12u)^2 - 4(9 - 20u + 12u^2)
        for u in (Q(0), Q(1, 2), Q(2, 3), Q(7, 10), Q(1))
            @test disc(u) == 32 * (3u - 2) * (u - 1)
        end

        @test distinct_real_roots(heat(P0, Q(17, 32))) == 4
        @test distinct_real_roots(heat(P0, Q(3, 5))) == 4
        @test distinct_real_roots(heat(P0, Q(2, 3))) == 2
        @test distinct_real_roots(heat(P0, Q(7, 10))) == 0

        T, Tdyn = static_bound(roots), dynamic_bound(roots)
        @test isapprox(T, big"0.530024"; atol = 1e-6)
        @test isapprox(Tdyn, big"0.539719"; atol = 1e-6)
        @test 1 // 2 < T < Tdyn < 2 // 3 < virial_upper(roots)
        @test virial_upper(roots) == Q(5, 6)

        # C5: frozen forecast F_u(0) = 9 - 20u predicts a centre collision at
        # u = 9/20, but the exact value there is positive.
        @test 9 - 20 * Q(9, 20) == 0
        @test evalp(heat(P0, Q(9, 20)), 0) == Q(243, 100)
        for u in (Q(0), Q(9, 20), Q(5, 6), Q(3))
            @test 9 - 20u + 12u^2 == 12(u - Q(5, 6))^2 + Q(2, 3)
        end
    end

    @testset "certificate" begin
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
end
