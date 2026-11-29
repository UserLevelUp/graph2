"""Numerical reflection diagnostics for completed zeta, using unrounded NPZ data.

consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.strip
publish: graph.riemann.surface.symmetry

Run with the project's zeta-surface Python environment. This verifies numerical
consistency with an established identity; it is neither a new theorem nor an RH
proof. The diagram is a standalone scientific artifact.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import platform

import mpmath as mp
import numpy as np
import scipy
from scipy.special import loggamma
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
PRECISION = 50
SEED = 20261129
NUMERICAL_TOLERANCE = 1e-8
BG, FG = '#0b1220', '#dce7f4'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mp_xi(s):
    return mp.mpf('0.5') * s * (s - 1) * mp.power(mp.pi, -s / 2) * mp.gamma(s / 2) * mp.zeta(s)


def mp_pair(value):
    return {'re': mp.nstr(mp.re(value), PRECISION), 'im': mp.nstr(mp.im(value), PRECISION)}


def relative_error(a, b):
    """No unit floor: even a very small pair is compared at its own magnitude."""
    denominator = max(abs(a), abs(b))
    return abs(a - b) / denominator if denominator != 0 else mp.nan


def main():
    source = ROOT / 'surface.npz'
    with np.load(source) as stored:
        sigma = stored['sigma'].copy()
        t = stored['t'].copy()
        zeta = stored['zeta'].copy()
        derivative = stored['first'].copy()
    s = sigma[None, :] + 1j * t[:, None]
    # loggamma avoids constructing very large/small factors separately.
    factor = .5 * s * (s - 1) * np.exp(loggamma(s / 2) - .5 * s * np.log(np.pi))
    xi = factor * zeta
    mirrored = xi[:, ::-1]
    numerator = np.abs(mirrored - xi.conjugate())
    denominator = np.maximum(np.abs(mirrored), np.abs(xi))
    valid = denominator > 0
    residual = np.full(denominator.shape, np.nan)
    np.divide(numerator, denominator, out=residual, where=valid)
    worst = np.unravel_index(np.nanargmax(residual), residual.shape)
    near_zero = np.abs(zeta) < .01
    critical_col = int(np.flatnonzero(sigma == .5)[0])
    row20 = int(np.argmin(abs(t - 20)))
    assert t[row20] == 20

    mp.mp.dps = PRECISION
    fixed = [(0, 0), (0, 25), (0, 50), (row20, 0), (row20, 10), (row20, 25),
             (row20, 40), (row20, 50), (2000, 0), (2000, 25), (2000, 50), worst]
    probes = list(dict.fromkeys((int(i), int(j)) for i, j in fixed))
    rng = np.random.default_rng(SEED)
    while len(probes) < 40:
        pair = (int(rng.integers(len(t))), int(rng.integers(len(sigma))))
        if pair not in probes:
            probes.append(pair)
    spot_checks = []
    for i, j in probes:
        high_s = mp.mpc(float(sigma[j]), float(t[i]))
        reference = mp_xi(high_s)
        reflected_reference = mp_xi(mp.mpc(1 - high_s.real, high_s.imag))
        observed = mp.mpc(float(xi[i, j].real), float(xi[i, j].imag))
        spot_checks.append({
            'sigma': float(sigma[j]), 't': float(t[i]),
            'referenceXi': mp_pair(reference),
            'observedXi': {'re': float(xi[i, j].real), 'im': float(xi[i, j].imag)},
            'xiRelativeError': float(relative_error(observed, reference)),
            'referenceMirrorRelativeError': float(relative_error(reflected_reference, mp.conj(reference))),
            'referenceAbsZeta': float(abs(mp.zeta(high_s))),
        })

    examples = []
    for i, j in [(row20, 0), (row20, 10), (int(np.argmin(abs(t - 50))), 10)]:
        k = len(sigma) - 1 - j
        examples.append({
            't': float(t[i]), 'sigma': float(sigma[j]), 'mirroredSigma': float(sigma[k]),
            'absZeta': float(abs(zeta[i, j])), 'mirroredAbsZeta': float(abs(zeta[i, k])),
            'absZetaPrime': float(abs(derivative[i, j])),
            'mirroredAbsZetaPrime': float(abs(derivative[i, k])),
            'absXi': float(abs(xi[i, j])), 'mirroredAbsXi': float(abs(xi[i, k])),
            'xiMirrorRelativeResidual': float(residual[i, j]),
        })
    gram_t = mp.mpf('17.8455995404109')
    gram_zeta = mp.zeta(mp.mpc(mp.mpf('.5'), gram_t))
    axis_counterexamples = []
    for height in [mp.mpf(1), gram_t, mp.mpf(20)]:
        value = mp.zeta(mp.mpc(mp.mpf('.5'), height))
        axis_counterexamples.append({
            'sigma': .5, 't': mp.nstr(height, 30), 'stripPosition': [0, float(height), 0],
            'zeta': mp_pair(value), 'absZeta': float(abs(value)),
            'conclusion': 'The input critical line occupies the central axis even when zeta is nonzero.',
        })
    edge_on_t = mp.mpf('3.5')
    edge_on_zeta = mp.zeta(mp.mpc(0, edge_on_t))
    geometric_x_counterexample = {
        'sigma': 0, 't': 3.5, 'stripPositionExact': ['0', '3.5', '-0.175'],
        'zeta': mp_pair(edge_on_zeta), 'absZeta': float(abs(edge_on_zeta)),
        'reason': 'phi=pi/2 makes geometric X=0 across the diameter, including sigma=0.',
    }
    max_reference_error = max(p['xiRelativeError'] for p in spot_checks)
    max_reference_symmetry = max(p['referenceMirrorRelativeError'] for p in spot_checks)
    passed = bool(valid.all() and np.isfinite(residual).all()
                  and np.nanmax(residual) < NUMERICAL_TOLERANCE
                  and max_reference_error < NUMERICAL_TOLERANCE
                  and max_reference_symmetry < 1e-45)
    record = {
        'traceId': 'graph.riemann.surface.symmetry',
        'generatedAtUtc': datetime.now(timezone.utc).isoformat(),
        'passed': passed,
        'claim': 'Numerical consistency with the established completed-zeta reflection identity.',
        'definition': 'xi(s)=0.5*s*(s-1)*pi^(-s/2)*Gamma(s/2)*zeta(s)',
        'identity': 'xi(1-sigma+i*t)=conjugate(xi(sigma+i*t))',
        'sources': [
            {'title': 'NIST DLMF reflection formula', 'url': 'https://dlmf.nist.gov/25.4.E3'},
            {'title': 'NIST DLMF completed-zeta definition', 'url': 'https://dlmf.nist.gov/25.4.E4'},
        ],
        'inputs': {
            'sourceData': {'path': source.name, 'sha256': digest(source), 'format': 'unrounded complex128 NPZ'},
            'sourceCode': {'path': Path(__file__).name, 'sha256': digest(Path(__file__))},
        },
        'environment': {'python': platform.python_version(), 'numpy': np.__version__,
                        'scipy': scipy.__version__, 'mpmath': mp.__version__, 'matplotlib': matplotlib.__version__},
        'method': {
            'gridCompletedZeta': 'complex128 stored zeta times the prefactor evaluated using scipy.special.loggamma',
            'relativeDenominator': 'max(abs(xi(sigma+it)),abs(xi(1-sigma+it))) with no unit floor',
            'zeroDenominatorHandling': 'Excluded from ratio; any such occurrence fails this check.',
            'referencePrecisionDecimalDigits': PRECISION, 'referenceCount': len(spot_checks), 'randomSeed': SEED,
            'gridTolerance': NUMERICAL_TOLERANCE, 'referenceTolerance': NUMERICAL_TOLERANCE,
            'referenceIdentityTolerance': 1e-45,
        },
        'grid': {
            'shape': list(zeta.shape), 'samples': int(zeta.size), 'sigmaRange': [float(sigma[0]), float(sigma[-1])],
            'tRange': [float(t[0]), float(t[-1])], 'allSamplesIncluded': bool(valid.all()),
            'zeroDenominators': int((~valid).sum()),
            'minPairMagnitude': float(denominator.min()), 'maxPairMagnitude': float(denominator.max()),
            'maxRelativeResidual': float(np.nanmax(residual)),
            'p99RelativeResidual': float(np.nanpercentile(residual, 99)),
            'medianRelativeResidual': float(np.nanmedian(residual)),
            'maxResidualLocation': {'sigma': float(sigma[worst[1]]), 't': float(t[worst[0]]),
                                    'absZeta': float(abs(zeta[worst])), 'absXi': float(abs(xi[worst]))},
            'nearZeroSubset': {'definition': 'abs(zeta)<0.01', 'samples': int(near_zero.sum()),
                               'maxRelativeResidual': float(np.nanmax(residual[near_zero])) if near_zero.any() else None},
            'criticalLineMaxRelativeImaginaryPart': float(np.max(abs(xi[:, critical_col].imag) / abs(xi[:, critical_col]))),
        },
        'referenceSummary': {'maxXiRelativeError': max_reference_error,
                             'maxReferenceMirrorRelativeError': max_reference_symmetry},
        'spotChecks': spot_checks, 'rawZetaAsymmetryExamples': examples,
        'criticalAxisNonzeroCounterexamples': axis_counterexamples,
        'imaginaryPlaneCrossingCounterexample': {
            'sigma': .5, 't': str(gram_t), 'zeta': mp_pair(gram_zeta),
            'absZeta': float(abs(gram_zeta)),
            'note': 'Rounded first Gram height: Im zeta is nearly zero, while Re zeta is about 2.34.',
        },
        'geometricXZeroCounterexample': geometric_x_counterexample,
        'limitations': [
            'This checks a known identity numerically and does not introduce a new theorem or prove RH.',
            'Grid values are floating-point approximations; observed errors are not rigorous uniform interval bounds.',
            'The independent high-precision reference recomputes xi with mpmath; the identity itself may also be used internally by numerical libraries.',
            'Known critical-line markers do not certify the absence of off-line zeros.',
            'Mirror symmetry of xi does not imply equal raw zeta values, raw magnitudes, or derivative-magnitude colors.',
        ],
    }

    fig, axs = plt.subplots(2, 2, figsize=(14, 10), facecolor=BG)
    panels = [
        ('Raw zeta magnitude', abs(zeta[row20]), abs(zeta[row20, ::-1]), '|ζ(σ+20i)|', '|ζ(1−σ+20i)|'),
        ('Completed zeta magnitude', abs(xi[row20]), abs(xi[row20, ::-1]), '|ξ(σ+20i)|', '|ξ(1−σ+20i)|'),
        ('Real part · symmetric about ½', xi[row20].real, xi[row20, ::-1].real, 'Re ξ(σ+20i)', 'Re ξ(1−σ+20i)'),
        ('Imaginary part · antisymmetric about ½', xi[row20].imag, -xi[row20, ::-1].imag, 'Im ξ(σ+20i)', '−Im ξ(1−σ+20i)'),
    ]
    for ax, (title, a, b, la, lb) in zip(axs.flat, panels):
        ax.set_facecolor('#101b2c')
        ax.plot(sigma, a, color='#70dce0', lw=3, label=la)
        ax.plot(sigma, b, color='#f4ba78', lw=2, linestyle=(0, (4, 3)), label=lb)
        ax.axvline(.5, color='#c2d2e0', lw=.8, alpha=.6)
        ax.set_title(title, color=FG, fontsize=13, pad=12, loc='left')
        ax.set_xlabel('σ = Re(s)  ·  critical line at ½', color=FG)
        ax.set_xlim(0, 1)
        ax.set_xticks([0, .25, .5, .75, 1], labels=['0', '¼', '½', '¾', '1'])
        ax.tick_params(colors='#b1c3d8', labelsize=9)
        ax.ticklabel_format(axis='y', style='sci', scilimits=(-3, 3))
        ax.yaxis.get_offset_text().set_color('#b1c3d8')
        ax.grid(alpha=.15, color='#85a5c5')
        for spine in ax.spines.values():
            spine.set_color('#364b63')
        ax.legend(facecolor=BG, edgecolor='#364b63', labelcolor=FG, fontsize=9, loc='best')
    fig.text(.065, .968, 'GRAPH2  /  NUMERICAL SYMMETRY CHECK', color='#76d4da', fontsize=10, weight='bold')
    fig.text(.065, .925, 'Completed zeta has the reflected relationship', color=FG, fontsize=23, weight='bold')
    fig.text(.065, .889, 'ξ(1−σ+it) = conjugate ξ(σ+it)     ·     comparison slice t = 20     ·     original input 0 ≤ σ ≤ 1', color='#adc7db', fontsize=11)
    fig.text(.065, .068, f'102,051 grid values checked · maximum pair-relative residual {np.nanmax(residual):.2e} · 40 independent 50-digit reference samples', color=FG, fontsize=10)
    fig.text(.065, .040, 'An established identity, checked numerically. The central axis also includes nonzeros: |ζ(½ + 17.8455995404109i)| ≈ 2.34018.', color='#9eb5cc', fontsize=9)
    fig.subplots_adjust(left=.075, right=.96, top=.83, bottom=.14, wspace=.23, hspace=.40)
    image = ROOT / 'zeta-symmetry-checks.png'
    fig.savefig(image, dpi=150, facecolor=BG)
    plt.close(fig)
    record['figure'] = {'path': image.name, 'sha256': digest(image), 'bytes': image.stat().st_size,
                        'sliceHeight': 20, 'samples': len(sigma),
                        'horizontalCoordinate': 'sigma=Re(s)', 'horizontalRange': [0, 1],
                        'criticalLineCoordinate': .5}
    centered_archive = ROOT / 'zeta-symmetry-centered.png'
    if centered_archive.exists():
        record['archivedCenteredFigure'] = {
            'path': centered_archive.name, 'sha256': digest(centered_archive),
            'bytes': centered_archive.stat().st_size,
            'note': 'Preserved earlier rendering in u=sigma-0.5 coordinates; the primary figure uses original sigma.',
        }
    (ROOT / 'symmetry-checks.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': passed, 'grid': record['grid'], 'referenceSummary': record['referenceSummary'],
                      'figure': record['figure']}, indent=2))
    if not passed:
        raise SystemExit('Numerical symmetry diagnostics did not meet the recorded tolerances.')


if __name__ == '__main__':
    main()
