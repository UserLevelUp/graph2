# C4/C5: exact quartic calibration and frozen local forecast counterexample.
# consumer: maths.verification.julia.quartic
# consumer: maths.verification.julia
# consumer: maths.polynomial.collision.calibration
# consumer: graph.riemann.collision.verify
using Test
using .MathsExact

@testset "main.maths.riemann.quartic" begin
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
