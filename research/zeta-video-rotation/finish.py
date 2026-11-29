"""Reproducible Edition 2 editorial corrections and quiet chapter cues.

defines: graph.riemann.video.rotation.finishing
consumer: graph.riemann.video.rotation.production
publish: graph.riemann.video.rotation.finishing.validation
"""
from __future__ import annotations
import asyncio, datetime, hashlib, json, re, subprocess, textwrap, wave
from pathlib import Path
import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw
import render

ROOT = Path(__file__).resolve().parent
RELEASE = ROOT / 'release'
OUT = RELEASE / 'finished'
OUT.mkdir(exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
FPS, SR = 24, 48000
SOURCE = RELEASE / 'graph2-zeta-rotation-in-color-and-3d.mp4'
EXPECTED = '0ac1b224df30c1c984bcafc79882f4a909ead2b336641e4bc9a3ef78b1271838'
FINAL = OUT / 'graph2-zeta-rotation-finished.mp4'
TIMELINE = json.loads((RELEASE / 'timeline.json').read_text())
SCRIPT = json.loads((ROOT / 'script.json').read_text(encoding='utf-8'))
CHANGED = ['04b_endon_winding', '06b_local_origins']

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(2**20), b''): h.update(chunk)
    return h.hexdigest()

def save(name, obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')

def run(args, name):
    r=subprocess.run([FF,'-hide_banner','-nostdin','-y',*map(str,args)],capture_output=True,creationflags=FLAGS)
    (OUT/(name+'.log')).write_bytes(r.stderr)
    if r.returncode: raise RuntimeError(r.stderr.decode(errors='replace')[-3000:])
    return r

def loudness(data):
    matches=re.findall(r'\{\s*"input_i".*?\}',data,re.S)
    return json.loads(matches[-1])

def wavread(p):
    with wave.open(str(p),'rb') as w:
        assert w.getnchannels()==2 and w.getsampwidth()==2 and w.getframerate()==SR
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).copy()

