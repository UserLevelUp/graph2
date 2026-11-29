"""Reproducible numerical geometry for the imaginary Riemann zeta surface.

consumer: graph.riemann.surface
defines: graph.riemann.surface.data
publish: graph.riemann.surface.data

Run from any directory; data defaults to this script's directory. This is a
floating-point visualization experiment, not an interval-certified zero count.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import time

import contourpy
import mpmath as mp
import numpy as np
from scipy.ndimage import minimum_filter, maximum_filter
from scipy.optimize import root


TRACE = "graph.riemann.surface.data"
EM_TERMS = 12
mp.mp.dps = 40
BERNOULLI = [float(mp.bernoulli(2 * r) / mp.factorial(2 * r))
             for r in range(1, EM_TERMS + 1)]


def zeta_jet(s: np.ndarray | complex, n: int = 128):
    """Zeta and its first two complex derivatives using Euler--Maclaurin.

    Differentiate the finite sum and every EM tail term analytically. A rising
    factorial and its two derivatives are accumulated without division by s+j,
    including at sigma=0. t>=1 stays away from the simple pole at s=1.
    """
    source = np.asarray(s, dtype=np.complex128)
    flat = source.reshape(-1)
    output = [np.empty(flat.size, dtype=np.complex128) for _ in range(3)]
    log_k = np.log(np.arange(1, n, dtype=np.float64))
    log_n = math.log(n)
    for offset in range(0, flat.size, 2048):
        block = flat[offset:offset + 2048]
        terms = np.exp(-block[:, None] * log_k)
        value = terms.sum(axis=1)
        first = (-terms * log_k).sum(axis=1)
        second = (terms * log_k**2).sum(axis=1)
        exp_n = np.exp(-block * log_n)
        q = block - 1
        value += n * exp_n / q + 0.5 * exp_n
        first += n * exp_n * (-log_n / q - 1 / q**2) - 0.5 * log_n * exp_n
        second += n * exp_n * (log_n**2 / q + 2 * log_n / q**2 + 2 / q**3) + 0.5 * log_n**2 * exp_n
        p = np.ones_like(block)
        p1 = np.zeros_like(block)
        p2 = np.zeros_like(block)
        for j in range(2 * EM_TERMS - 1):
            factor = block + j
            p2, p1, p = p2 * factor + 2 * p1, p1 * factor + p, p * factor
            if j % 2 == 0:
                r = j // 2 + 1
                scale = BERNOULLI[r - 1] * n**(-2 * r + 1) * exp_n
                value += scale * p
                first += scale * (p1 - log_n * p)
                second += scale * (p2 - 2 * log_n * p1 + log_n**2 * p)
        for dst, src in zip(output, (value, first, second)):
            dst[offset:offset + block.size] = src
    return tuple(part.reshape(source.shape) for part in output)


def geometry(s: np.ndarray | complex):
    zeta, first, second = zeta_jet(s)
    fx, fy = first.imag, first.real
    fxx, fxy, fyy = second.imag, second.real, -second.imag
    q = 1 + abs(first)**2
    gaussian = -(abs(second)**2) / q**2
    mean = ((1 + fy**2) * fxx - 2 * fx * fy * fxy + (1 + fx**2) * fyy) / (2 * q**1.5)
    return dict(re=zeta.real, im=zeta.imag, gradient=abs(first), dsigma=fx, dt=fy,
                k=gaussian, h=mean, zeta=zeta, first=first, second=second,
                dss=fxx, dst=fxy, dtt=fyy)


def stats(a):
    return {"minimum": float(np.min(a)), "maximum": float(np.max(a)),
            "median": float(np.median(a)), "p95": float(np.quantile(a, .95)),
            "p99": float(np.quantile(a, .99))}


def probe_validation():
    rng = np.random.default_rng(20261129)
    samples = [complex(x, y) for x in (0, .5, 1) for y in (1, 14.1347251417347, 50, 100, 101)]
    samples += [complex(x, y) for x, y in zip(rng.uniform(0, 1, 45), rng.uniform(1, 101, 45))]
    approximate = zeta_jet(np.array(samples))
    reference = [[], [], []]
    for s in samples:
        ms = mp.mpc(float(s.real), float(s.imag))
        reference[0].append(complex(mp.zeta(ms)))
        reference[1].append(complex(mp.zeta(ms, derivative=1)))
        reference[2].append(complex(mp.zeta(ms, derivative=2)))
    errors = [abs(a - np.array(b)) for a, b in zip(approximate, reference)]
    results = {name: {"maxAbsoluteError": float(error.max()),
                       "maxScaledError": float(np.max(error / np.maximum(1, abs(np.array(ref)))))}
               for name, error, ref in zip(("zeta", "firstDerivative", "secondDerivative"), errors, reference)}
    # Check finite differences independently against the analytic jet for both
    # coordinate directions. Central differences converge at second order until
    # floating-point cancellation dominates (steps here are deliberately larger).
    fd = []
    check_s = np.array([.17 + 7.3j, .5 + 14.13j, .83 + 55.4j, .5 + 99.1j])
    base, first, second = zeta_jet(check_s)
    for h in (.02, .01, .005):
        sxp = zeta_jet(check_s + h)[0].imag
        sxm = zeta_jet(check_s - h)[0].imag
        typ = zeta_jet(check_s + 1j * h)[0].imag
        tym = zeta_jet(check_s - 1j * h)[0].imag
        corner = [zeta_jet(check_s + h * (a + 1j * b))[0].imag
                  for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
        errors_here = {
            "dsigma": float(abs((sxp - sxm) / (2*h) - first.imag).max()),
            "dt": float(abs((typ - tym) / (2*h) - first.real).max()),
            "dss": float(abs((sxp - 2*base.imag + sxm) / h**2 - second.imag).max()),
            "dtt": float(abs((typ - 2*base.imag + tym) / h**2 + second.imag).max()),
            "dst": float(abs((corner[0] - corner[1] - corner[2] + corner[3]) / (4*h**2) - second.real).max()),
        }
        fd.append({"step": h, "maxAbsoluteErrors": errors_here})
    fd_decreases = all(fd[k+1]["maxAbsoluteErrors"][name] < fd[k]["maxAbsoluteErrors"][name]
                       for name in fd[0]["maxAbsoluteErrors"] for k in range(2))
    return {"reference": "mpmath.zeta at 40 decimal digits; 60 fixed/seeded probes", "seed": 20261129,
            "probeCount": len(samples), "precisionDecimalDigits": 40, "results": results,
            "finiteDifferenceChecks": fd, "finiteDifferenceErrorsDecrease": fd_decreases,
            "pass": all(e.max() < 2e-9 for e in errors) and fd_decreases}


def zero_markers():
    zeros = []
    for index in range(1, 100):
        zero = mp.zetazero(index)
        if mp.im(zero) > 101:
            break
        if mp.im(zero) < 1:
            continue
        s = complex(zero)
        zeta, first, _ = zeta_jet(s)
        high_residual = abs(mp.zeta(zero))
        zeros.append({"index": index, "sigma": s.real, "t": s.imag,
                      "re": float(zeta.real), "im": float(zeta.imag),
                      "residual": float(abs(zeta)), "referenceResidual": float(high_residual),
                      "gradient": float(abs(first)), "heightDecimal": str(mp.im(zero))})
    return zeros


def stationary_points(sigma, t, g):
    minima = g["gradient"] == minimum_filter(g["gradient"], size=5)
    indices = np.argwhere(minima)
    found = []
    for row, col in indices:
        guess = [sigma[col], t[row]]
        def equations(v):
            first = zeta_jet(complex(*v))[1]
            return [float(first.real), float(first.imag)]
        def jacobian(v):
            second = zeta_jet(complex(*v))[2]
            return [[float(second.real), -float(second.imag)], [float(second.imag), float(second.real)]]
        result = root(equations, guess, jac=jacobian, tol=1e-11)
        x, y = result.x
        if not result.success or not (0 <= x <= 1 and 1 <= y <= 101):
            continue
        if any(abs(complex(x-p["sigma"], y-p["t"])) < 1e-5 for p in found):
            continue
        here = geometry(complex(x, y))
        if float(here["gradient"]) > 1e-8:
            continue
        found.append({"kind": "stationary-saddle", "sigma": float(x), "t": float(y),
                      "z": float(here["im"]), "gradient": float(here["gradient"]),
                      "k": float(here["k"]), "absZeta": float(abs(here["zeta"])),
                      "secondDerivativeMagnitude": float(abs(here["second"]))})
    return sorted(found, key=lambda p: p["t"])


def refine_edge_contour(line, kind, dsigma, dt):
    """Refine contourpy's edge crossings while retaining its grid connectivity.

    Vertices lie on a horizontal or vertical grid edge. Solve on that same edge
    by bracketed Newton steps, so refinement does not drag a boundary vertex out
    of the domain or silently infer a different contour topology.
    """
    points = line.copy()
    fixed_sigma = abs(points[:, 0] / dsigma - np.rint(points[:, 0] / dsigma)) < 1e-7
    start = np.where(fixed_sigma, points[:, 1] - 1, points[:, 0])
    step = np.where(fixed_sigma, dt, dsigma)
    low = np.floor(start / step + 1e-10) * step
    high = low + step
    parameter = start.copy()

    def evaluate(v):
        inputs = np.where(fixed_sigma, points[:, 0] + 1j * (1 + v), v + 1j * points[:, 1])
        z, zp, zpp = zeta_jet(inputs)
        if kind == "imaginary-zero":
            return z.imag, np.where(fixed_sigma, zp.real, zp.imag)
        if kind == "real-zero":
            return z.real, np.where(fixed_sigma, -zp.imag, zp.real)
        return zp.real, np.where(fixed_sigma, -zpp.imag, zpp.real)

    low_value, _ = evaluate(low)
    for _ in range(35):
        value, derivative = evaluate(parameter)
        done = abs(value) < 2e-11
        if done.all():
            break
        same_sign = np.signbit(value) == np.signbit(low_value)
        low = np.where(~done & same_sign, parameter, low)
        low_value = np.where(~done & same_sign, value, low_value)
        high = np.where(~done & ~same_sign, parameter, high)
        with np.errstate(divide="ignore", invalid="ignore"):
            proposed = parameter - value / derivative
        proposed = np.where(np.isfinite(proposed) & (proposed > low) & (proposed < high), proposed, (low + high) / 2)
        parameter = np.where(done, parameter, proposed)
    points[:, 0] = np.where(fixed_sigma, points[:, 0], parameter)
    points[:, 1] = np.where(fixed_sigma, 1 + parameter, points[:, 1])
    return points


def contours(sigma, t, g):
    output = []
    residuals = {}
    for kind, field in (("imaginary-zero", g["im"]), ("real-zero", g["re"]), ("section-extremum", g["dt"])):
        cg = contourpy.contour_generator(x=sigma, y=t, z=field, name="serial", corner_mask=False)
        lines = cg.lines(0.0)
        errors = []
        for line in lines:
            if len(line) < 2:
                continue
            line = refine_edge_contour(line, kind, sigma[1]-sigma[0], t[1]-t[0])
            values, first, second = zeta_jet(line[:, 0] + 1j * line[:, 1])
            errors.extend(abs(values.imag if kind == "imaginary-zero" else values.real if kind == "real-zero" else first.real))
            points = np.column_stack((line, np.zeros(len(line)) if kind == "imaginary-zero" else values.imag))
            if kind != "section-extremum":
                output.append({"kind": kind, "points": points.tolist()})
            else:
                # These are extrema of each fixed-sigma t section, not intrinsic
                # differential-geometric ridge lines. Split when concavity flips.
                labels = np.where(-second.imag < 0, "ridge", "valley")
                start = 0
                for end in range(1, len(points) + 1):
                    if end == len(points) or labels[end] != labels[start]:
                        if end - start >= 2:
                            output.append({"kind": str(labels[start]), "points": points[start:end].tolist()})
                        start = end
        residuals[kind] = {"pathCount": len(lines), "maxAbsoluteContourResidual": float(max(errors, default=0)),
                           "note": "Grid-edge crossings refined by bracketed Newton steps; connectivity still inferred from finite grid. Line segments between vertices approximate level sets."}
    return output, residuals


def separated_grid_features(sigma, t, field, kind, count=8):
    candidates = np.argwhere(field == maximum_filter(field, size=(11, 3)))
    candidates = sorted(candidates, key=lambda p: field[tuple(p)], reverse=True)
    selected = []
    for row, col in candidates:
        x, y = float(sigma[col]), float(t[row])
        if any(abs(y - p["t"]) < 2 and abs(x - p["sigma"]) < .3 for p in selected):
            continue
        selected.append({"kind": kind, "sigma": x, "t": y, "value": float(field[row, col]),
                         "boundary": bool(row in (0, len(t)-1) or col in (0, len(sigma)-1))})
        if len(selected) == count:
            break
    return selected


def write_json(path, data):
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")


def validate_features(features):
    maxima = {name: 0.0 for name in ("zeta", "firstDerivative", "secondDerivative", "k", "h")}
    for p in features:
        s = complex(p["sigma"], p["t"])
        value = geometry(s)
        ms = mp.mpc(s.real, s.imag)
        z, zp, zpp = (mp.zeta(ms, derivative=order) for order in range(3))
        fx, fy, fxx, fxy, fyy = mp.im(zp), mp.re(zp), mp.im(zpp), mp.re(zpp), -mp.im(zpp)
        denominator = 1 + fx**2 + fy**2
        k = (fxx*fyy-fxy**2) / denominator**2
        h = ((1+fy**2)*fxx-2*fx*fy*fxy+(1+fx**2)*fyy) / (2*denominator**mp.mpf('1.5'))
        for name, actual, reference in zip(maxima, (value["zeta"], value["first"], value["second"], value["k"], value["h"]), (z,zp,zpp,k,h)):
            maxima[name] = max(maxima[name], float(abs(complex(actual)-complex(reference))))
    return {"pointCount": len(features), "precisionDecimalDigits": 40,
            "maxAbsoluteErrors": maxima, "pass": all(e < 2e-9 for e in maxima.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    sigma = np.linspace(0, 1, 51)
    t = np.linspace(1, 101, 2001)
    inputs = sigma[None, :] + 1j * t[:, None]
    g = geometry(inputs)
    print(f"Computed {inputs.size} points and analytic derivatives", flush=True)
    finer = zeta_jet(inputs, n=256)
    convergence = {name: float(np.max(abs(g[key] - other)))
                   for name, key, other in zip(("zeta", "firstDerivative", "secondDerivative"), ("zeta", "first", "second"), finer)}
    del finer
    kt, ks = np.gradient(g["k"], t, sigma, edge_order=2)
    g["curvatureChange"] = np.hypot(ks, kt)
    validation = probe_validation()
    validation.update({"traceId": TRACE, "gridPointCount": inputs.size,
                       "fullGridN128vsN256MaxAbsoluteDifference": convergence,
                       "gaussianCurvatureMaximum": float(g["k"].max()),
                       "allGridValuesFinite": bool(all(np.isfinite(a).all() for a in g.values()))})
    # Spatial step refinement for a high-change interior patch: curvature is
    # analytic, its spatial gradient is estimated by finite differences.
    interior = g["curvatureChange"][1:-1, 1:-1]
    iy, ix = np.unravel_index(np.argmax(interior), interior.shape)
    center = complex(sigma[ix+1], t[iy+1])
    curvature_refinement = []
    for factor in (1, .5, .25):
        dx, dy = .02 * factor, .05 * factor
        kxp, kxm = geometry(center+dx)["k"], geometry(center-dx)["k"]
        kyp, kym = geometry(center+1j*dy)["k"], geometry(center-1j*dy)["k"]
        value = math.hypot(float((kxp-kxm)/(2*dx)), float((kyp-kym)/(2*dy)))
        curvature_refinement.append({"dsigma": dx, "dt": dy, "magnitude": value})
    validation["curvatureChangeRefinement"] = {"sigma": center.real, "t": center.imag,
                                               "estimates": curvature_refinement}
    midpoints = (sigma[:-1] + .01)[None, :] + 1j * (t[:-1] + .025)[:, None]
    midpoint_height = zeta_jet(midpoints)[0].imag
    interpolated_height = (g["im"][:-1, :-1] + g["im"][:-1, 1:] + g["im"][1:, :-1] + g["im"][1:, 1:]) / 4
    interpolation_error = abs(midpoint_height - interpolated_height)
    validation["bilinearMidpointHeightCheck"] = {"cellCount": midpoint_height.size,
        "maxAbsoluteError": float(interpolation_error.max()), "p95AbsoluteError": float(np.quantile(interpolation_error, .95)),
        "note": "Sampled cell-center interpolation check, not a uniform error bound; rendering triangulation may differ."}
    print("Reference and finite-difference validation complete", flush=True)
    zeros = zero_markers()
    stationary = stationary_points(sigma, t, g)
    paths, contour_validation = contours(sigma, t, g)
    curvature_features = separated_grid_features(sigma, t, g["curvatureChange"], "rapid-curvature-change")
    steep_features = separated_grid_features(sigma, t, g["gradient"], "steep-region", 6)
    for p in curvature_features + steep_features:
        here = geometry(complex(p["sigma"], p["t"]))
        p.update({"z": float(here["im"]), "gradient": float(here["gradient"]),
                  "k": float(here["k"]), "absZeta": float(abs(here["zeta"]))})
    features = stationary + curvature_features + steep_features
    validation["selectedFeatureChecks"] = validate_features(features)
    validation["contours"] = contour_validation
    validation["zeroMarkers"] = {"count": len(zeros), "maxResidual": max(p["residual"] for p in zeros),
                                  "source": "mpmath.zetazero(n), 40 dps, filtered to 1<=t<=101",
                                  "independentExhaustiveZeroCount": False}
    validation["stationaryPoints"] = {
        "count": len(stationary),
        "maxMpmathDerivativeResidual": max(float(abs(mp.zeta(mp.mpc(p["sigma"], p["t"]), derivative=1))) for p in stationary),
        "search": "Newton solves seeded at local minima of sampled abs(zeta'); not an exhaustive count"}
    validation["pass"] &= (all(v < 2e-9 for v in convergence.values()) and validation["allGridValuesFinite"]
                           and validation["zeroMarkers"]["maxResidual"] < 2e-9
                           and validation["selectedFeatureChecks"]["pass"]
                           and all(v["maxAbsoluteContourResidual"] < 1e-9 for v in contour_validation.values()))
    metadata = {
        "schema": "graph-zeta-surface-v1", "traceId": TRACE,
        "formula": "(sigma,t,Im(zeta(sigma+i*t)))",
        "domain": {"sigma": [0, 1], "t": [1, 101]},
        "grid": {"sigmaCount": len(sigma), "tCount": len(t), "dsigma": .02, "dt": .05, "pointCount": inputs.size,
                 "arrayOrder": "rows=t,columns=sigma"},
        "numerics": {"method": "Euler-Maclaurin with analytic first and second derivatives", "N": 128,
                     "bernoulliTerms": EM_TERMS, "arithmetic": "complex128", "jsonDecimals": 10,
                     "jsonRoundingNote": "Grid scalar matrices round to 10 decimals; contour vertices and refined features retain float64 coordinates.",
                     "fullPrecisionData": "surface.npz"},
        "gradient": {"definition": "(Im(zeta'),Re(zeta'))", "magnitude": "abs(zeta')", "units": "Original sigma,t coordinates; independent of camera/display aspect"},
        "curvature": {"gaussian": "-abs(zeta'')^2/(1+abs(zeta')^2)^2", "mean": "[(1+fy^2)fxx-2fx*fy*fxy+(1+fx^2)fyy]/[2(1+fx^2+fy^2)^(3/2)]",
                      "change": "Magnitude of finite-difference gradient of Gaussian curvature in original coordinates",
                      "gaussianNonpositive": True},
        "color": {"quantity": "gradient", "minimum": 0.0, "maximum": float(g["gradient"].max()),
                  "scale": "linear", "palette": "continuous cool-to-warm", "clipped": False},
        "zeroMarkerNote": "Numerically located critical-line zeros, evaluated independently of the surface grid. Plane crossing alone is not a zeta zero.",
        "contourNote": "Grid contour connectivity with refined edge roots; segments remain approximate. Ridge/valley denotes fixed-sigma t-sectional extrema, not an intrinsic ridge detector.",
        "stationaryPointNote": "Newton solves seeded at sampled gradient minima; reported stationary points are not an exhaustive count.",
        "geometryNote": "A single-valued graph is an embedded smooth surface here: no self-intersections, overhangs or topological reconnections. Apparent folds are viewing effects or corrugations.",
        "limitations": ["The real component is computed and available in hover/data, but is not a fourth spatial axis.",
                        "Finite sampling cannot rule out sub-grid features; numerical validation is not interval certification.",
                        "The visualization neither proves RH nor supplies a primality test."]}
    findings = {"traceId": TRACE, "summaryStatistics": {name: stats(g[name]) for name in ("im", "re", "gradient", "k", "h", "curvatureChange")},
                "zeroCount": len(zeros), "zeroTBounds": [zeros[0]["t"], zeros[-1]["t"]],
                "stationarySaddles": stationary, "rapidCurvatureRegions": curvature_features,
                "steepRegions": steep_features, "contours": contour_validation,
                "interpretation": ["Corrugated saddle-shaped sheet; Gaussian curvature is nonpositive everywhere by harmonicity, independently of this numerical sample.",
                                   "Sections have alternating ridges and valleys, without interior strict maxima/minima of the full harmonic surface.",
                                   "Im(zeta)=0 is a network of plane-crossing curves. Actual zeros also require Re(zeta)=0.",
                                   "Zeta zeros need not have zero gradient; slope coloring does not uniquely identify zeros.",
                                   "Stationary points of this height surface are zeros of zeta', and generally are not zeros of zeta.",
                                   "Distinct high-curvature patches and variable ridge spacing are exploratory geometric observations, not newly established number-theoretic structure."]}
    np.savez_compressed(args.output / "surface.npz", sigma=sigma, t=t, **g)
    payload = {"metadata": metadata, "sigma": sigma.tolist(), "t": t.tolist(),
               **{name: np.round(g[name], 10).tolist() for name in ("re", "im", "gradient", "dsigma", "dt", "k", "h", "curvatureChange")},
               "zeros": zeros, "contours": paths, "features": features}
    write_json(args.output / "surface-data.json", payload)
    write_json(args.output / "findings.json", findings)
    validation["elapsedSeconds"] = time.perf_counter() - started
    validation["sourceSha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    validation["artifactSha256"] = {name: hashlib.sha256((args.output / name).read_bytes()).hexdigest()
                                    for name in ("surface.npz", "surface-data.json", "findings.json")}
    write_json(args.output / "validation.json", validation)
    print(json.dumps({"pass": validation["pass"], "points": inputs.size, "zeros": len(zeros), "stationarySaddles": len(stationary),
                      "contourPaths": len(paths), "seconds": validation["elapsedSeconds"], "convergence": convergence}, indent=2), flush=True)
    if not validation["pass"]:
        raise SystemExit("Numerical checks failed; do not present this artifact as validated.")


if __name__ == "__main__":
    main()
