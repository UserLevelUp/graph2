"""Decode and verify all finished duration-matched scientific video segments."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ids',nargs='*');args=parser.parse_args()
    durations={r['id']:r['video_duration'] for r in json.loads((ROOT/'audio'/'receipts.json').read_text(encoding='utf-8'))}
    script=json.loads((ROOT/'script.json').read_text(encoding='utf-8'))
    ids=args.ids or [c['id'] for c in script['chapters']]
    results=[]
    for identifier in ids:
        path=ROOT/'renders'/f'{identifier}.mp4';meta=json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
        reader=imageio_ffmpeg.read_frames(str(path),pix_fmt='rgb24');info=next(reader);reader.close()
        assert info['size']==(1920,1080),info
        assert abs(info['fps']-24)<1e-8,info
        assert abs(meta['duration']-durations[identifier])<1e-8,(meta,durations[identifier])
        assert abs(info['duration']-durations[identifier])<.08,info
        assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['output']['sha256'],identifier
        result=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-threads','2','-i',str(path),'-an','-f','null','-'],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        assert result.returncode==0 and not result.stderr,result.stderr.decode(errors='replace')
        results.append({'id':identifier,'duration':meta['duration'],'frames':meta['frames'],'size':list(info['size']),'fps':info['fps'],'sha256':meta['output']['sha256'],'fullDecode':'passed'})
        print(f'{identifier}: full decode passed',flush=True)
    evidence={'traceId':'graph.riemann.video.animation.validation','chapters':results,'sourceHashes':{str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'render.py',ROOT/'script.json',ROOT/'math'/'scale-check.json',ROOT.parent/'zeta-surface'/'surface-data.json',ROOT.parent/'zeta-surface'/'output-data.json']}}
    dest=ROOT/'renders'/('validation.json' if not args.ids else 'validation-partial.json');dest.write_text(json.dumps(evidence,indent=2),encoding='utf-8');print(dest)
    full=ROOT/'renders'/'validation.json'
    if args.ids and full.exists():
        previous=json.loads(full.read_text(encoding='utf-8'));fresh={r['id']:r for r in results}
        for record in previous['chapters']:
            if record['id'] in fresh:record.update(fresh[record['id']])
            else:assert hashlib.sha256((ROOT/'renders'/f"{record['id']}.mp4").read_bytes()).hexdigest()==record['sha256'],record['id']
        previous['sourceHashes']=evidence['sourceHashes'];previous['lastVerificationScope']=ids
        full.write_text(json.dumps(previous,indent=2),encoding='utf-8');print(f'Updated {full}; unchanged chapters retain their full decode passes.')

if __name__=='__main__':main()
