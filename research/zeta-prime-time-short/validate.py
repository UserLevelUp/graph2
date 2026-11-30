"""Validate the final encoded artifact, not merely a successful render command.

defines: graph.riemann.video.prime_time.validation.media
consumer: graph.riemann.video.prime_time.short
consumer: graph.riemann.video.prime_time.validation.math
publish: graph.riemann.video.prime_time.acceptance
"""
import hashlib, io, json, re, subprocess
import numpy as np
from PIL import Image
import produce as p

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def run(args):
    result=subprocess.run([p.FFMPEG,'-hide_banner','-nostdin',*args],capture_output=True)
    if result.returncode: raise RuntimeError(result.stderr.decode(errors='replace'))
    return result

def main():
    video=p.OUT/'graph2-zeta-prime-time-short.mp4'
    tl=json.loads((p.OUT/'timeline.json').read_text(encoding='utf-8'))
    duration=sum(s['duration'] for s in tl['scenes']); expected=round(duration*p.FPS)
    decoded=run(['-v','error','-i',str(video),'-progress','pipe:1','-f','null','-'])
    frames=int(re.findall(rb'frame=(\d+)',decoded.stdout)[-1])
    assert frames==expected,(frames,expected)
    info=run(['-i',str(video),'-t','0','-f','null','-']).stderr.decode(errors='replace')
    assert '1080x1920' in info and '24 fps' in info
    measured=run(['-i',str(video),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'])
    stats=json.loads(re.findall(r'\{[\s\S]*?\}',measured.stderr.decode(errors='replace'))[-1])
    assert -17.5<float(stats['input_i'])<-14.5,stats
    assert float(stats['input_tp'])<-.8,stats
    visual=[]
    for scene in tl['scenes']:
        n=round((scene['start']+.75*scene['duration'])*p.FPS);t=n/p.FPS
        cap=next((c['text'] for c in tl['captions'] if c['start']<=t<c['end']),scene['sub'])
        ref=p.frame(scene['index'],(t-scene['start'])/scene['duration'],cap)
        decoded_frame=run(['-v','error','-i',str(video),'-vf',f'select=eq(n\\,{n})','-frames:v','1','-f','image2pipe','-vcodec','png','-']).stdout
        actual=Image.open(io.BytesIO(decoded_frame)).convert('RGB')
        mae=float(np.mean(np.abs(np.asarray(actual,dtype=float)-np.asarray(ref,dtype=float))))
        assert mae<4,(scene['index'],mae)
        actual.save(p.OUT/f'encoded-review-{scene["index"]+1:02}.png')
        visual.append(dict(scene=scene['index']+1,frame=n,pixelMeanAbsoluteError=mae))
    # Caption layout: every generated sentence fits within the visible caption panel.
    from PIL import ImageDraw
    dr=ImageDraw.Draw(Image.new('RGB',(p.W,p.H)))
    cap_bottom=max(p.wrap(dr,(75,1600),c['text'],920,34,p.FG,14) for c in tl['captions'])
    assert cap_bottom<=1805,cap_bottom
    assert max(c['end'] for c in tl['captions'])<=duration
    baseline=json.loads((p.ROOT/'baseline.json').read_text(encoding='utf-8'))
    for name,sha in baseline['sourceSha256'].items():
        assert digest(p.ROOT.parent/'zeta-surface'/name)==sha
    assert digest(p.ROOT.parent/'zeta-video-rotation/release/graph2-zeta-rotation-in-color-and-3d.mp4')==baseline['edition2MasterSha256']
    julia=json.loads((p.ROOT/'julia-validation.json').read_text(encoding='utf-8'))
    assert julia['status']=='passed' and julia['dataSha256']==digest(p.ROOT/'data.json')
    result=dict(traceId='graph.riemann.video.prime_time.acceptance',status='passed',
        video=video.name,videoSha256=digest(video),durationSeconds=duration,frames=frames,
        resolution=[1080,1920],fps=p.FPS,fullDecode='passed',loudnessLUFS=float(stats['input_i']),
        truePeakDbTP=float(stats['input_tp']),encodedFrameChecks=visual,captionBottom=cap_bottom,
        sourceDataAndEdition2MasterUnchanged=True,mathEvidence='../julia-validation.json',
        productionScriptSha256=digest(p.ROOT/'produce.py'),
        reviewScope='Five actual encoded frames compared to deterministic references; all five scene stills visually reviewed; full technical decode. Not a full-duration audiovisual audition.',
        captionMethod=tl['captionMethod'],publication='not uploaded; new short created locally')
    (p.OUT/'validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result))

if __name__=='__main__':main()
