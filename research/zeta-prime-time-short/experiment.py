"""Finite, reproducible prime-height experiments; no primality inference.

defines: graph.riemann.video.prime_time.math
consumer: graph.riemann.surface.data
consumer: graph.riemann.surface.outputdata
publish: graph.riemann.video.prime_time.data
"""
import hashlib
import json
from pathlib import Path
import mpmath as mp
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'zeta-surface'

def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8', newline='\n')

def main():
    mp.mp.dps = 50
    surface = json.loads((SOURCE / 'surface-data.json').read_text(encoding='utf-8'))
    output = json.loads((SOURCE / 'output-data.json').read_text(encoding='utf-8'))
    primes = [n for n in range(2, 102) if all(n % d for d in range(2, int(n**.5)+1))]
    zeros = [r['t'] for r in output['roots']]
    prime_samples = []
    integer_samples = []
    for n in range(1, 102):
        z = mp.zeta(mp.mpc('.5', n))
        row = dict(t=n, re=float(z.real), im=float(z.imag), magnitude=float(abs(z)),
                   isPrime=n in primes, phase=float(mp.arg(z)))
        integer_samples.append(row)
        if n in primes:
            row = dict(row, derivativeMagnitude=float(abs(mp.diff(mp.zeta, mp.mpc('.5', n)))))
            prime_samples.append(row)
    # q is continuous but not differentiable at prime anchors. q(1)=0 is
    # a boundary convention, not a claim that 1 is prime.
    anchors_t = np.array([1]+primes, dtype=float)
    anchors_q = np.arange(27, dtype=float)
    q_zero = np.interp(zeros, anchors_t, anchors_q)
    q_slopes = 1 / np.diff(anchors_t)
    assigned = [dict(index=k+1, originalZeroHeight=g, mappedHeight=p)
                for k, (g, p) in enumerate(zip(zeros, primes))]
    assert len(primes) == 26 and len(zeros) == 29
    assert np.all(np.diff(q_zero)>0)
    assert np.allclose(np.interp(primes, anchors_t, anchors_q), np.arange(1,27))
    min_prime = min(prime_samples, key=lambda r:r['magnitude'])
    save('data.json', dict(
        traceId='graph.riemann.video.prime_time.data', domain=dict(sigma=[0,1], t=[1,101]),
        primes=primes, zeros=zeros, primeSamples=prime_samples, integerSamples=integer_samples,
        primeRankMap=dict(t=anchors_t.tolist(), q=anchors_q.tolist(), zeroQ=q_zero.tolist(),
            segmentSlopes=q_slopes.tolist(), definition='Piecewise linear q(1)=0, q(p_k)=k; only on [1,101]'),
        forcedMap=dict(pairs=assigned, tDomain=[zeros[0], zeros[25]], yDomain=[2,101],
            unpairedZeros=zeros[26:], definition='Piecewise linear h(gamma_k)=p_k for k=1..26; no extrapolation'),
        findings=dict(primeCount=26, zeroCount=29, minimumPrimeSample=min_prime,
            primeSamplesBelow1eMinus10=sum(r['magnitude']<1e-10 for r in prime_samples),
            note='No sampled prime height is a zeta zero at tolerance 1e-10. This is numerical, not an interval proof.'),
        display=dict(radial='asinh(r), phase preserved', color='Original |zeta prime(s)|, fixed global surface normalization',
            height='Only height changes; complex values and original colors are reused'),
        sourceSha256={n:hashlib.sha256((SOURCE/n).read_bytes()).hexdigest() for n in ['surface-data.json','output-data.json']}
    ))
    save('baseline.json', dict(traceId='graph.riemann.video.prime_time', sourceSha256={
        n:hashlib.sha256((SOURCE/n).read_bytes()).hexdigest() for n in ['surface-data.json','output-data.json']},
        edition2MasterSha256=hashlib.sha256((HERE.parent/'zeta-video-rotation/release/graph2-zeta-rotation-in-color-and-3d.mp4').read_bytes()).hexdigest(),
        scope='New standalone experiment; accepted Edition 1 and Edition 2 outputs are not edited'))
    print(json.dumps(dict(primes=len(primes), zeros=len(zeros), minimumPrimeSample=min_prime)))

if __name__ == '__main__': main()
