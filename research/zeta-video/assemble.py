"""Assemble recorded mathematical scenes and disclosed illustrative footage.

publish: graph.riemann.video.production.assembly
consumer: graph.riemann.video.animation
consumer: graph.riemann.video.production.script

No generated image replaces numerical evidence. Voice only; external captions
are approximate sentence-weight timings rather than forced word alignment.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, math, re, subprocess, textwrap, wave
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
RELEASE=ROOT/'release'
OVERLAYS=RELEASE/'overlays'
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)
SCRIPT=json.loads((ROOT/'script.json').read_text(encoding='utf-8-sig'))
RECEIPTS={r['id']:r for r in json.loads((ROOT/'audio/receipts.json').read_text(encoding='utf-8-sig'))}
CHAPTERS=SCRIPT['chapters']
FPS=24
TOTAL=sum(RECEIPTS[c['id']]['video_duration'] for c in CHAPTERS)
FINAL=RELEASE/'graph2-zeta-in-color-and-3d.mp4'
HISTORY=['history-paper','history-chalk','history-computer']
EDITS=json.loads((ROOT/'production-edits.json').read_text(encoding='utf-8-sig'))
HISTORY_CLIPS=EDITS['history_clips']
assert [x['slot'] for x in HISTORY_CLIPS]==['paper','chalk','computer']

def clip_path(clip):
    path=(ROOT/clip['path']).resolve()
    assert path.is_relative_to(ROOT),path
    return path

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=True),encoding='utf-8')

def run(args,log,timeout=600):
    result=subprocess.run([FFMPEG,'-hide_banner','-nostdin','-y',*map(str,args)],
                          capture_output=True,creationflags=FLAGS,timeout=timeout)
    (RELEASE/'logs').mkdir(exist_ok=True)
    (RELEASE/'logs'/log).write_bytes(result.stderr)
    if result.returncode: raise RuntimeError(f'{log}: {result.stderr.decode(errors="replace")[-2500:]}')
    return result

def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',size)

def text(draw,xy,value,size=32,fill='#e5edf8',bold=False):
    draw.text(xy,value,font=font(size,bold),fill=fill)

def wrap(draw,value,width,size,bold=False):
    lines=[];line=''
    for word in value.split():
        trial=(line+' '+word).strip()
        if draw.textlength(trial,font=font(size,bold))>width and line:
            lines.append(line);line=word
        else:line=trial
    return lines+[line] if line else lines

def timeline():
    current=0;rows=[]
    for c in CHAPTERS:
        r=RECEIPTS[c['id']]
        rows.append(dict(id=c['id'],title=c['title'],start=current,end=current+r['video_duration'],
                         duration=r['video_duration'],voice_start=current+.5,
                         voice_end=current+.5+r['audio_duration']))
        current+=r['video_duration']
    return rows

def clock(seconds,millis=False):
    ms=round(seconds*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}' if millis else f'{h*60+m:02d}:{s:02d}'

def prepare():
    RELEASE.mkdir(exist_ok=True);OVERLAYS.mkdir(exist_ok=True)
    (RELEASE/'logs').mkdir(exist_ok=True)
    intro=Image.new('RGBA',(1920,1080),(0,0,0,0));dr=ImageDraw.Draw(intro)
    dr.rounded_rectangle((75,65,1020,135),18,fill=(6,16,31,225),outline=(126,219,215,180),width=2)
    text(dr,(100,80),'Artistic introduction · AI-generated',31,'#a9eee9',True)
    dr.rectangle((0,695,1920,1080),fill=(5,14,28,228))
    text(dr,(100,735),'ZETA IN COLOR + 3D',76,'#ffffff',True)
    for i,line in enumerate(wrap(dr,SCRIPT['subtitle'],1650,38)):
        text(dr,(105,845+i*49),line,38,'#c3d2e8')
    text(dr,(105,992),'Graph2  ·  Mark Noon  ·  Computed scientific scenes follow',26,'#8fdedb')
    intro.save(OVERLAYS/'intro-title.png')
    for clip in HISTORY_CLIPS:
        badge=Image.new('RGBA',(1100,619),(0,0,0,0));dr=ImageDraw.Draw(badge)
        licensed=clip['kind']=='licensed_stock'
        dr.rectangle((0,529 if licensed else 553,1100,619),fill=(4,12,25,235))
        text(dr,(18,540 if licensed else 567),clip['badge'],28,'#f2f6ff',True)
        if licensed:text(dr,(18,579),'Illustrative scene, not archival footage',22,'#bfd3e4')
        dr.rectangle((0,0,1099,618),outline='#76cfcf',width=2)
        badge.save(OVERLAYS/f'history-{clip["slot"]}-badge.png')
    # A code-native thumbnail uses actual data-rendered geometry, not AI art.
    thumb=Image.new('RGB',(1280,720),'#08111f');dr=ImageDraw.Draw(thumb)
    geometry=Image.open(ROOT/'renders/preview-geometry.png').convert('RGB').crop((75,235,1218,925))
    geometry.thumbnail((755,640),Image.Resampling.LANCZOS)
    thumb.paste(geometry,(0,(720-geometry.height)//2))
    dr=ImageDraw.Draw(thumb);dr.rounded_rectangle((755,62,1245,660),24,fill='#112439',outline='#2e5b70',width=2)
    text(dr,(790,98),'GRAPH2',27,'#7edbd7',True)
    text(dr,(790,165),'ZETA',94,'#ffffff',True)
    text(dr,(792,275),'IN COLOR',54,'#ffbf73',True)
    text(dr,(792,346),'+ 3D',82,'#c7a5ff',True)
    text(dr,(790,477),'Zeros · slopes · primes',29,'#c3d2e8')
    text(dr,(790,554),'Actual computed geometry',24,'#8fdedb')
    text(dr,(790,600),'Mark Noon',25,'#c3d2e8')
    thumb.save(RELEASE/'thumbnail.png')
    rows=timeline();captions=[];n=1
    for c,row in zip(CHAPTERS,rows):
        chunks=[]
        for sentence in re.split(r'(?<=[.!?])\s+',c['narration'].strip()):
            words=sentence.split();part=[]
            for word in words:
                if len(' '.join(part+[word]))>83 and part:chunks.append(' '.join(part));part=[]
                part.append(word)
            if part:chunks.append(' '.join(part))
        weights=[len(x.split())+.35*len(re.findall(r'[,;:.!?]',x)) for x in chunks]
        total=sum(weights);pos=row['voice_start'];available=RECEIPTS[c['id']]['audio_duration']
        for chunk,weight in zip(chunks,weights):
            end=pos+available*weight/total
            lines=textwrap.wrap(chunk,width=43,break_long_words=False)
            captions.append(f'{n}\n{clock(pos,True)} --> {clock(end,True)}\n'+ '\n'.join(lines)+'\n')
            n+=1;pos=end
    (ROOT/'captions.en.srt').write_text('\n'.join(captions),encoding='utf-8')
    (RELEASE/'captions.en.srt').write_text('\n'.join(captions),encoding='utf-8')
    def escape(s):return s.replace('\\','\\\\').replace('=','\\=').replace(';','\\;').replace('#','\\#').replace('\n',' ')
    metadata=[';FFMETADATA1','title='+escape(SCRIPT['title']),'artist=Mark Noon','comment=Computed mathematical graphics; illustrative AI footage disclosed on screen.']
    for row in rows:metadata+=['[CHAPTER]','TIMEBASE=1/1000',f'START={round(row["start"]*1000)}',f'END={round(row["end"]*1000)}','title='+escape(row['title'])]
    (RELEASE/'chapters.ffmetadata').write_text('\n'.join(metadata)+'\n',encoding='utf-8')
    save(RELEASE/'timeline.json',{'trace_id':'graph.riemann.video.production.captions','duration':TOTAL,'fps':FPS,'chapters':rows,'narration_delay_seconds':.5,
         'captions':'Approximate sentence-weight timing, not word-aligned transcription.'})
    description=f'''Explore the Riemann zeta function as actual computed 3D output geometry, with derivative-magnitude color, zero checks, and a classical connection to prime powers. Mark Noon guided this Graph2 experiment.

For sigma in [0,1], t in [1,101], we plot (Re zeta(s), t, Im zeta(s)). Elementary identities explain why the output axis detects zeros and why |gradient Im zeta| = |zeta prime|. Radial asinh compression preserves phase and zeros but changes distances and curvature. Finite numerical checks are not an exhaustive interval certificate. The finite zero sum approximates weighted prime powers; it is not an instant primality test.

An additional Julia check covered all 102,051 grid values (maximum discrepancy about 7.07e-11), 55 derivative points (within 5.01e-11), and 29 zero residuals (at most 5.89e-14). Differences include the grid's 10-decimal export rounding. These finite binary64 checks are not interval certificates. Evidence: math/julia/main.maths.riemann.video.julia.results.json.

The November 2026 external formal-proof update is attributed to its sources below. We did not rebuild that proof locally. This project claims reproducible integration and educational value, not a new theorem or invention of phase plots, 3D zeta graphs, or the explicit formula.

CHAPTERS
'''+ '\n'.join(clock(r['start'])+' '+r['title'] for r in rows)+'''

PROJECT & REPRODUCIBILITY
https://github.com/UserLevelUp/graph2
Branch: graph/zeta-spiral-versions-20261129
Video source, numerical evidence, caption file, media hashes and sources: research/zeta-video/

SOURCES & PRIOR WORK
Alpoge announcement: https://alpo.ge/remark.pdf
Lean/Mathlib certification: https://leanprover-community.github.io/blog/posts/riemann-hypothesis/
Independent verification and scope (MIT): https://math.mit.edu/~drew/grh/
Wegert, phase plots (2010): https://arxiv.org/abs/1007.2295
Stopple, zeta visualizations: https://web.math.ucsb.edu/~stopple/zeta.html
NIST, graphics: https://dlmf.nist.gov/25.3
NIST, prime distribution: https://dlmf.nist.gov/25.16
Belovas & Sabaliauskas, 3D visualization (2020): https://journals.sagepub.com/doi/10.15388/20-INFOR434
Montgomery & Vaughan, explicit formula: https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf

CREDITS & AI DISCLOSURE
Mark Noon: human direction and co-creation; independent researcher.
Codex assisted implementation, analysis, writing and production. Gemini Hydrogen through Antigravity reviewed the educational outline, script and selected stills. Runway produced the marked artistic introduction and generated illustrative scenes. Licensed illustrative footage is credited on screen. These scenes are not archival footage or mathematical evidence. Narration: Eleven v4, Leslie, through Runway. Voice only, without music.

The scientific scenes use recorded numerical data. The source package records finite test limits, AI assistance and exact media hashes so others can reproduce and challenge the interpretation.
'''
    stock_credits='\n'.join('Stock: '+x['credit']+'; asset '+x.get('asset_id','recorded in licensing metadata')+'; '+x.get('license','licensed for this production')+'. Raw stock is not redistributed.' for x in HISTORY_CLIPS if x['kind']=='licensed_stock')
    description+=('\n'+stock_credits+'\n') if stock_credits else ''
    assert len(description)<5000,len(description)
    (ROOT/'publication-description.txt').write_text(description,encoding='utf-8')
    (RELEASE/'youtube-description.txt').write_text(description,encoding='utf-8')
    save(ROOT/'publication.json',{'trace_id':'graph.riemann.video.production.publish','title':SCRIPT['title'],'description':description,'descriptionCharacters':len(description),
         'status':'prepared_not_uploaded','requested_visibility':'public','category':'Education',
         'publication_ready':False,
         'video':str(FINAL),'thumbnail':str(RELEASE/'thumbnail.png'),'captions':str(RELEASE/'captions.en.srt'),
         'ai_generated_realistic_recreations':True,'publish_owner':'root coordinator'})
    print(f'Prepared metadata, captions, overlays and thumbnail; duration {TOTAL:.3f}s',flush=True)

def inspect_illustrations():
    qadir=RELEASE/'illustration-preflight';qadir.mkdir(exist_ok=True)
    sources=[('runway-intro',ROOT/'renders/runway-intro.mp4')]+[(x['slot'],clip_path(x)) for x in HISTORY_CLIPS]
    sheet=Image.new('RGB',(1280,4*400),'#08111f');dr=ImageDraw.Draw(sheet)
    for row,(name,path) in enumerate(sources):
        for column,second in enumerate((1.5,5.0)):
            dest=qadir/f'{name}-{second}.png'
            run(['-ss',second,'-i',path,'-frames:v','1','-vf','scale=640:360',dest],f'preflight-{name}-{second}.log')
            sheet.paste(Image.open(dest).convert('RGB'),(column*640,row*400))
            text(dr,(column*640+12,row*400+365),f'{name} at {second:.1f}s',21)
    sheet.save(RELEASE/'illustration-preflight.png')
    print(RELEASE/'illustration-preflight.png',flush=True)

def parse_loudness(stderr):
    values=re.findall(r'\{\s*"input_i".*?\}',stderr,re.S)
    if not values:raise ValueError('Missing loudnorm measurement')
    return json.loads(values[-1])

def normalize_audio():
    outdir=RELEASE/'audio';outdir.mkdir(exist_ok=True)
    stats=[]
    for c in CHAPTERS:
        identifier=c['id'];source=ROOT/'audio'/f'{identifier}.mp3';out=outdir/f'{identifier}.wav'
        receipt=out.with_suffix('.json');duration=RECEIPTS[identifier]['video_duration']
        key=dict(source_sha256=sha(source),duration=duration,target_lufs=-16,true_peak_ceiling=-1.5,delay=.5,sample_clock_version=2)
        if out.exists() and receipt.exists() and json.loads(receipt.read_text()).get('input')==key:
            stats.append(json.loads(receipt.read_text()));continue
        fmt='aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo'
        measured=run(['-i',source,'-vn','-af',fmt+',loudnorm=I=-16:TP=-1.8:LRA=11:print_format=json','-f','null','-'],f'{identifier}.loudness-pass1.log')
        m=parse_loudness(measured.stderr.decode(errors='replace'))
        af=(fmt+',loudnorm=I=-16:TP=-1.8:LRA=11:measured_I='+m['input_i']+':measured_TP='+m['input_tp']+
            ':measured_LRA='+m['input_lra']+':measured_thresh='+m['input_thresh']+':offset='+m['target_offset']+
            ':linear=true:print_format=json,aresample=48000,asetpts=N/SR/TB,adelay=500|500,apad,atrim=end_sample='+
            str(round(duration*48000))+',asetpts=N/SR/TB')
        result=run(['-i',source,'-vn','-af',af,'-ar','48000','-ac','2','-c:a','pcm_s16le',out],f'{identifier}.loudness-pass2.log')
        with wave.open(str(out),'rb') as check:
            assert check.getnframes()==round(duration*48000),(identifier,check.getnframes(),duration)
        record=dict(id=identifier,input=key,measurement=m,normalization=parse_loudness(result.stderr.decode(errors='replace')),
                    normalized_sha256=sha(out),codec='PCM s16le 48000 Hz stereo',
                    note='-1.8 dBTP processing target reserves 0.3 dB for AAC; delivery ceiling -1.5 dBTP.')
        save(receipt,record);stats.append(record);print(f'Normalized {identifier}',flush=True)
    output=RELEASE/'narration.wav'
    with wave.open(str(output),'wb') as joined:
        joined.setparams((2,2,48000,0,'NONE','not compressed'))
        for c in CHAPTERS:
            with wave.open(str(outdir/(c['id']+'.wav')),'rb') as part:
                assert part.getparams()[:3]==(2,2,48000)
                assert part.getnframes()==round(RECEIPTS[c['id']]['video_duration']*48000)
                joined.writeframes(part.readframes(part.getnframes()))
    with wave.open(str(output),'rb') as check:
        assert check.getnframes()==round(TOTAL*48000),(check.getnframes(),TOTAL)
    save(RELEASE/'audio-normalization.json',{'chapters':stats,'continuous_narration_sha256':sha(output)})
    verify_audio_timing()

def verify_audio_timing():
    checks=[];total=0
    for chapter in CHAPTERS:
        identifier=chapter['id']
        with wave.open(str(RELEASE/'audio'/f'{identifier}.wav'),'rb') as audio:
            count=audio.getnframes()
            assert count==round(RECEIPTS[identifier]['video_duration']*48000),(identifier,count)
            assert not any(audio.readframes(24000)),identifier
            checks.append(dict(id=identifier,samples=count,initial_silent_samples=24000))
            total+=count
    assert total==round(TOTAL*48000)
    save(RELEASE/'audio-timing.json',dict(trace_id='graph.riemann.video.production.audio',sample_rate=48000,
         total_samples=total,duration=total/48000,chapters=checks,narration_delay_seconds=.5))
    print(f'Audio timing passed: {total} samples; {total/48000:.3f}s; all 11 prefixes silent for .5s',flush=True)

def require_inputs():
    needed=[ROOT/'renders'/f'{c["id"]}.mp4' for c in CHAPTERS]+[ROOT/'renders/runway-intro.mp4']+[clip_path(x) for x in HISTORY_CLIPS]
    missing=[str(x) for x in needed if not x.exists() or x.stat().st_size==0]
    if missing:raise FileNotFoundError('Pending render inputs: '+', '.join(missing))
    validation=ROOT/'renders/validation.json'
    if not validation.exists():raise FileNotFoundError('Native full decode validation.json is not ready')
    value=json.loads(validation.read_text(encoding='utf-8-sig'))
    assert {x['id'] for x in value['chapters']}=={c['id'] for c in CHAPTERS}
    for record in value['chapters']:
        assert record['fullDecode']=='passed'
        assert sha(ROOT/'renders'/f'{record["id"]}.mp4')==record['sha256'],record['id']

def compose_visuals():
    outdir=RELEASE/'visuals';outdir.mkdir(exist_ok=True)
    intro=outdir/'01_overview.mp4';native=ROOT/'renders/01_overview.mp4'
    intro_filter=('[1:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=24,trim=duration=10,setpts=PTS-STARTPTS[art];'
                  '[art][2:v]overlay=0:0:shortest=1[title];'
                  '[0:v]trim=start=10,setpts=PTS-STARTPTS[native];'
                  '[title][native]concat=n=2:v=1:a=0,format=yuv420p[v]')
    run(['-i',native,'-i',ROOT/'renders/runway-intro.mp4','-loop','1','-i',OVERLAYS/'intro-title.png',
         '-filter_complex_threads','2','-filter_complex',intro_filter,'-map','[v]','-an','-c:v','libx264','-preset','fast',
         '-crf','19','-threads','4','-r','24','-t',RECEIPTS['01_overview']['video_duration'],
         '-video_track_timescale','12288','-movflags','+faststart',intro], 'overview-composite.log')
    history=outdir/'01b_history.mp4'
    args=['-i',ROOT/'renders/01b_history.mp4']
    for clip in HISTORY_CLIPS:args+=['-i',clip_path(clip)]
    for clip in HISTORY_CLIPS:args+=['-loop','1','-i',OVERLAYS/f'history-{clip["slot"]}-badge.png']
    # Per-source badges distinguish licensed stock and generated recreation.
    # Native header/citations stay visible outside the 1100x619 inset.
    filters=[]
    prior='0:v'
    for i,start in enumerate((0,20,40),1):
        filters.append(f'[{i}:v]scale=1100:619:force_original_aspect_ratio=increase,crop=1100:619,setsar=1,fps=24,trim=duration=8,setpts=PTS-STARTPTS[clip{i}]')
        clip=f'clip{i}'
        if i==2 and HISTORY_CLIPS[i-1]['kind']=='ai_generated':
            # Deliberately defocus generated pseudo-equations. These are
            # illustrative human scenes, never mathematical source material.
            filters += ['[clip2]split[person2][board2]',
                        '[board2]crop=640:535:460:0,gblur=sigma=14[softboard2]',
                        '[person2][softboard2]overlay=460:0[softclip2]']
            clip='softclip2'
        filters.append(f'[{clip}][{i+3}:v]overlay=0:0:shortest=1,setpts=PTS+{start}/TB[marked{i}]')
        filters.append(f'[{prior}][marked{i}]overlay=95:270:eof_action=pass:repeatlast=0:enable=\'between(t,{start},{start+8-1/24})\'[stage{i}]')
        prior=f'stage{i}'
    filters.append('[stage3]format=yuv420p[v]')
    args+=['-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map','[v]','-an','-c:v','libx264',
           '-preset','fast','-crf','19','-threads','4','-r','24','-t',RECEIPTS['01b_history']['video_duration'],
           '-video_track_timescale','12288','-movflags','+faststart',history]
    run(args,'history-composite.log')
    compose_outro()
    concat_visuals()

def compose_outro():
    screenshot=Image.open(ROOT/'app/embedded-window.png').convert('RGB')
    screenshot.thumbnail((1100,619),Image.Resampling.LANCZOS)
    panel=Image.new('RGB',(1100,619),'#08111f')
    panel.paste(screenshot,((1100-screenshot.width)//2,(619-screenshot.height)//2))
    ImageDraw.Draw(panel).rectangle((0,0,1099,618),outline='#76cfcf',width=2)
    panel.save(OVERLAYS/'embedded-app.png')
    run(['-i',ROOT/'renders/10_outro.mp4','-loop','1','-i',OVERLAYS/'embedded-app.png',
         '-filter_complex_threads','2','-filter_complex',"[0:v][1:v]overlay=95:270:enable='lt(t,12)',format=yuv420p[v]",
         '-map','[v]','-an','-c:v','libx264','-preset','fast','-crf','19','-threads','4','-r','24',
         '-t',RECEIPTS['10_outro']['video_duration'],'-video_track_timescale','12288','-movflags','+faststart',
         RELEASE/'visuals/10_outro.mp4'],'outro-app-composite.log')

def concat_visuals():
    outdir=RELEASE/'visuals'
    listing=[]
    for c in CHAPTERS:
        path=outdir/f'{c["id"]}.mp4' if c['id'] in ('01_overview','01b_history','10_outro') else ROOT/'renders'/f'{c["id"]}.mp4'
        assert "'" not in str(path)
        listing.append("file '"+path.as_posix()+"'")
    (RELEASE/'visuals.concat.txt').write_text('\n'.join(listing)+'\n',encoding='utf-8')
    run(['-f','concat','-safe','0','-i',RELEASE/'visuals.concat.txt','-map','0:v:0','-an','-c:v','copy',
         '-t',TOTAL,'-movflags','+faststart',RELEASE/'visuals.mp4'],'visual-concat.log')

def assemble():
    require_inputs();normalize_audio();compose_visuals()
    mux()

def mux():
    run(['-i',RELEASE/'visuals.mp4','-i',RELEASE/'narration.wav','-f','ffmetadata','-i',RELEASE/'chapters.ffmetadata',
         '-i',RELEASE/'captions.en.srt','-map','0:v:0','-map','1:a:0','-map','3:0','-map_metadata','2','-map_chapters','2',
         '-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-c:s','mov_text',
         '-metadata:s:s:0','language=eng','-metadata:s:s:0','title=English (approximate timing)',
         '-t',TOTAL,'-movflags','+faststart',FINAL], 'final-mux.log')
    print(f'Assembled {FINAL}',flush=True)

def verify():
    verify_audio_timing()
    reader=imageio_ffmpeg.read_frames(str(FINAL),pix_fmt='rgb24');info=next(reader);reader.close()
    assert info['size']==(1920,1080) and abs(info['fps']-24)<1e-6,info
    assert 300<=info['duration']<=600 and abs(info['duration']-TOTAL)<.12,info
    run(['-v','error','-threads','2','-i',FINAL,'-map','0:v:0','-map','0:a:0','-f','null','-'],'final-full-decode.log')
    peak=run(['-i',FINAL,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],'final-loudness.log')
    loudness=parse_loudness(peak.stderr.decode(errors='replace'))
    assert abs(float(loudness['input_i'])+16)<.7,loudness
    assert float(loudness['input_tp'])<=-1.5,loudness
    rows=timeline();samples=[('art-intro',2.0)]
    history=next(x for x in rows if x['id']=='01b_history')
    samples += [('history-'+name,history['start']+offset) for name,offset in zip(['paper','native','chalk','computer'],[3,12,23,43])]
    samples += [(r['id'],r['start']+r['duration']*.5) for r in rows if r['id']!='01b_history']
    samples.append(('outro-embedded-app',next(r['start'] for r in rows if r['id']=='10_outro')+5))
    samples.append(('outro-final',TOTAL-3))
    qadir=RELEASE/'qa';qadir.mkdir(exist_ok=True)
    sheet=Image.new('RGB',(1920,math.ceil(len(samples)/3)*400),'#08111f');dr=ImageDraw.Draw(sheet)
    for i,(name,position) in enumerate(samples):
        dest=qadir/f'{name}.png'
        run(['-ss',position,'-i',FINAL,'-frames:v','1','-vf','scale=640:360',dest],f'qa-{name}.log')
        x=(i%3)*640;y=(i//3)*400
        sheet.paste(Image.open(dest).convert('RGB'),(x,y));text(dr,(x+12,y+365),clock(position)+'  '+name,21)
    sheet.save(RELEASE/'contact-sheet.png')
    metadata=run(['-i',FINAL,'-f','ffmetadata','-'],'final-metadata.log').stdout.decode('utf-8',errors='replace')
    assert metadata.count('[CHAPTER]')==len(CHAPTERS),metadata
    (RELEASE/'verified.ffmetadata').write_text(metadata,encoding='utf-8')
    validation=dict(trace_id='graph.riemann.video.production.validation',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    video=str(FINAL),video_sha256=sha(FINAL),bytes=FINAL.stat().st_size,duration=info['duration'],
                    expected_duration=TOTAL,size=list(info['size']),fps=info['fps'],video_codec=info.get('codec'),
                    full_video_audio_decode='passed',chapters=len(CHAPTERS),loudness=loudness,
                    subtitle_timing='Approximate sentence weights; embedded mov_text and separate SRT.',
                    audio_policy='Voice only; all generated-footage source audio discarded.',
                    visual_review='Contact sheet exported; final human/coordinator visual review remains required.')
    save(RELEASE/'validation.json',validation)
    provenance=[ROOT/'script.json',ROOT/'assemble.py',ROOT/'render.py',ROOT/'audio/receipts.json',
                ROOT/'renders/validation.json',ROOT/'math/audit.json',ROOT/'math/scale-check.json',
                ROOT.parent/'zeta-surface/surface-data.json',ROOT.parent/'zeta-surface/output-data.json',
                ROOT/'coordination/reviews.json',ROOT/'renders/runway-intro.mp4']
    provenance += [ROOT/'app/embedded-window.png',OVERLAYS/'embedded-app.png']
    provenance += [RELEASE/'audio-timing.json',RELEASE/'audio-normalization.json']
    provenance += [clip_path(x) for x in HISTORY_CLIPS]
    provenance += [ROOT/'production-edits.json',ROOT/'math/julia/main.maths.riemann.video.julia.results.json',ROOT/'publication-source.json']
    provenance += [ROOT/'audio'/f'{c["id"]}.mp3' for c in CHAPTERS]
    provenance += [ROOT/'renders'/f'{c["id"]}.mp4' for c in CHAPTERS]
    provenance += [FINAL,RELEASE/'thumbnail.png',RELEASE/'captions.en.srt',RELEASE/'youtube-description.txt']
    manifest=dict(trace_id='graph.riemann.video.production.media',validation=validation,
                  files=[dict(path=p.relative_to(PROJECT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in provenance],
                  illustration_intervals=[dict(start=0,end=10,kind='AI artistic opening')]+
                    [dict(start=history['start']+s,end=history['start']+s+8,kind=x['kind'],credit=x['credit']) for s,x in zip((0,20,40),HISTORY_CLIPS)],
                  credits=dict(human='Mark Noon',tools=['Codex','Gemini Hydrogen via Antigravity','Runway','Eleven v4 Leslie via Runway'],
                               carbon='Attempted; timed out; no review credited',stock=[x for x in HISTORY_CLIPS if x['kind']=='licensed_stock']),
                  illustrative_edit='All inserts are labelled illustrative; generated chalkboard background is defocused only if that fallback is selected.')
    save(ROOT/'media-manifest.json',manifest)
    publication=json.loads((ROOT/'publication.json').read_text());publication.update(status='assembled_verified_not_uploaded',video_sha256=sha(FINAL),duration=info['duration'])
    source=json.loads((ROOT/'publication-source.json').read_text(encoding='utf-8-sig'))
    assert source['source_repository']['isPrivate'] is False,source
    publication['public_source_verified']=True
    publication['source_repository']=source['source_repository']
    publication['source_visibility_verified_utc']=source['verified_utc']
    save(ROOT/'publication.json',publication)
    print(json.dumps(validation,indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','illustrations','audio','audio-check','assemble','outro','remux','verify','all']);a=p.parse_args()
    if a.action in ('prepare','all'):prepare()
    if a.action=='illustrations':inspect_illustrations()
    if a.action=='audio':normalize_audio()
    if a.action=='audio-check':verify_audio_timing()
    if a.action=='remux':normalize_audio();mux()
    if a.action=='outro':compose_outro();concat_visuals();mux()
    if a.action in ('assemble','all'):assemble()
    if a.action in ('verify','all'):verify()
