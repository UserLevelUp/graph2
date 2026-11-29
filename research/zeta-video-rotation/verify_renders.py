"""Decode and verify all finished duration-matched Video 2 scientific chapters.

publish: graph.riemann.video.rotation.animation.validation
consumer: graph.riemann.video.rotation.animation
"""
from __future__ import annotations
import argparse, hashlib, json, subprocess
from pathlib import Path
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--ids', nargs='*')
    args = parser.parse_args()
    durations = {r['id']: r['video_duration'] for r in json.loads((ROOT / 'audio' / 'receipts.json').read_text(encoding='utf-8'))}
    script = json.loads((ROOT / 'script.json').read_text(encoding='utf-8'))
    ids = args.ids or [c['id'] for c in script['chapters']]
    results = []
    for identifier in ids:
        path = ROOT / 'renders' / f'{identifier}.mp4'
        meta = json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
        reader = imageio_ffmpeg.read_frames(str(path), pix_fmt='rgb24')
        info = next(reader)
        reader.close()
        assert info['size'] == (1920, 1080), info
        assert abs(info['fps'] - 24) < 1e-8, info
        assert abs(meta['duration'] - durations[identifier]) < 1e-8, (meta, durations[identifier])
        assert abs(info['duration'] - durations[identifier]) < 0.08, info
        assert hashlib.sha256(path.read_bytes()).hexdigest() == meta['output']['sha256'], identifier
        res = subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-threads', '2', '-i', str(path), '-an', '-f', 'null', '-'],
            capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
        assert res.returncode == 0 and not res.stderr, res.stderr.decode(errors='replace')
        results.append({
            'id': identifier,
            'duration': meta['duration'],
            'frames': meta['frames'],
            'size': list(info['size']),
            'fps': info['fps'],
            'sha256': meta['output']['sha256'],
            'fullDecode': 'passed',
        })
        print(f'{identifier}: full decode passed ({meta["duration"]:.3f}s)', flush=True)

    sources = [
        ROOT / 'render.py',
        ROOT / 'script.json',
        ROOT / 'math' / 'rotation-data.json',
        ROOT.parent / 'zeta-video' / 'math' / 'scale-check.json',
        ROOT.parent / 'zeta-surface' / 'surface-data.json',
        ROOT.parent / 'zeta-surface' / 'output-data.json',
    ]
    evidence = {
        'traceId': 'graph.riemann.video.rotation.animation.validation',
        'chapters': results,
        'sourceHashes': {p.relative_to(ROOT.parents[1]).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
    }
    dest = ROOT / 'renders' / ('validation.json' if not args.ids else 'validation-partial.json')
    dest.write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    print(f'Wrote {dest}', flush=True)


if __name__ == '__main__':
    main()
