"""Render Video 2 scientific chapters in bounded parallel workers (max 2).

publish: graph.riemann.video.rotation.animation
consumer: graph.riemann.video.rotation.production.audio
consumer: graph.riemann.video.rotation.production.script
"""
from __future__ import annotations
import argparse, concurrent.futures, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def render_one(cid: str, duration: float) -> str:
    log_path = ROOT / 'renders' / f'{cid}.render.log'
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('w', encoding='utf-8') as log:
        res = subprocess.run(
            [sys.executable, str(ROOT / 'render.py'), '--chapter', cid, '--duration', f'{duration:.10f}'],
            stdout=log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
    if res.returncode != 0:
        raise RuntimeError(f'{cid} failed: {log_path.read_text(encoding="utf-8")[-1500:]}')
    return cid


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--workers', type=int, default=2)
    args = ap.parse_args()
    script = json.loads((ROOT / 'script.json').read_text(encoding='utf-8'))
    receipts = {r['id']: r['video_duration'] for r in json.loads((ROOT / 'audio' / 'receipts.json').read_text(encoding='utf-8'))}
    ids = args.ids or [c['id'] for c in script['chapters']]
    workers = max(1, min(3, args.workers))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(render_one, cid, receipts[cid]): cid for cid in ids}
        for fut in concurrent.futures.as_completed(futs):
            done = fut.result()
            print(f'Finished chapter render: {done} ({receipts[done]:.3f}s)', flush=True)


if __name__ == '__main__':
    main()
