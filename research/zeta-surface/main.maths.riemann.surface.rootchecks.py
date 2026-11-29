"""Numerical zero discovery and a separate boundary phase count.

consumer: graph.riemann.surface.data
publish: graph.riemann.surface.rootchecks

This is deliberately NOT an interval-certified zero count. Local search seeds
come from phase windings of a full-strip grid, never from a list of known zeros.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math

import numpy as np
import mpmath as mp
from scipy.optimize import root
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT/'main.maths.riemann.surface.compute.py'
SPEC = importlib.util.spec_from_file_location('surface_compute', SOURCE)
COMPUTE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPUTE)
mp.mp.dps = 55


def grid_scan(dt, sigma_count=52):
    # An even number of nodes puts sigma=.5 strictly inside a cell. No root
    # location is supplied to the scan, including a presumed real part.
    sigma = np.linspace(0, 1, sigma_count)
    t = np.linspace(1, 101, round(100/dt)+1)
    s = sigma[None, :] + 1j*t[:, None]
    f = COMPUTE.zeta_jet(s)[0]
    a, b, c, d = f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]
    turns = (np.angle(b/a)+np.angle(c/b)+np.angle(d/c)+np.angle(a/d))/(2*np.pi)
    winding = np.rint(turns).astype(int)
    cells = []
    for i, j in np.argwhere(winding != 0):
        cells.append({'sigmaInterval':[float(sigma[j]),float(sigma[j+1])],
                      'tInterval':[float(t[i]),float(t[i+1])],
                      'winding':int(winding[i,j])})
    return {'dt':dt,'sigmaCount':sigma_count,'tCount':len(t),'sampleCount':int(s.size),
            'cellCount':int(winding.size),'nonzeroCellCount':len(cells),
            'sumCellWindings':int(winding.sum()),'negativeWindingCellCount':int((winding<0).sum()),
            'minimumSampleAbsZeta':float(abs(f).min()),
            'maximumIntegerRoundingError':float(abs(turns-winding).max()),'cells':cells}


def refine_cell(cell):
    # An asymmetric interior seed avoids starting on sigma=.5 even when the
    # detected cell happens to straddle that line. Neither coordinate is fixed.
    sx0,sx1=cell['sigmaInterval'];ty0,ty1=cell['tInterval']
    seed = complex(sx0+.37*(sx1-sx0),ty0+.43*(ty1-ty0))
    def fun(v):
        z = COMPUTE.zeta_jet(complex(*v))[0].item()
        return [z.real,z.imag]
    def jac(v):
        d = COMPUTE.zeta_jet(complex(*v))[1].item()
        return [[d.real,-d.imag],[d.imag,d.real]]
    low = root(fun,[seed.real,seed.imag],jac=jac,tol=1e-11)
    low_s = complex(*low.x)
    low_residual = float(np.linalg.norm(fun(low.x)))
    if low_residual > 1e-9:
        raise RuntimeError(f'Failed double root refinement: {seed}, {low.message}, {low_residual}')
    start = mp.mpc(float(low_s.real),float(low_s.imag))
    # Complex secant refinement keeps both components unconstrained. Do not
    # replace the real part by 1/2 or call zetazero to find the answer.
    high = mp.findroot(mp.zeta,(start,start+mp.mpc('0.0001','0.0001')),tol=mp.mpf('1e-48'),verify=True)
    if not (0 < mp.re(high) < 1 and 1 < mp.im(high) < 101):
        raise RuntimeError(f'Root escaped the requested strip: {high}')
    return {'sigma':float(mp.re(high)),'t':float(mp.im(high)),
            'sigmaDecimal':mp.nstr(mp.re(high),52),'heightDecimal':mp.nstr(mp.im(high),52),
            'absoluteSigmaDeviation':float(abs(mp.re(high)-mp.mpf('.5'))),
            'highPrecisionResidual':float(abs(mp.zeta(high))),
            'doubleResidual':low_residual,'doubleSigmaDeviation':float(abs(low_s.real-.5)),
            'scipyReportedSuccess':bool(low.success),'sourceCell':cell,
            'refinementSeed':[float(seed.real),float(seed.imag)]}


def boundary_count(step):
    nx = math.ceil(1/step); nt=math.ceil(100/step)
    bottom = np.linspace(0,1,nx,endpoint=False)+1j
    right = 1+1j*np.linspace(1,101,nt,endpoint=False)
    top = np.linspace(1,0,nx,endpoint=False)+101j
    left = 1j*np.linspace(101,1,nt,endpoint=False)
    s = np.concatenate((bottom,right,top,left,bottom[:1]))
    f = COMPUTE.zeta_jet(s)[0]
    increments = np.angle(f[1:]/f[:-1])
    accumulated = np.concatenate(([0.],np.cumsum(increments)/(2*np.pi)))
    turns = float(increments.sum()/(2*np.pi))
    min_idx = int(np.argmin(abs(f)))
    # Also compute the independent trapezoidal discretization of zeta'/z ds.
    derivative = COMPUTE.zeta_jet(s)[1]
    integrand = derivative/f
    integral = np.sum((integrand[:-1]+integrand[1:])/2*np.diff(s))/(2j*np.pi)
    rec={'step':step,'segments':len(s)-1,'orientation':'counterclockwise',
         'phaseTurns':turns,'roundedCount':int(round(turns)),
         'maximumAdjacentPhaseRadians':float(abs(increments).max()),
         'minimumSampleAbsZeta':float(abs(f).min()),
         'minimumSampleLocation':[float(s[min_idx].real),float(s[min_idx].imag)],
         'logDerivativeTrapezoid':[float(integral.real),float(integral.imag)],
         'logDerivativeCountError':float(abs(integral-round(turns)))}
    return rec,s,f,accumulated


def figure(record, boundary_s, phase):
    bg,fg='#0b1220','#dce7f4'
    fig,axes=plt.subplots(1,2,figsize=(14,6),facecolor=bg,gridspec_kw={'width_ratios':[1.5,1]})
    for ax in axes:
        ax.set_facecolor(bg);ax.tick_params(colors='#b3c8df');ax.grid(color='#294058',alpha=.7)
        for spine in ax.spines.values():spine.set_edgecolor('#435d77')
    progress=np.concatenate(([0.],np.cumsum(abs(np.diff(boundary_s)))))
    progress/=progress[-1]
    axes[0].plot(progress,phase,color='#71d5d1',lw=2)
    axes[0].axhline(record['boundaryCounts'][-1]['roundedCount'],color='#ff95da',lw=1,ls='--')
    axes[0].set_xlabel('Progress around the input rectangle (counterclockwise)',color=fg)
    axes[0].set_ylabel('Accumulated phase / 2π',color=fg)
    axes[0].set_title('Independent boundary winding',color=fg,pad=15)
    roots=record['discoveredRoots']
    axes[1].scatter([p['sigma'] for p in roots],[p['t'] for p in roots],c='#ff95da',s=25)
    axes[1].axvline(.5,color='#b2c7de',ls='--',lw=.8)
    axes[1].set_xlim(0,1);axes[1].set_ylim(1,101)
    axes[1].set_xticks([0,.5,1],['0','½','1'])
    axes[1].set_xlabel('σ = Re(s) · original input coordinate',color=fg);axes[1].set_ylabel('t = Im(s)',color=fg)
    axes[1].set_title('Roots discovered from full-strip cells',color=fg,pad=15)
    fig.text(.06,.95,'Graph2 · numerical checks behind the spiral',color=fg,size=19,weight='bold')
    fig.text(.06,.885,f"{len(roots)} roots discovered; {record['boundaryCounts'][-1]['roundedCount']} boundary turns at all four tested step sizes.",color='#97c8dc',size=12)
    fig.text(.06,.05,'Finite numerical evidence, not an interval-certified count or an RH proof. Geometry rearranges the data; complex values supply the checks.',color='#a4bad1',size=9)
    fig.subplots_adjust(left=.075,right=.96,top=.79,bottom=.17,wspace=.3)
    path=ROOT/'zeta-root-checks.png';fig.savefig(path,dpi=150,facecolor=bg);plt.close(fig)
    return path


def main():
    scans=[]
    for dt in [.1,.05]:
        scan=grid_scan(dt)
        scans.append(scan)
        print(f"Full-strip scan dt={dt}: {scan['nonzeroCellCount']} candidate cells",flush=True)
    roots=[refine_cell(cell) for cell in scans[-1]['cells']]
    roots.sort(key=lambda p:p['t'])
    if any(abs(roots[i+1]['t']-roots[i]['t'])<1e-8 for i in range(len(roots)-1)):
        raise RuntimeError('Duplicate roots from different candidate cells')
    print(f'Refined {len(roots)} unconstrained complex roots at {mp.mp.dps} digits',flush=True)
    counts=[]
    for step in [.1,.05,.025,.0125]:
        count,boundary_s,boundary_f,phase=boundary_count(step)
        counts.append(count)
        print(f"Boundary step={step}: {count['phaseTurns']:.12f} turns; integral error {count['logDerivativeCountError']:.3e}",flush=True)
    probe_indices=np.unique(np.concatenate((np.linspace(0,len(boundary_s)-1,64,dtype=int),[np.argmin(abs(boundary_f))])))
    errors=[]
    for i in probe_indices:
        s=boundary_s[i];reference=mp.zeta(mp.mpc(float(s.real),float(s.imag)))
        errors.append(abs(boundary_f[i]-complex(reference)))
    # The existing marker list is consulted ONLY after independent discovery.
    data=json.loads((ROOT/'surface-data.json').read_text(encoding='utf-8'))
    known=data['zeros']
    matches=[min(abs(p['t']-q['t']) for q in known) for p in roots]
    record={'traceId':'graph.riemann.surface.rootchecks','domain':{'sigma':[0,1],'t':[1,101]},
            'status':'numerical checks passed','certified':False,
            'method':{'discovery':'Cell phase winding on a full complex strip grid; sigma=.5 inside cells; no known-zero seeds',
                      'refinement':'Asymmetric interior seeds (37% sigma,43% t); scipy 2-variable root with analytic Jacobian, then unconstrained complex mpmath secant',
                      'precisionDecimalDigits':mp.mp.dps,'boundary':'Closed counterclockwise rectangle, accumulated phase and trapezoidal zeta-prime/z integral',
                      'poleCountInside':0,'poleReason':'The only zeta pole s=1 is at t=0, outside this rectangle'},
            'gridScans':scans,'discoveredRoots':roots,'boundaryCounts':counts,
            'highPrecisionBoundaryProbe':{'count':len(probe_indices),'precisionDecimalDigits':mp.mp.dps,'maximumAbsoluteError':float(max(errors))},
            'comparisonAfterDiscovery':{'existingMarkerCount':len(known),'discoveredCount':len(roots),'maximumHeightDifference':float(max(matches))},
            'summary':{'discoveredCount':len(roots),'allBoundaryCountsAgree':len({c['roundedCount'] for c in counts})==1,
                       'boundaryCount':counts[-1]['roundedCount'],'countMatchesDiscovery':counts[-1]['roundedCount']==len(roots),
                       'maximumSigmaDeviation':max(p['absoluteSigmaDeviation'] for p in roots),
                       'maximumDoubleSigmaDeviation':max(p['doubleSigmaDeviation'] for p in roots),
                       'maximumHighPrecisionResidual':max(p['highPrecisionResidual'] for p in roots),
                       'maximumDoubleResidual':max(p['doubleResidual'] for p in roots),
                       'minimumBoundarySampleAbsZeta':min(c['minimumSampleAbsZeta'] for c in counts)},
            'limitations':['Finite sampled phase increments are not rigorous control between samples.',
                           'There is no interval enclosure of the whole boundary or certified argument unwrapping.',
                           'Cell searches can miss roots if the mesh is insufficient; agreement under refinement is numerical evidence.',
                           'Small high-precision root residuals do not by themselves certify root inclusion or uniqueness.',
                           'These results are consistent with RH in this bounded window; they do not prove RH or rigorously exclude off-line zeros.'],
            'sources':['https://dlmf.nist.gov/1.10#iv','https://dlmf.nist.gov/25.10'],
            'sourceSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'numericalProducerSha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'sourceDataSha256':hashlib.sha256((ROOT/'surface-data.json').read_bytes()).hexdigest()}
    assert record['summary']['allBoundaryCountsAgree'] and record['summary']['countMatchesDiscovery']
    assert record['comparisonAfterDiscovery']['maximumHeightDifference']<1e-8
    image=figure(record,boundary_s,phase)
    record['figure']={'path':image.name,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()}
    (ROOT/'root-checks.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record['summary'],indent=2),flush=True)


if __name__=='__main__':main()
