# Exact rational helpers for the finite-polynomial heat-flow checks.
# consumer: maths.verification.julia.exact
# consumer: maths.verification.julia
# consumer: graph.riemann.collision.verify
#
# Polynomials are ascending coefficient vectors over Rational{BigInt}.
# Convention: Q_u = exp(u D^2) P_0, so dQ/du = d^2Q/dz^2 (collision-producing
# elapsed time u = -t, matching the working paper).
module MathsExact

export Q, poly_from_roots, deriv, heat, evalp, distinct_real_roots,
       static_bound, dynamic_bound, virial_upper, min_gap

const Q = Rational{BigInt}

trim(p) = (q = copy(p); while length(q) > 1 && iszero(q[end]); pop!(q); end; q)

function poly_from_roots(roots)
    p = Q[1]
    for r in roots
        nxt = zeros(Q, length(p) + 1)
        for (i, c) in enumerate(p)
            nxt[i + 1] += c
            nxt[i] -= Q(r) * c
        end
        p = nxt
    end
    trim(p)
end

deriv(p) = length(p) <= 1 ? Q[0] : trim([Q(i) * p[i + 1] for i in 1:length(p) - 1])

function heat(p0, u)
    u = Q(u)
    out = zeros(Q, length(p0))
    term, k, fact = copy(p0), 0, Q(1)
    while !(length(term) == 1 && iszero(term[1]))
        for i in eachindex(term)
            out[i] += u^k / fact * term[i]
        end
        term = deriv(deriv(term))
        k += 1
        fact *= k
    end
    trim(out)
end

evalp(p, x) = foldr((c, acc) -> c + Q(x) * acc, p; init = Q(0))

function polyrem(a, b)
    a = trim(copy(a))
    while length(a) >= length(b) && !(length(a) == 1 && iszero(a[1]))
        f = a[end] / b[end]
        s = length(a) - length(b)
        for i in eachindex(b)
            a[i + s] -= f * b[i]
        end
        a = trim(a[1:end - 1])
    end
    a
end

iszero_poly(p) = all(iszero, p)
sign_inf(p, pos) = sign(p[end]) * ((pos || iseven(length(p) - 1)) ? 1 : -1)

"Number of distinct real roots, from an exact Sturm sequence."
function distinct_real_roots(p)
    seq = [trim(p), deriv(p)]
    while length(seq[end]) > 1
        r = polyrem(seq[end - 1], seq[end])
        iszero_poly(r) && break
        push!(seq, -r)
    end
    changes(signs) = count(i -> signs[i] * signs[i + 1] < 0, 1:length(signs) - 1)
    lo = filter(!iszero, [sign_inf(s, false) for s in seq])
    hi = filter(!iszero, [sign_inf(s, true) for s in seq])
    changes(lo) - changes(hi)
end

min_gap(roots) = minimum(diff(sort(roots)))

"C2: T = -log(1 - kappa m^2/2)/(4 kappa), kappa = (n-2)/D0^2."
function static_bound(roots)
    n, m = length(roots), min_gap(roots)
    D0 = maximum(roots) - minimum(roots)
    kappa = (n - 2) / big(D0)^2
    -log(1 - kappa * big(m)^2 / 2) / (4kappa)
end

"C3: T_dyn = d[1 - (1-eta)^(B/(A+B))]/B with A=4(n-2), B=16n-24, d=D0^2."
function dynamic_bound(roots)
    n, m = length(roots), big(min_gap(roots))
    d = big(maximum(roots) - minimum(roots))^2
    A, B = 4(n - 2), 16n - 24
    eta = (A + B) * m^2 / (8d)
    d * (1 - (1 - eta)^(big(B) / (A + B))) / B
end

"Classical virial upper bound on the first collision time: V(0)/(2(n-1))."
function virial_upper(roots)
    n = length(roots)
    mean = sum(Q.(roots)) / n
    V = sum((Q(r) - mean)^2 for r in roots) / n
    V / (2(n - 1))
end

end
