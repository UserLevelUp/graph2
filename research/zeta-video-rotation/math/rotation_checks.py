"""Deterministic rotation, zero-pivot, end-on winding, and local-origin checks for Video 2.

defines: graph.riemann.video.rotation.math.data
publish: graph.riemann.video.rotation.math
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.outputdata
consumer: graph.riemann.surface.rootchecks
consumer: graph.zeta.origins
consumer: graph.zeta.contours

Separates exact geometric identities from finite floating-point checks.
Does not modify any upstream data in research/zeta-surface/ or research/zeta-video/.
"""
from __future__ import annotations
import datetime, hashlib, importlib.util, json, math
from pathlib import Path
import numpy as np
import mpmath as mp

HERE = Path(__file__).resolve().parent
VIDEO_ROOT = HERE.parent
PROJECT = VIDEO_ROOT.parents[1]
SURFACE = PROJECT / 'research' / 'zeta-surface'

SPEC = importlib.util.spec_from_file_location('surface_compute', SURFACE / 'main.maths.riemann.surface.compute.py')
COMPUTE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPUTE)
mp.mp.dps = 55


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hardy_theta(t: np.ndarray | float) -> np.ndarray | float:
    if np.ndim(t) == 0:
        val = mp.im(mp.loggamma(mp.mpf('0.25') + 0.5j * mp.mpf(str(t)))) - 0.5 * mp.mpf(str(t)) * mp.log(mp.pi)
        return float(val)
    return np.array([hardy_theta(float(x)) for x in t], dtype=float)


def loop_winding(center: complex, radius: float, samples: int, subtract_anchor: bool = True) -> dict:
    count = abs(samples)
    angles = 2.0 * math.pi * np.arange(count + 1) / samples
    pts = center + radius * np.exp(1j * angles)
    vals = COMPUTE.zeta_jet(pts)[0].astype(np.complex128)
    anchor = complex(COMPUTE.zeta_jet(center)[0].item()) if subtract_anchor else 0j
    shifted = vals - anchor
    ratios = shifted[1:] / shifted[:-1]
    inc = np.angle(ratios)
    max_inc = float(np.max(np.abs(inc)))
    min_mag = float(np.min(np.abs(shifted)))
    if not np.all(np.isfinite(inc)) or min_mag < 1e-11 or max_inc >= math.pi * 0.75:
        raise RuntimeError(f'Unreliable loop sample at center={center}, r={radius}: min_mag={min_mag}, max_inc={max_inc}')
    turns = float(np.sum(inc) / (2.0 * math.pi))
    rounded = int(round(turns))
    if abs(turns - rounded) > 1e-7:
        raise RuntimeError(f'Loop failed to close cleanly: turns={turns}')
    return {
        'radius': radius,
        'samples': samples,
        'turns': turns,
        'winding': rounded,
        'maxAdjacentAngleRadians': max_inc,
        'minShiftedMagnitude': min_mag,
    }


def phase_grid(center: complex, half_width: float = 0.08, n: int = 96, subtract_anchor: bool = True) -> list[list[float]]:
    xs = np.linspace(center.real - half_width, center.real + half_width, n)
    ys = np.linspace(center.imag - half_width, center.imag + half_width, n)
    grid_s = xs[None, :] + 1j * ys[:, None]
    vals = COMPUTE.zeta_jet(grid_s)[0].astype(np.complex128)
    anchor = complex(COMPUTE.zeta_jet(center)[0].item()) if subtract_anchor else 0j
    angles = np.angle(vals - anchor)
    return np.round(angles, 5).tolist()


def rect_winding(s0: float, s1: float, t0: float, t1: float, edge_samples: int, shift: float = 0.0) -> int:
    bottom = np.linspace(s0, s1, edge_samples, endpoint=False) + 1j * t0
    right = s1 + 1j * np.linspace(t0, t1, edge_samples, endpoint=False)
    top = np.linspace(s1, s0, edge_samples, endpoint=False) + 1j * t1
    left = s0 + 1j * np.linspace(t1, t0, edge_samples, endpoint=False)
    s = np.concatenate([bottom, right, top, left, bottom[:1]]) - shift
    f = COMPUTE.zeta_jet(s)[0].astype(np.complex128)
    inc = np.angle(f[1:] / f[:-1])
    turns = float(np.sum(inc) / (2.0 * math.pi))
    rounded = int(round(turns))
    assert abs(turns - rounded) < 1e-7, (turns, rounded)
    return rounded