def wavwrite(p,a):
    with wave.open(str(p),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(np.asarray(a,dtype='<i2').tobytes())

def revise_script():
    for ch in SCRIPT['chapters']:
        if ch['id']==CHANGED[0]:
            ch['narration']=ch['narration'].replace(
                'As t rises from one to one hundred and one, the Riemann Siegel angle minus theta drives continuous clockwise rotation across all four quadrants.',
                'The Riemann Siegel angle minus theta sets the rotating ray. Its direction changes at low heights, then becomes clockwise; phase is undefined at a zero.')
        if ch['id']==CHANGED[1]:
            ch['narration']=ch['narration'].replace('the leading Taylor term becomes quadratic.',
                'the nonzero second derivative makes the leading Taylor term quadratic.')
            ch['narration']=ch['narration'].replace('zeta prime having no such double-turn zeros',
                'zeta prime having no zeros')
    save('script.json',SCRIPT)

async def voices():
    notes=[]
    for ch,row in zip(SCRIPT['chapters'],TIMELINE['chapters']):
        cid=ch['id']
        if cid not in CHANGED: continue
        mp3=OUT/(cid+'.mp3')
        await edge_tts.Communicate(ch['narration'],voice='en-US-AvaNeural',rate='-4%').save(str(mp3))
        raw=OUT/(cid+'-raw.wav')
        run(['-i',mp3,'-ar',SR,'-ac',2,'-c:a','pcm_s16le',raw],cid+'-decode')
        duration=len(wavread(raw))/SR
        target=row['voice_end']-row['voice_start']
        ratio=duration/target
        assert .85 < ratio < 1.15, (cid,ratio)
        # Retain original chapter timing and voice onset; pitch-preserving time fit.
        fitted=OUT/(cid+'-fitted.wav')
        run(['-i',raw,'-af',f'atempo={ratio:.10f},apad,atrim=duration={target:.10f}',
             '-ar',SR,'-ac',2,'-c:a','pcm_s16le',fitted],cid+'-fit')
        m=loudness(run(['-i',fitted,'-af','loudnorm=I=-16:TP=-1.6:LRA=8:print_format=json','-f','null','-'],cid+'-measure').stderr.decode())
        filt=(f'loudnorm=I=-16:TP=-1.6:LRA=8:measured_I={m["input_i"]}:'
              f'measured_TP={m["input_tp"]}:measured_LRA={m["input_lra"]}:'
              f'measured_thresh={m["input_thresh"]}:offset={m["target_offset"]}:linear=true,'
              f'aresample={SR},adelay=500|500,apad,atrim=end_sample={round(row["duration"]*SR)}')
        run(['-i',fitted,'-af',filt,'-ar',SR,'-ac',2,'-c:a','pcm_s16le',OUT/(cid+'.wav')],cid+'-normalize')
        notes.append(dict(id=cid,time_fit_ratio=ratio,voice='en-US-AvaNeural',text_sha256=hashlib.sha256(ch['narration'].encode()).hexdigest()))
        print('Corrected narration:',cid,flush=True)
    save('voice-edits.json',notes)

def panels():
    specs={
      CHANGED[0]: ('ROTATION IN THE COMPLEX PLANE',[
        'Looking along t removes height and exposes phase winding.',
        'The ray angle is −θ(t). It changes direction at low t; clockwise at larger t.',
        'Real Hardy Z(t) sets signed amplitude. A sign change selects the opposite ray.',
        'At a zero the phase is undefined; the output curve passes through (0, 0).',
        'All 29 zeros share that 2D origin, separated by height in 3D.'
      ],['ζ(½ + it) = e^(−iθ(t)) Z(t)','Z(t) ∈ ℝ,   Z(t_k) = 0','⇒  ζ(½ + it_k) = (0, 0)']),
      CHANGED[1]: ('LOCAL LOOPS & SPEISER',[
        'For sufficiently small loops: ordinary point → 1 turn about ζ(c).',
        'Simple derivative zero: ζ′(c) = 0, ζ″(c) ≠ 0 → 2 turns about ζ(c).',
        'A zero of order m of ζ′ gives m + 1 local turns about ζ(c).',
        'Speiser: RH ⇔ no ζ′ zeros in 0 < Re(s) < ½.',
        'Finite-radius loops may enclose additional preimages. Numerical winding needs checks.'
      ],['F_c(s) = ζ(s) − ζ(c)'])}
    for cid,(title,lines,formula) in specs.items():
        im=Image.new('RGBA',(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(im)
        dr.rounded_rectangle((1250,243,1840,944),20,fill=render.PANEL)
        render.panel(dr,title,lines,formula)
        if cid == '06b_local_origins':
            # The 2|d| rule is only the quadratic local approximation.
            dr.rectangle((866,528,1210,563),fill='#0d1a2d')
            render.text(dr,(868,530),'Smallest tested loop: 1 turn',18,render.MUTED)
            value=render.ROT['localOrigins']['centers'][3]['zetaPrime']['abs']
            dr.rectangle((1081,385,1213,413),fill='#0d1a2d')
            render.text(dr,(1084,386),f'|ζ′| ≈ {value:.3g}',15,render.FG)
        overlay=OUT/(cid+'-panel.png'); im.save(overlay)
        row=next(r for r in TIMELINE['chapters'] if r['id']==cid)
        run(['-i',ROOT/'renders'/(cid+'.mp4'),'-loop','1','-i',overlay,
             '-filter_complex_threads','2','-filter_complex','[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]',
             '-map','[v]','-an','-t',row['duration'],'-c:v','libx264','-preset','fast','-crf','19',
             '-threads','6','-r',24,'-video_track_timescale','12288',OUT/(cid+'.mp4')],cid+'-panel')
        print('Corrected panel:',cid,flush=True)

def audio_mix():
    n=round(TIMELINE['duration']*SR)
    mix=np.zeros((n,2),dtype=np.float32)
    for row in TIMELINE['chapters']:
        cid=row['id']; p=OUT/(cid+'.wav') if cid in CHANGED else RELEASE/'audio'/(cid+'.wav')
        a=wavread(p).astype(np.float32)/32768
        begin=round(row['start']*SR); expected=round(row['duration']*SR)
        assert len(a)==expected,(cid,len(a),expected)
        mix[begin:begin+len(a)]=a
    cues=[]
    # A soft filtered breath with a faint open-fifth shimmer; no external music.
    length=1.4; t=np.arange(round(length*SR))/SR
    rng=np.random.default_rng(20261129)
    noise=rng.normal(size=len(t)); freq=np.fft.rfftfreq(len(t),1/SR)
    spec=np.fft.rfft(noise)*np.exp(-((freq-950)/650)**2)
    airy=np.fft.irfft(spec,n=len(t)); airy/=max(abs(airy))
    env=np.sin(np.pi*t/length)**2
    mono=env*(.75*airy+.16*np.sin(2*np.pi*523.25*t)+.09*np.sin(2*np.pi*784.875*t))
    mono*=10**(-34/20)/max(abs(mono))
    cue=np.stack([mono,np.roll(mono,120)],axis=1)
    cue[:120,1]=0
    for row in TIMELINE['chapters'][1:]:
        # Source has >=1.5s tail silence and 0.5s next-chapter lead silence.
        start=row['start']-1.05; begin=round(start*SR)
        mix[begin:begin+len(cue)]+=cue
        cues.append(dict(chapter=row['id'],start=start,end=start+length,peak_dbfs=-34))
    peak=float(np.max(abs(mix))); assert peak<.95,peak
    wavwrite(OUT/'narration-and-transitions.wav',np.rint(mix*32767))
    wavwrite(OUT/'transition-cue.wav',np.rint(cue*32767))
    save('audio-edit.json',dict(trace_id='graph.riemann.video.rotation.finishing.audio',
      total_samples=n,rate=SR,peak=peak,cues=cues,
      note='Original synthesized cue in chapter pause, ending 0.15s before next narration; no continuous music.'))

def captions():
    def stamp(s):
        ms=round(s*1000); h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000)
        return f'{h:02}:{m:02}:{sec:02},{ms:03}'
    blocks=[]; index=1
    for ch,row in zip(SCRIPT['chapters'],TIMELINE['chapters']):
        chunks=[]
        for sentence in re.split(r'(?<=[.!?])\s+',ch['narration'].strip()):
            chunks.extend(textwrap.wrap(sentence,width=83,break_long_words=False,break_on_hyphens=False))
        weights=[len(x.split())+.35*len(re.findall(r'[,;:.!?]',x)) for x in chunks]
        pos=row['voice_start']
        for chunk,w in zip(chunks,weights):
            end=pos+(row['voice_end']-row['voice_start'])*w/sum(weights)
            blocks.append(f'{index}\n{stamp(pos)} --> {stamp(end)}\n'+'\n'.join(textwrap.wrap(chunk,width=43,break_long_words=False))+'\n')
            index+=1;pos=end
    (OUT/'captions.en.srt').write_text('\n'.join(blocks),encoding='utf-8')
    desc=(RELEASE/'youtube-description.txt').read_text(encoding='utf-8')
    desc=desc.replace("2 turns (720 degrees) around derivative saddles zeta'(c) = 0",
      "2 turns (720 degrees) around the tested simple derivative zeros zeta'(c) = 0, zeta''(c) != 0")
    desc=desc.replace('Stock: stokkete', "Editorial finish: clarified low-height phase direction and Speiser's all-derivative-zero criterion; original quiet transition cues mark the 13 chapter changes.\n\nStock: stokkete")
    assert len(desc)<5000
    (OUT/'youtube-description.txt').write_text(desc,encoding='utf-8')

def mux():
    paths=[]
    for row in TIMELINE['chapters']:
        cid=row['id']
        p=OUT/(cid+'.mp4') if cid in CHANGED else (RELEASE/'visuals'/(cid+'.mp4') if cid in ('01_overview','01b_history','10_outro') else ROOT/'renders'/(cid+'.mp4'))
        assert p.exists(),p
        paths.append("file '"+p.as_posix()+"'")
    listing=OUT/'visuals.txt';listing.write_text('\n'.join(paths)+'\n')
    run(['-f','concat','-safe','0','-i',listing,'-i',OUT/'narration-and-transitions.wav',
        '-f','ffmetadata','-i',RELEASE/'verified.ffmetadata','-map','0:v:0','-map','1:a:0',
        '-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','192k',
        '-t',TIMELINE['duration'],'-movflags','+faststart',FINAL],'final-mux')

def verify():
    r=run(['-i',FINAL,'-map','0:v:0','-map','0:a:0','-f','null','-'],'full-decode')
    m=loudness(run(['-i',FINAL,'-vn','-af','loudnorm=I=-16:TP=-1.6:LRA=8:print_format=json',
                   '-f','null','-'],'final-loudness').stderr.decode())
    assert -17<float(m['input_i'])<-15,m
    assert float(m['input_tp'])<-1,m
    assert sha(SOURCE)==EXPECTED,'Original master changed'
    save('validation.json',dict(trace_id='graph.riemann.video.rotation.finishing.validation',
       utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_sha256=EXPECTED,
       source_preserved=True,video=str(FINAL),video_sha256=sha(FINAL),bytes=FINAL.stat().st_size,
       full_audio_video_decode='passed',loudness=m,duration_seconds=TIMELINE['duration'],
       corrected_chapters=CHANGED,chapter_count=14,cue_count=13,
       caption_timing='Approximate sentence-weight timing; same voice onset and chapter boundaries.'))
    print(json.dumps({'finished':str(FINAL),'sha256':sha(FINAL),'loudness':m}),flush=True)

if __name__=='__main__':
    assert sha(SOURCE)==EXPECTED
    revise_script(); asyncio.run(voices()); panels(); audio_mix(); captions(); mux(); verify()
