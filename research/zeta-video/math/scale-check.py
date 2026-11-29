"""Bounded, reproducible numerical audit; does not regenerate the lab data.

consumer: graph.riemann.video.math
defines: graph.riemann.video.math.scale
publish: graph.riemann.video.math.scale

Run with the zeta-surface virtual environment's Python. These are floating-point
comparisons, not interval certification, an all-height bound, or a root count.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path
import platform
import time

import mpmath as mp
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRODUCER = ROOT / "research/zeta-surface/main.maths.riemann.surface.compute.py"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cjson(z):
    return {"re": float(np.real(z)), "im": float(np.imag(z))}


def scalar_summary(approx, reference):
    error = np.abs(approx - reference)
    scaled = error / np.maximum(1.0, np.abs(reference))
    return {"maxAbsoluteError": float(error.max()),
            "maxScaledError": float(scaled.max())}


def main():
    start = time.perf_counter()
    spec = importlib.util.spec_from_file_location("graph_zeta_compute", PRODUCER)
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    mp.mp.dps = 50
    names = ("zeta", "firstDerivative", "secondDerivative")
    sigmas = (0.0, .25, .5, .75, 1.0)
    heights = (101.0, 500.0, 1000.0, 10000.0)
    groups = []
    for height in heights:
        sample = np.array([complex(sigma, height) for sigma in sigmas])
        ref_start = time.perf_counter()
        reference = np.array([[complex(mp.zeta(mp.mpc(float(s.real), float(s.imag)), derivative=d))
                               for s in sample] for d in range(3)])
        reference_seconds = time.perf_counter() - ref_start
        n = max(128, math.ceil(height / 4) + 32)
        results = {}
        arrays = {}
        for label, count in (("fixed128", 128), ("adaptive", n), ("doubled", 2*n)):
            call_start = time.perf_counter()
            arrays[label] = np.array(producer.zeta_jet(sample, n=count))
            seconds = time.perf_counter() - call_start
            results[label] = {"n": count, "batchSeconds": seconds,
                              "errors": {name: scalar_summary(a, r) for name, a, r in zip(names, arrays[label], reference)}}
        group = {"t": height, "sampleCount": len(sigmas),
                 "mpmathReferenceSeconds": reference_seconds, "methods": results,
                 "adaptiveVsDoubled": {name: scalar_summary(a, b) for name, a, b in zip(names, arrays["adaptive"], arrays["doubled"])},
                 "samples": [{"sigma": sigma, "reference": {name: cjson(reference[d, j]) for d, name in enumerate(names)},
                               "adaptiveAbsoluteErrors": {name: float(abs(arrays["adaptive"][d, j] - reference[d, j])) for d, name in enumerate(names)}}
                              for j, sigma in enumerate(sigmas)]}
        groups.append(group)
        print(json.dumps({"t": height, "n": n, "adaptive": results["adaptive"]}), flush=True)

    root_results = []
    for index in (100, 1000):
        root_start = time.perf_counter()
        rho = mp.zetazero(index)
        float_s = complex(rho)
        base_n = max(128, math.ceil(abs(float_s.imag) / 4) + 32)
        n = 2 * base_n
        candidates = np.array([float_s + delta for delta in (-.01, 0, .01)])
        values, first, second = producer.zeta_jet(candidates, n=n)
        base_values = producer.zeta_jet(candidates, n=base_n)[0]
        reference = [mp.zeta(mp.mpc(float(s.real), float(s.imag))) for s in candidates]
        root_results.append({"index": index, "heightDecimal": mp.nstr(mp.im(rho), 52),
                             "floatInput": cjson(float_s), "n": n, "baseN": base_n,
                             "highPrecisionRootResidual": mp.nstr(abs(mp.zeta(rho)), 12),
                             "floatInputReferenceResidual": float(abs(reference[1])),
                             "adaptiveRootResidual": float(abs(values[1])),
                             "baseNRootResidual": float(abs(base_values[1])),
                             "evaluationNote": "Root neighborhoods use twice the candidate adaptive N; compare baseNRootResidual.",
                             "rootDerivativeMagnitude": float(abs(first[1])),
                             "nearbySigmaSamples": [{"sigma": float(s.real), "t": float(s.imag),
                                                     "absZeta": float(abs(values[j])), "referenceAbsZeta": float(abs(reference[j])),
                                                     "absoluteError": float(abs(values[j] - complex(reference[j])))}
                                                    for j, s in enumerate(candidates)],
                             "seconds": time.perf_counter() - root_start})

    # Independent finite differences of v=Im(zeta) check the coloring quantity.
    fd_results = []
    for height in heights:
        s = mp.mpc("0.5", str(height))
        derivative = mp.zeta(s, derivative=1)
        rows = []
        for step in ("0.01", "0.001"):
            h = mp.mpf(step)
            ds = (mp.im(mp.zeta(s+h)) - mp.im(mp.zeta(s-h))) / (2*h)
            dt = (mp.im(mp.zeta(s+1j*h)) - mp.im(mp.zeta(s-1j*h))) / (2*h)
            rows.append({"step": float(h), "dsigmaError": float(abs(ds-mp.im(derivative))),
                         "dtError": float(abs(dt-mp.re(derivative))),
                         "gradientMagnitudeError": float(abs(mp.sqrt(ds*ds+dt*dt)-abs(derivative)))})
        fd_results.append({"sigma": .5, "t": height, "steps": rows})

    original_files = [ROOT / "research/zeta-surface" / name for name in ("surface-data.json", "surface.npz", "output-data.json", "output-validation.json")]
    result = {
        "traceId": "graph.riemann.video.math.scale", "version": 1,
        "purpose": "Twenty bounded higher-height probes and two reference-root neighborhoods, not a full higher-height render or zero census.",
        "software": {"python": platform.python_version(), "numpy": np.__version__, "mpmath": mp.__version__, "referenceDecimalDigits": mp.mp.dps,
                     "arithmetic": "Euler–Maclaurin: complex128; reference: mpmath at 50 decimal digits, converted to complex128 for error comparison."},
        "method": {"bernoulliCorrections": producer.EM_TERMS,
                   "adaptiveN": "max(128, ceil(abs(t)/4)+32)",
                   "scaledErrorDefinition": "abs(approx-reference)/max(1,abs(reference))",
                   "sigmas": list(sigmas), "heights": list(heights),
                   "referencePointPolicy": "Both evaluators receive exactly the same binary64 input coordinates."},
        "groups": groups, "higherReferenceZeros": root_results,
        "finiteDifferenceGradientChecks": fd_results,
        "hashes": {"script": sha(Path(__file__)), "producer": sha(PRODUCER),
                   "originalData": {str(path.relative_to(ROOT)).replace("\\", "/"): sha(path) for path in original_files}},
        "elapsedSeconds": time.perf_counter()-start,
        "limits": ["Empirical accuracy only; no outward-rounded interval arithmetic or mathematical remainder bound.",
                   "Sparse probes do not establish accuracy between points, completeness of zeros, or mesh fidelity.",
                   "The N rule is a tested heuristic for these points, not an all-height error guarantee.",
                   "Timings are single local runs, not benchmark medians or a general speed guarantee.",
                   "Reference-root checks start with known mpmath roots and are validation, not independent discovery.",
                   "Fixed color range may saturate at greater height; sampling, color normalization and evaluation precision need separate reassessment.",
                   "Radial asinh compression changes distances and curvature, so geometry in compressed coordinates must be identified as such."]
    }
    target = HERE / "scale-check.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps({"output": str(target), "elapsedSeconds": result["elapsedSeconds"], "sha256": sha(target)}), flush=True)


if __name__ == "__main__":
    main()
