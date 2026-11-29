"""Render duration-matched silent chapters; bounded two-process concurrency."""
import argparse, concurrent.futures, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ids',nargs='+',required=True);parser.add_argument('--workers',type=int,default=2);args=parser.parse_args()
    records=json.loads((ROOT/'audio'/'receipts.json').read_text(encoding='utf-8'))
    jobs=[next(r for r in records if r['id']==identifier) for identifier in args.ids]
    def render(job):
        out=ROOT/'renders'/f"{job['id']}.mp4";log=out.with_suffix('.render.log')
        command=[sys.executable,str(ROOT/'render.py'),'--chapter',job['id'],'--duration',str(job['video_duration']),'--out',str(out)]
        print(f"Starting {job['id']}: {job['video_duration']:.3f} seconds",flush=True)
        with log.open('w',encoding='utf-8') as f:
            result=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if result.returncode:raise RuntimeError(f"{job['id']} failed; see {log}")
        print(f"Rendered {job['id']}: {out.stat().st_size:,} bytes",flush=True)
        return job['id']
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(2,max(1,args.workers))) as pool:
        for identifier in pool.map(render,jobs):pass
    print('All requested chapters rendered.',flush=True)

if __name__=='__main__':main()