def main() -> None:
    surface_path = SURFACE / 'surface-data.json'
    output_path = SURFACE / 'output-data.json'
    rootchecks_path = SURFACE / 'root-checks.json'
    symmetry_path = SURFACE / 'symmetry-checks.json'

    surface = json.loads(surface_path.read_text(encoding='utf-8'))
    output = json.loads(output_path.read_text(encoding='utf-8'))
    rootchecks = json.loads(rootchecks_path.read_text(encoding='utf-8'))
    symmetry = json.loads(symmetry_path.read_text(encoding='utf-8'))

    # 1. 3D Rotation around the Zero-Output Axis & False Crossings vs True Zero Pivot
    zero1 = output['roots'][0]
    s_zero1 = complex(float(zero1['sigma']), float(zero1['t']))
    z_zero1 = complex(COMPUTE.zeta_jet(s_zero1)[0].item())

    gram = symmetry['imaginaryPlaneCrossingCounterexample']
    s_gram = complex(0.5, float(gram['t']))
    z_gram = complex(COMPUTE.zeta_jet(s_gram)[0].item())

    # Refine a point on sigma = 0.5 where Re(zeta(0.5 + i t)) = 0 while Im(zeta) != 0 (near t ~ 19.1)
    t_re_zero = float(mp.findroot(lambda tt: mp.re(mp.zeta(mp.mpc('0.5', tt))), mp.mpf('19.1')))
    s_re_zero = complex(0.5, t_re_zero)
    z_re_zero = complex(COMPUTE.zeta_jet(s_re_zero)[0].item())
    assert abs(z_re_zero.real) < 1e-13 and abs(z_re_zero.imag) > 0.25, z_re_zero

    alphas = np.linspace(0.0, 2.0 * math.pi, 145)
    def orbit_trace(z: complex) -> dict:
        sx = np.cos(alphas) * z.real + np.sin(alphas) * z.imag
        dz = -np.sin(alphas) * z.real + np.cos(alphas) * z.imag
        radii = np.hypot(sx, dz)
        max_rad_drift = float(np.max(np.abs(radii - abs(z))))
        return {
            're': float(z.real),
            'im': float(z.imag),
            'absZeta': float(abs(z)),
            'argRadians': float(math.atan2(z.imag, z.real)),
            'sxAtAlpha0_ReView': float(sx[0]),
            'sxAtAlpha90_ImView': float(np.cos(math.pi / 2) * z.real + np.sin(math.pi / 2) * z.imag),
            'maxAbsScreenX': float(np.max(np.abs(sx))),
            'minAbsScreenX': float(np.min(np.abs(sx))),
            'euclideanInvarianceMaxDrift': max_rad_drift,
            'screenXSampled': np.round(sx, 8).tolist(),
        }

    pivot_comparison = {
        'alphasRadians': np.round(alphas, 8).tolist(),
        'zero1': {'label': 'True zero #1 (pinned pivot)', 'sigma': 0.5, 't': float(zero1['t']), **orbit_trace(z_zero1)},
        'gramFalseCrossing': {'label': 'Gram point Im ζ = 0 (false crossing at α = 90°)', 'sigma': 0.5, 't': float(gram['t']), **orbit_trace(z_gram)},
        'realZeroFalseCrossing': {'label': 'Re ζ = 0 point (false crossing at α = 0°)', 'sigma': 0.5, 't': t_re_zero, **orbit_trace(z_re_zero)},
    }
    assert pivot_comparison['zero1']['maxAbsScreenX'] < 1e-13
    assert abs(pivot_comparison['gramFalseCrossing']['sxAtAlpha90_ImView']) < 1e-11
    assert pivot_comparison['gramFalseCrossing']['sxAtAlpha0_ReView'] > 2.34

    # 2. End-On Winding & Radial Compression Phase Invariance
    crit_col = surface['sigma'].index(0.5)
    t_grid = np.array(surface['t'], dtype=float)
    re_crit = np.array([row[crit_col] for row in surface['re']], dtype=float)
    im_crit = np.array([row[crit_col] for row in surface['im']], dtype=float)
    z_crit = re_crit + 1j * im_crit
    thetas = hardy_theta(t_grid)
    hardy_z = np.real(np.exp(1j * thetas) * z_crit)
    reconstructed = np.exp(-1j * thetas) * hardy_z
    hardy_identity_max_err = float(np.max(np.abs(z_crit - reconstructed)))
    assert hardy_identity_max_err < 1e-9, hardy_identity_max_err

    # Radial asinh phase invariance across entire 102,051 grid where |zeta| > 1e-12
    re_all = np.array(surface['re'], dtype=float)
    im_all = np.array(surface['im'], dtype=float)
    r_all = np.hypot(re_all, im_all)
    mask = r_all > 1e-12
    scale_factor = np.ones_like(r_all)
    scale_factor[mask] = np.arcsinh(r_all[mask]) / r_all[mask]
    u_all, v_all = re_all * scale_factor, im_all * scale_factor
    phase_diff = np.angle((u_all[mask] + 1j * v_all[mask]) / (re_all[mask] + 1j * im_all[mask]))
    max_asinh_phase_err = float(np.max(np.abs(phase_diff)))
    assert max_asinh_phase_err < 1e-15, max_asinh_phase_err

    # 3. Local-Origin Winding: 1-turn simple zero vs 2-turn derivative saddles vs shifted center
    # Refine interior strip saddle #1 (right half of strip: sigma ~ 0.964686, t ~ 48.847160)
    saddle_strip_mp = mp.findroot(lambda s: mp.diff(mp.zeta, s), mp.mpc('0.964686', '48.847160'))
    s_saddle_strip = complex(float(mp.re(saddle_strip_mp)), float(mp.im(saddle_strip_mp)))
    # Refine classic right-of-strip derivative zero from ZetaOrigins (sigma ~ 2.463162, t ~ 23.298320)
    saddle_right_mp = mp.findroot(lambda s: mp.diff(mp.zeta, s), mp.mpc('2.463161869454', '23.298320492763'))
    s_saddle_right = complex(float(mp.re(saddle_right_mp)), float(mp.im(saddle_right_mp)))
    s_shifted = s_saddle_right + 0.01

    radii = [0.08, 0.04, 0.01]
    def inspect_center(name: str, c: complex, include_origin_zero_test: bool = True) -> dict:
        val, d1, d2 = [complex(x.item()) for x in COMPUTE.zeta_jet(c)]
        local_128 = [loop_winding(c, r, 128, True) for r in radii]
        local_256 = [loop_winding(c, r, 256, True) for r in radii]
        local_rev = [loop_winding(c, r, -256, True) for r in radii]
        for a, b, rev in zip(local_128, local_256, local_rev):
            assert a['winding'] == b['winding'] == -rev['winding']
        origin_256 = [loop_winding(c, r, 256, False) for r in radii] if include_origin_zero_test else []
        return {
            'name': name,
            'sigma': float(c.real),
            't': float(c.imag),
            'zeta': {'re': float(val.real), 'im': float(val.imag), 'abs': float(abs(val))},
            'zetaPrime': {'re': float(d1.real), 'im': float(d1.imag), 'abs': float(abs(d1))},
            'zetaDoublePrimeAbs': float(abs(d2)),
            'localDifferenceWindings': [x['winding'] for x in local_256],
            'fixedZeroOriginWindings': [x['winding'] for x in origin_256],
            'loops256': local_256,
            'phaseGridLocalDiff': phase_grid(c, 0.08, 96, True),
        }

    c_zero1 = inspect_center('Simple critical-line zero #1', s_zero1, True)
    c_strip_saddle = inspect_center('Strip stationary saddle (ζ′ = 0, σ > ½)', s_saddle_strip, True)
    c_right_saddle = inspect_center('Derivative zero control (ζ′ = 0, σ ≈ 2.463)', s_saddle_right, True)
    c_shifted_ctrl = inspect_center('Shifted center (+0.01 from ζ′ = 0)', s_shifted, True)

    assert c_zero1['localDifferenceWindings'] == [1, 1, 1]
    assert c_zero1['fixedZeroOriginWindings'] == [1, 1, 1]
    assert c_strip_saddle['localDifferenceWindings'] == [2, 2, 2]
    assert c_strip_saddle['fixedZeroOriginWindings'] == [0, 0, 0]
    assert c_right_saddle['localDifferenceWindings'] == [2, 2, 2]
    assert c_right_saddle['fixedZeroOriginWindings'] == [0, 0, 0]
    assert c_shifted_ctrl['localDifferenceWindings'] == [2, 2, 1]

    # 4. Band & Full-Strip Boundary Winding
    edges = [0.26, 0.46, 0.54, 0.74]
    band_counts_16 = [rect_winding(edges[i], edges[i + 1], 13.94, 14.33, 16, 0.0) for i in range(3)]
    band_counts_32 = [rect_winding(edges[i], edges[i + 1], 13.94, 14.33, 32, 0.0) for i in range(3)]
    shifted_band_32 = [rect_winding(edges[i], edges[i + 1], 13.94, 14.33, 32, 0.12) for i in range(3)]
    assert band_counts_16 == band_counts_32 == [0, 1, 0]
    assert shifted_band_32 == [0, 0, 1]

    # Full strip [0, 1] x [1, 101] boundary accumulated phase curve for video plotting
    step = 0.025
    nx, nt = math.ceil(1.0 / step), math.ceil(100.0 / step)
    bottom = np.linspace(0.0, 1.0, nx, endpoint=False) + 1j * 1.0
    right = 1.0 + 1j * np.linspace(1.0, 101.0, nt, endpoint=False)
    top = np.linspace(1.0, 0.0, nx, endpoint=False) + 1j * 101.0
    left = 0.0 + 1j * np.linspace(101.0, 1.0, nt, endpoint=False)
    b_s = np.concatenate([bottom, right, top, left, bottom[:1]])
    b_f = COMPUTE.zeta_jet(b_s)[0].astype(np.complex128)
    b_inc = np.angle(b_f[1:] / b_f[:-1])
    b_turns_curve = np.concatenate([[0.0], np.cumsum(b_inc) / (2.0 * math.pi)])
    b_arc = np.concatenate([[0.0], np.cumsum(np.abs(np.diff(b_s)))])
    b_progress = b_arc / b_arc[-1]
    assert int(round(b_turns_curve[-1])) == 29

    stride = max(1, len(b_progress) // 400)
    idx = np.unique(np.append(np.arange(0, len(b_progress), stride), len(b_progress) - 1))

    result = {
        'traceId': 'graph.riemann.video.rotation.math.data',
        'generatedAtUtc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'certified': False,
        'pivotComparison': pivot_comparison,
        'endOnWinding': {
            'domainT': [1.0, 101.0],
            'thetaAt1': float(thetas[0]),
            'thetaAt101': float(thetas[-1]),
            'carrierTurns': float(-(thetas[-1] - thetas[0]) / (2.0 * math.pi)),
            'hardyDecompositionMaxError': hardy_identity_max_err,
            'asinhPhaseInvarianceMaxRadians': max_asinh_phase_err,
            'criticalZeroCountInWindow': len(output['roots']),
        },
        'localOrigins': {
            'radii': radii,
            'centers': [c_zero1, c_strip_saddle, c_right_saddle, c_shifted_ctrl],
            'translationInvarianceIdentity': '(zeta(s) + C) - (zeta(c) + C) == zeta(s) - zeta(c)',
            'speiserContext': 'Speiser (1934): RH is equivalent to zeta_prime(s) != 0 throughout 0 < Re(s) < 1/2. Both tested derivative zeros lie at Re(s) > 1/2; finite loops do not prove global exclusion.',
        },
        'boundaryWinding': {
            'firstZeroBands': {
                'sigmaEdges': edges,
                'tRange': [13.94, 14.33],
                'zetaBandTurns': band_counts_32,
                'shiftedControlTurns': shifted_band_32,
            },
            'fullStrip': {
                'sigmaRange': [0.0, 1.0],
                'tRange': [1.0, 101.0],
                'step': step,
                'totalTurns': float(b_turns_curve[-1]),
                'roundedTurns': int(round(b_turns_curve[-1])),
                'discoveredInteriorRoots': rootchecks['summary']['discoveredCount'],
                'sampledProgress': np.round(b_progress[idx], 6).tolist(),
                'sampledTurns': np.round(b_turns_curve[idx], 6).tolist(),
            },
        },
        'sourceHashes': {
            'surface-data.json': sha(surface_path),
            'output-data.json': sha(output_path),
            'root-checks.json': sha(rootchecks_path),
            'symmetry-checks.json': sha(symmetry_path),
            'rotation_checks.py': sha(Path(__file__)),
        },
    }

    out_file = HERE / 'rotation-data.json'
    out_file.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({
        'output': str(out_file),
        'sha256': sha(out_file),
        'zero1MaxScreenX': pivot_comparison['zero1']['maxAbsScreenX'],
        'gramScreenXAt90': pivot_comparison['gramFalseCrossing']['sxAtAlpha90_ImView'],
        'gramScreenXAt0': pivot_comparison['gramFalseCrossing']['sxAtAlpha0_ReView'],
        'asinhPhaseMaxErr': max_asinh_phase_err,
        'localWindings': {c['name']: c['localDifferenceWindings'] for c in result['localOrigins']['centers']},
        'fullStripTurns': result['boundaryWinding']['fullStrip']['roundedTurns'],
    }, indent=2))


if __name__ == '__main__':
    main()
