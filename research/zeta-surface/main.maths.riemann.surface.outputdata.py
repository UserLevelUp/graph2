"""Additional evaluated zeta rows and a finite explicit-formula prime comparison.

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.rootchecks
publish: graph.riemann.surface.outputdata
publish: graph.riemann.surface.outputdata.review

Does not modify the original surface data or certify a finite/global zero count.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

ROOT = Path(__file__).resolve().parent
PAIR_COUNTS = (0, 5, 10, 29)
SOURCES = [
    {"label": "Montgomery and Vaughan, Explicit formulae, §12.1, (12.1) and Theorem 12.5",
     "url": "https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf"},
    {"label": "NIST DLMF 25.16: Chebyshev psi and distribution of primes",
     "url": "https://dlmf.nist.gov/25.16"},
    {"label": "NIST DLMF 25.10: Hardy Z and critical-line zeros",
     "url": "https://dlmf.nist.gov/25.10"},
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_producer():
    spec = importlib.util.spec_from_file_location("graph_zeta_compute", ROOT / "main.maths.riemann.surface.compute.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sieve(limit):
    flags = [True] * (limit + 1)
    flags[:2] = [False, False]
    for p in range(2, math.isqrt(limit) + 1):
        if flags[p]:
            for n in range(p * p, limit + 1, p):
                flags[n] = False
    return [n for n in range(2, limit + 1) if flags[n]]


def prime_power_reference(limit=100):
    primes = sieve(limit)
    jumps = []
    for p in primes:
        n, exponent = p, 1
        while n <= limit:
            jumps.append({"n": n, "prime": p, "exponent": exponent, "weight": math.log(p)})
            n *= p
            exponent += 1
    jumps.sort(key=lambda p: p["n"])
    for i, jump in enumerate(jumps):
        before = math.fsum(p["weight"] for p in jumps[:i])
        jump.update(before=before, atPsi0=before + jump["weight"] / 2, after=before + jump["weight"])
    return primes, jumps


def psi_reference(x, jumps, midpoint=False):
    # Integer locations are exact; natural logarithm weights are floating point.
    value = math.fsum(j["weight"] for j in jumps if j["n"] <= x)
    if midpoint:
        value -= math.fsum(j["weight"] / 2 for j in jumps if j["n"] == x)
    return value


def explicit_values(x, roots):
    x = np.asarray(x, dtype=float)
    assert np.all(x > 1), "The displayed finite expression is used only for x>1"
    baseline = x - math.log(2 * math.pi) - .5 * np.log1p(-x**-2)
    rho = np.array([complex(p["sigma"], p["t"]) for p in roots])
    terms = -2 * np.real(np.exp(np.log(x)[:, None] * rho[None, :]) / rho[None, :])
    sums = np.cumsum(terms, axis=1)
    values = {str(k): baseline.copy() if k == 0 else baseline + sums[:, k - 1] for k in PAIR_COUNTS}
    return baseline, values


def main():
    compute = load_producer()
    mp.mp.dps = 50
    source = json.loads((ROOT / "surface-data.json").read_text(encoding="utf-8"))
    checks = json.loads((ROOT / "root-checks.json").read_text(encoding="utf-8"))
    found = checks["discoveredRoots"]
    sigma = np.array(source["sigma"], dtype=float)
    heights = np.array([p["t"] for p in found], dtype=float)
    assert len(found) == 29 and len(sigma) == 51
    assert np.all(np.diff(heights) > 0) and heights[0] >= 1 and heights[-1] <= 101
    grid = sigma[None, :] + 1j * heights[:, None]
    values, first, _ = compute.zeta_jet(grid)
    extra_rows = [{"index": i + 1, "t": float(t), "re": values[i].real.tolist(),
                   "im": values[i].imag.tolist(), "gradient": abs(first[i]).tolist()}
                  for i, t in enumerate(heights)]
    roots = []
    for i, p in enumerate(found):
        # Both evaluations are retained. The serialized decimal root differs
        # slightly from the float64 coordinate actually plotted by JavaScript.
        fz = mp.zeta(mp.mpc(p["sigma"], p["t"]))
        hz = mp.zeta(mp.mpc(p["sigmaDecimal"], p["heightDecimal"]))
        lower, upper = mp.mpf(p["heightDecimal"]) - mp.mpf("0.02"), mp.mpf(p["heightDecimal"]) + mp.mpf("0.02")
        zm, zp = mp.siegelz(lower), mp.siegelz(upper)
        roots.append({"index": i + 1, "sigma": p["sigma"], "t": p["t"],
                      "re": float(fz.real), "im": float(fz.imag), "residual": float(abs(fz)),
                      "sigmaDecimal": p["sigmaDecimal"], "heightDecimal": p["heightDecimal"],
                      "highPrecisionRe": float(hz.real), "highPrecisionIm": float(hz.imag),
                      "highPrecisionResidual": float(abs(hz)), "sourceResidual": p["highPrecisionResidual"],
                      "doubleSigmaDeviation": p["doubleSigmaDeviation"],
                      "hardy": {"tMinus": float(lower), "tPlus": float(upper), "zMinus": float(zm),
                                "zPlus": float(zp), "signChange": bool(zm * zp < 0)}})

    primes, jumps = prime_power_reference()
    proper_powers = [j["n"] for j in jumps if j["exponent"] > 1]
    integer_x = list(range(101))
    integer_psi = [psi_reference(n, jumps) for n in integer_x]
    # Decimal tenths are built from integers, so all integer jump locations are
    # represented exactly and midpoint comparison does not use a tolerance.
    x = np.arange(20, 1001, dtype=float) / 10
    baseline, approximations = explicit_values(x, found)
    exact_psi = [psi_reference(float(v), jumps) for v in x]
    exact_psi0 = [psi_reference(float(v), jumps, midpoint=True) for v in x]
    half_x = np.arange(2.5, 100, 1)
    half_truth = np.array([psi_reference(v, jumps) for v in half_x])
    _, half_approx = explicit_values(half_x, found)
    jump_x = np.array([j["n"] for j in jumps], dtype=float)
    _, jump_approx = explicit_values(jump_x, found)
    jump_truth = np.array([j["atPsi0"] for j in jumps])
    errors = []
    for k in PAIR_COUNTS:
        e = half_approx[str(k)] - half_truth
        je = jump_approx[str(k)] - jump_truth
        errors.append({"pairs": k, "halfIntegerCount": len(half_x),
                       "halfIntegerRmse": float(np.sqrt(np.mean(e**2))),
                       "halfIntegerMaxAbs": float(np.max(abs(e))),
                       "jumpMidpointRmse": float(np.sqrt(np.mean(je**2))),
                       "jumpMidpointMaxAbs": float(np.max(abs(je)))})

    limitations = [
        "Finite numerical sampling and Hardy-Z sign observations are not interval-certified zero counts or a new RH proof.",
        "The output coordinates use actual evaluated Re(zeta), t and Im(zeta); geometric overlaps can occur between distinct sigma values.",
        "Only 29 positive-height zeros and their conjugates enter the finite explicit sum; omitted zeros create truncation error and ringing.",
        "The exact infinite explicit formula targets psi0: half the jump weight at a prime power. The right-continuous psi staircase has full jumps.",
        "A jump occurs at every prime power p^k, not only at a prime. The finite sum is not an instant primality test.",
        "The integer comparison coordinate x is different from the zero height t. A zero is not assigned to one prime.",
        "Prime locations come independently from an exact integer sieve; the zero-based approximation is not fitted to those prime locations.",
        "Natural-log weights and reported errors use floating-point arithmetic. No certified bound on the omitted-zero tail is supplied.",
        "Adding zero pairs need not reduce error at every x. The selected finite-window error statistics are empirical comparisons, not a convergence theorem.",
    ]
    data = {"metadata": {"schema": "graph-zeta-output-v1", "traceId": "graph.riemann.surface.outputdata",
                         "domain": {"sigma": [0, 1], "t": [1, 101]},
                         "geometry": "(Re(zeta(sigma+i*t)), t, Im(zeta(sigma+i*t)))",
                         "extraRows": "29 full-sigma rows evaluated at independently refined float64 root heights; merge into the existing grid without clamping coordinates",
                         "rootResiduals": "re/im/residual evaluate actual plotted float coordinates with mpmath at 50 decimal digits; highPrecision fields evaluate stored decimal coordinates; sourceResidual is the historical pre-serialization refinement residual",
                         "hardyCheck": "mpmath siegelz at 50 decimal digits, at each stored decimal height +/-0.02; numerical signs only",
                         "limitations": limitations},
            "sigma": sigma.tolist(), "extraRows": extra_rows, "roots": roots,
            "primes": {"x": x.tolist(), "exactPsi": exact_psi, "exactPsi0": exact_psi0,
                       "baseline": baseline.tolist(), "approximations": {k: v.tolist() for k, v in approximations.items()},
                       "primeList": primes, "properPrimePowers": proper_powers, "jumps": jumps,
                       "integerX": integer_x, "integerPsi": integer_psi,
                       "halfIntegerX": half_x.tolist(), "halfIntegerPsi": half_truth.tolist(),
                       "halfIntegerApproximations": {k: v.tolist() for k, v in half_approx.items()},
                       "errors": errors, "pairCounts": list(PAIR_COUNTS),
                       "zeroPairs": [{"sigma": p["sigma"], "t": p["t"]} for p in found],
                       "formula": "psi_K(x)=x-log(2*pi)-0.5*log(1-x^(-2))-2*Re(sum_{j=1}^K x^(rho_j)/rho_j)",
                       "target": "psi0(x)=(psi(x-)+psi(x+))/2; psi(x)=sum_{p^k<=x} log(p)",
                       "referenceKind": "Exact integer prime-power locations; float64 logarithm weights",
                       "comparisonDomain": [2, 100], "integerReferenceDomain": [0, 100],
                       "note": "The explicit expression is used only for x>1. Integer 0 and 1 are not prime and are retained in the separate integer reference.",
                       "sources": SOURCES}}

    # Independent numeric references, not duplicates of the vectorized formula.
    rng = np.random.default_rng(20261129)
    probes = {(i, j) for i in range(29) for j in (0, 25, 50)}
    probes.update((int(i), int(j)) for i, j in zip(rng.integers(0, 29, 36), rng.integers(0, 51, 36)))
    zeta_errors, derivative_errors = [], []
    for i, j in sorted(probes):
        s = mp.mpc(float(sigma[j]), float(heights[i]))
        zeta_errors.append(abs(values[i, j] - complex(mp.zeta(s))))
        derivative_errors.append(abs(first[i, j] - complex(mp.zeta(s, derivative=1))))
    finite_errors = []
    reference_x = [2.0, 2.5, 4.0, 9.0, 13.7, 25.0, 49.5, 64.0, 81.0, 96.0, 97.0, 99.5, 100.0]
    for value in reference_x:
        mx = mp.mpf(value)
        mb = mx - mp.log(2 * mp.pi) - mp.log(1 - mx**-2) / 2
        _, actual = explicit_values([value], found)
        for k in PAIR_COUNTS:
            total = mp.fsum(mp.re(mp.power(mx, mp.mpc(p["sigma"], p["t"])) / mp.mpc(p["sigma"], p["t"])) for p in found[:k])
            finite_errors.append(abs(actual[str(k)][0] - float(mb - 2 * total)))
    trial_primes = [n for n in range(2, 101) if all(n % d for d in range(2, math.isqrt(n) + 1))]
    assert primes == trial_primes and len(primes) == 25 and primes[-1] == 97
    assert proper_powers == [4, 8, 9, 16, 25, 27, 32, 49, 64, 81]
    assert len(jumps) == 35 and len({j["n"] for j in jumps}) == 35
    assert integer_psi[0] == integer_psi[1] == 0 and integer_psi[95] == integer_psi[96]
    assert abs(integer_psi[97] - integer_psi[96] - math.log(97)) < 1e-12
    assert all(p["hardy"]["signChange"] for p in roots)
    assert max(zeta_errors) < 1e-10 and max(derivative_errors) < 1e-9 and max(finite_errors) < 1e-10
    assert all(p["residual"] < 1e-11 and p["highPrecisionResidual"] < 1e-40 for p in roots)
    assert all(abs(j["atPsi0"] - (j["before"] + j["after"]) / 2) < 1e-12 for j in jumps)
    for j in jumps:
        i = int(j["n"] * 10 - 20)
        assert abs(exact_psi[i] - j["after"]) < 1e-12
        assert abs(exact_psi0[i] - j["atPsi0"]) < 1e-12
    data_path = ROOT / "output-data.json"
    data_path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    record = {"traceId": "graph.riemann.surface.outputdata.review", "passed": True,
              "verifiedAtUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "inputs": {name: {"path": name, "sha256": sha(ROOT / name)} for name in
                         [Path(__file__).name, "main.maths.riemann.surface.compute.py", "surface-data.json", "root-checks.json"]},
              "output": {"path": data_path.name, "sha256": sha(data_path)},
              "results": {"newRows": 29, "sigmaColumns": 51, "newSamples": 1479,
                          "referencePrecision": 50, "zetaReferenceProbes": len(probes),
                          "maximumZetaAbsoluteError": float(max(zeta_errors)),
                          "maximumDerivativeAbsoluteError": float(max(derivative_errors)),
                          "maximumFloatCoordinateRootResidual": max(p["residual"] for p in roots),
                          "maximumSerializedDecimalRootResidual": max(p["highPrecisionResidual"] for p in roots),
                          "hardySignChanges": sum(p["hardy"]["signChange"] for p in roots),
                          "finiteExplicitFormulaReferenceChecks": len(finite_errors),
                          "maximumFiniteFormulaAbsoluteError": float(max(finite_errors)),
                          "primeCount": 25, "properPrimePowerCount": 10, "jumpCount": 35,
                          "primeReference": "Sieve agrees with independent integer trial division for 0..100",
                          "jumpConvention": "All 35 prime-power midpoint and right-continuous values checked",
                          "explicitApproximationErrors": errors},
              "sources": SOURCES, "limitations": limitations}
    (ROOT / "output-validation.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps({"passed": True, **record["results"]}, indent=2))


if __name__ == "__main__":
    main()
