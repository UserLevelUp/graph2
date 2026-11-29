"""Assemble Video 2: Zeta in Color, 3D, and Rotation with normalized voice, captions, and verification.

defines: graph.riemann.video.rotation.production.assembler
publish: graph.riemann.video.rotation.production.assembly
consumer: graph.riemann.video.rotation.animation
consumer: graph.riemann.video.rotation.production.script
consumer: graph.riemann.video.rotation.production.audio
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, math, re, subprocess, textwrap, wave
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
V1_ROOT = ROOT.parent / 'zeta-video'
RELEASE = ROOT / 'release'
OVERLAYS = RELEASE / 'overlays'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

SCRIPT = json.loads((ROOT / 'script.json').read_text(encoding='utf-8'))
RECEIPTS = {r['id']: r for r in json.loads((ROOT / 'audio' / 'receipts.json').read_text(encoding='utf-8'))}
CHAPTERS = SCRIPT['chapters']
FPS = 24
TOTAL = sum(RECEIPTS[c['id']]['video_duration'] for c in CHAPTERS)
FINAL = RELEASE / 'graph2-zeta-rotation-in-color-and-3d.mp4'
EDITS = json.loads((ROOT / 'production-edits.json').read_text(encoding='utf-8'))
HISTORY_CLIPS = EDITS['history_clips']
INTRO_CLIP = (ROOT / EDITS['intro_clip']).resolve()
APP_IMAGE = (ROOT / EDITS['embedded_app_screenshot']).resolve()


def clip_path(clip: dict) -> Path:
    path = (ROOT / clip['path']).resolve()
    assert path.is_relative_to(PROJECT), path
    return path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def save(path: Path, data: object) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True), encoding='utf-8')


def run(args, log: str, timeout: int = 900):
    result = subprocess.run([FFMPEG, '-hide_banner', '-nostdin', '-y', *map(str, args)],
                            capture_output=True, creationflags=FLAGS, timeout=timeout)
    (RELEASE / 'logs').mkdir(parents=True, exist_ok=True)
    (RELEASE / 'logs' / log).write_bytes(result.stderr)
    if result.returncode:
        raise RuntimeError(f'{log}: {result.stderr.decode(errors="replace")[-2500:]}')
    return result


def font(size: int, bold: bool = False):
    return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf', size)


def text(draw, xy, value: str, size: int = 32, fill: str = '#e5edf8', bold: bool = False):
    draw.text(xy, value, font=font(size, bold), fill=fill)


def wrap(draw, value: str, width: int, size: int, bold: bool = False):
    lines, line = [], ''
    for word in value.split():
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=font(size, bold)) > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def timeline():
    current = 0.0
    rows = []
    for c in CHAPTERS:
        r = RECEIPTS[c['id']]
        rows.append(dict(
            id=c['id'], title=c['title'], start=current, end=current + r['video_duration'],
            duration=r['video_duration'], voice_start=current + 0.5,
            voice_end=current + 0.5 + r['audio_duration'],
        ))
        current += r['video_duration']
    return rows


def clock(seconds: float, millis: bool = False) -> str:
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}' if millis else f'{h * 60 + m:02d}:{s:02d}'


def prepare():
    RELEASE.mkdir(parents=True, exist_ok=True)
    OVERLAYS.mkdir(parents=True, exist_ok=True)
    (RELEASE / 'logs').mkdir(parents=True, exist_ok=True)

    intro = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(intro)
    dr.rounded_rectangle((75, 65, 1060, 135), 18, fill=(6, 16, 31, 225), outline=(126, 219, 215, 180), width=2)
    text(dr, (100, 80), 'Artistic introduction · AI-generated', 31, '#a9eee9', True)
    dr.rectangle((0, 685, 1920, 1080), fill=(5, 14, 28, 232))
    text(dr, (100, 725), 'ZETA IN COLOR, 3D + ROTATION', 70, '#ffffff', True)
    for i, line in enumerate(wrap(dr, SCRIPT['subtitle'], 1680, 35)):
        text(dr, (105, 832 + i * 46), line, 35, '#c3d2e8')
    text(dr, (105, 992), 'Graph2 (Edition 2)  ·  Mark Noon  ·  Computed scientific scenes follow', 26, '#8fdedb')
    intro.save(OVERLAYS / 'intro-title.png')

    for clip in HISTORY_CLIPS:
        badge = Image.new('RGBA', (1100, 619), (0, 0, 0, 0))
        dr = ImageDraw.Draw(badge)
        licensed = clip['kind'] == 'licensed_stock'
        dr.rectangle((0, 529 if licensed else 553, 1100, 619), fill=(4, 12, 25, 235))
        text(dr, (18, 540 if licensed else 567), clip['badge'], 28, '#f2f6ff', True)
        if licensed:
            text(dr, (18, 579), 'Illustrative scene, not archival footage', 22, '#bfd3e4')
        dr.rectangle((0, 0, 1099, 618), outline='#76cfcf', width=2)
        badge.save(OVERLAYS / f'history-{clip["slot"]}-badge.png')

    # Data-rendered thumbnail showcasing full dazzling zeta ribbons + 3D rotation equation
    thumb = Image.new('RGB', (1280, 720), '#08111f')
    piv_src = ROOT / 'renders' / ('preview-rotation_pivot_wide.png' if (ROOT / 'renders' / 'preview-rotation_pivot_wide.png').exists() else 'preview-rotation_pivot.png')
    piv_img = Image.open(piv_src).convert('RGB').crop((80, 234, 1230, 884))
    piv_img.thumbnail((740, 650), Image.Resampling.LANCZOS)
    thumb.paste(piv_img, (18, (720 - piv_img.height) // 2))
    dr = ImageDraw.Draw(thumb)
    dr.rounded_rectangle((772, 48, 1252, 672), 24, fill='#112439', outline='#2e5b70', width=2)
    text(dr, (804, 80), 'GRAPH2  ·  EDITION 2', 24, '#7edbd7', True)
    text(dr, (804, 134), 'ZETA', 88, '#ffffff', True)
    text(dr, (804, 236), 'ROTATION', 58, '#f394df', True)
    text(dr, (804, 308), '+ PHASE', 58, '#ffbf73', True)
    text(dr, (804, 382), 'IN 3D', 64, '#c7a5ff', True)
    text(dr, (804, 482), 'Zero pivots · end-on winding', 25, '#c3d2e8')
    text(dr, (804, 520), '1-turn zeros vs 2-turn saddles', 25, '#8fdedb')
    text(dr, (804, 598), 'Mark Noon', 25, '#e5edf8', True)
    thumb.save(RELEASE / 'thumbnail.png')

    rows = timeline()
    captions = []
    n = 1
    for c, row in zip(CHAPTERS, rows):
        chunks = []
        for sentence in re.split(r'(?<=[.!?])\s+', c['narration'].strip()):
            words = sentence.split()
            part = []
            for word in words:
                if len(' '.join(part + [word])) > 83 and part:
                    chunks.append(' '.join(part))
                    part = []
                part.append(word)
            if part:
                chunks.append(' '.join(part))
        weights = [len(x.split()) + 0.35 * len(re.findall(r'[,;:.!?]', x)) for x in chunks]
        total_w = sum(weights)
        pos = row['voice_start']
        available = RECEIPTS[c['id']]['audio_duration']
        for chunk, weight in zip(chunks, weights):
            end = pos + available * weight / total_w
            lines = textwrap.wrap(chunk, width=43, break_long_words=False)
            captions.append(f'{n}\n{clock(pos, True)} --> {clock(end, True)}\n' + '\n'.join(lines) + '\n')
            n += 1
            pos = end
    (ROOT / 'captions.en.srt').write_text('\n'.join(captions), encoding='utf-8')
    (RELEASE / 'captions.en.srt').write_text('\n'.join(captions), encoding='utf-8')

    def escape(s: str) -> str:
        return s.replace('\\', '\\\\').replace('=', '\\=').replace(';', '\\;').replace('#', '\\#').replace('\n', ' ')

    metadata = [
        ';FFMETADATA1',
        'title=' + escape(SCRIPT['title']),
        'artist=Mark Noon',
        'comment=Computed mathematical graphics; illustrative AI and licensed stock footage disclosed on screen.',
    ]
    for row in rows:
        metadata += [
            '[CHAPTER]', 'TIMEBASE=1/1000',
            f'START={round(row["start"] * 1000)}',
            f'END={round(row["end"] * 1000)}',
            'title=' + escape(row['title']),
        ]
    (RELEASE / 'chapters.ffmetadata').write_text('\n'.join(metadata) + '\n', encoding='utf-8')
    save(RELEASE / 'timeline.json', {
        'trace_id': 'graph.riemann.video.rotation.production.captions',
        'duration': TOTAL, 'fps': FPS, 'chapters': rows, 'narration_delay_seconds': 0.5,
        'captions': 'Approximate sentence-weight timing, not word-aligned transcription.',
    })

    description = f'''Explore why rotation is central to inspecting the Riemann zeta function in 3D and the complex plane. Mark Noon directed this expanded second edition of the Graph2 visual exploration, building on "A New Perspective on the Riemann Hypothesis: Zeta in Color and 3D" (https://youtu.be/3QHGlRLvFTw).

1. 3D Axis Rotation & Zero Pivots: Plotting (Re zeta(s), t, Im zeta(s)) over sigma in [0,1], t in [1,101] and rotating horizontally by angle alpha shows Re(exp(-i alpha) zeta(s)). Single static angles suffer false centerline crossings (such as Gram point t = 17.8456 where Im zeta = 0 but Re zeta = +2.3402, or t = 20.6540 where Re zeta = 0). Only true zeros zeta(s) = 0 stay stationary pivots through all 360 degrees.
2. End-On Complex Winding: Sighting straight down height t reveals zeta(1/2 + it) = exp(-i theta(t)) Z(t) rotating across four quadrants and passing through the single origin (0,0) at all 29 critical-line zeros, while radial asinh(|zeta|) compression preserves phase angles within 1.5e-16 radians.
3. Local-Origin & Boundary Phase Turns: Walking small circles around input point c tracks zeta(s) - zeta(c): 1 turn around simple Zero #1 (1/1/1 at r = 0.08, 0.04, 0.01), 2 turns (720 degrees) around derivative saddles zeta'(c) = 0 (connecting to Speiser's 1934 criterion, with 0 turns around fixed output 0 because zeta(c) != 0), 2/2/1 when shifted +0.01 off-center, and 29 counterclockwise turns around [0,1] x [1,101].

Independent Python and Julia (SpecialFunctions.jl) checks verify the grid, derivatives, pivot invariance, and winding loops. These remain finite floating-point checks, not interval-certified ball enclosures or a local rebuild of the cited external proof.

CHAPTERS
''' + '\n'.join(clock(r['start']) + ' ' + r['title'] for r in rows) + '''

PROJECT & REPRODUCIBILITY
https://github.com/UserLevelUp/graph2
Edition 1 video: https://youtu.be/3QHGlRLvFTw
Video 2 source, rotation checks, Julia audit, captions & hashes: research/zeta-video-rotation/

SOURCES & PRIOR WORK
Alpoge announcement: https://alpo.ge/remark.pdf
Lean/Mathlib certification: https://leanprover-community.github.io/blog/posts/riemann-hypothesis/
Independent verification (MIT): https://math.mit.edu/~drew/grh/
Wegert, phase plots (2010): https://arxiv.org/abs/1007.2295
Stopple, zeta visualizations: https://web.math.ucsb.edu/~stopple/zeta.html
Arias-de-Reyna, X-Ray of Riemann zeta (2003): https://arxiv.org/abs/math/0309433
Levinson & Montgomery / Speiser criterion (1974): https://dlmf.nist.gov/25.10
NIST DLMF graphics & primes: https://dlmf.nist.gov/25.3  https://dlmf.nist.gov/25.16
Belovas & Sabaliauskas (2020): https://journals.sagepub.com/doi/10.15388/20-INFOR434
Montgomery & Vaughan, explicit formula: https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf

CREDITS & AI DISCLOSURE
Mark Noon: human direction and co-creation; independent researcher.
AI tools (Antigravity / Gemini, Codex, edge-tts en-US-AvaNeural, Runway) assisted implementation, numerical verification, writing, narration, and video production, coordinated with Recur warps and Eventness capsules. Scientific scenes come from recorded numerical data; illustrative scenes and licensed stock footage are labeled on screen.
'''
    stock_credits = '\n'.join(
        'Stock: ' + x['credit'] + '; asset ' + x.get('asset_id', 'recorded') + '; ' + x.get('license', 'licensed') + '. Raw stock is not redistributed.'
        for x in HISTORY_CLIPS if x['kind'] == 'licensed_stock'
    )
    description += ('\n' + stock_credits + '\n') if stock_credits else ''
    assert len(description) < 5000, f'Description too long: {len(description)}'
    (ROOT / 'publication-description.txt').write_text(description, encoding='utf-8')
    (RELEASE / 'youtube-description.txt').write_text(description, encoding='utf-8')
    save(ROOT / 'publication.json', {
        'trace_id': 'graph.riemann.video.rotation.production.publish',
        'title': SCRIPT['title'],
        'descriptionCharacters': len(description),
        'status': 'prepared_not_uploaded',
        'requested_visibility': 'public',
        'category': 'Education',
        'publication_ready': False,
        'edition_1_url': 'https://youtu.be/3QHGlRLvFTw',
        'video': str(FINAL),
        'thumbnail': str(RELEASE / 'thumbnail.png'),
        'captions': str(RELEASE / 'captions.en.srt'),
        'ai_generated_realistic_recreations': True,
        'publish_owner': 'root coordinator (YouTube Studio)',
    })
    print(f'Prepared metadata, captions, overlays and thumbnail; total duration {TOTAL:.3f}s ({len(description)} desc chars)', flush=True)


def parse_loudness(stderr: str) -> dict:
    values = re.findall(r'\{\s*"input_i".*?\}', stderr, re.S)
    if not values:
        raise ValueError('Missing loudnorm measurement')
    return json.loads(values[-1])


def normalize_audio():
    outdir = RELEASE / 'audio'
    outdir.mkdir(parents=True, exist_ok=True)
    stats = []
    for c in CHAPTERS:
        identifier = c['id']
        source = ROOT / 'audio' / f'{identifier}.mp3'
        out = outdir / f'{identifier}.wav'
        receipt = out.with_suffix('.json')
        duration = RECEIPTS[identifier]['video_duration']
        key = dict(source_sha256=sha(source), duration=duration, target_lufs=-16, true_peak_ceiling=-1.5, delay=0.5, sample_clock_version=2)
        if out.exists() and receipt.exists() and json.loads(receipt.read_text()).get('input') == key:
            stats.append(json.loads(receipt.read_text()))
            continue
        fmt = 'aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo'
        measured = run(['-i', source, '-vn', '-af', fmt + ',loudnorm=I=-16:TP=-1.8:LRA=11:print_format=json', '-f', 'null', '-'], f'{identifier}.loudness-pass1.log')
        m = parse_loudness(measured.stderr.decode(errors='replace'))
        af = (fmt + ',loudnorm=I=-16:TP=-1.8:LRA=11:measured_I=' + m['input_i'] + ':measured_TP=' + m['input_tp'] +
              ':measured_LRA=' + m['input_lra'] + ':measured_thresh=' + m['input_thresh'] + ':offset=' + m['target_offset'] +
              ':linear=true:print_format=json,aresample=48000,asetpts=N/SR/TB,adelay=500|500,apad,atrim=end_sample=' +
              str(round(duration * 48000)) + ',asetpts=N/SR/TB')
        result = run(['-i', source, '-vn', '-af', af, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out], f'{identifier}.loudness-pass2.log')
        with wave.open(str(out), 'rb') as check:
            assert check.getnframes() == round(duration * 48000), (identifier, check.getnframes(), duration)
        record = dict(
            id=identifier, input=key, measurement=m, normalization=parse_loudness(result.stderr.decode(errors='replace')),
            normalized_sha256=sha(out), codec='PCM s16le 48000 Hz stereo',
        )
        save(receipt, record)
        stats.append(record)
        print(f'Normalized {identifier}', flush=True)

    output = RELEASE / 'narration.wav'
    with wave.open(str(output), 'wb') as joined:
        joined.setparams((2, 2, 48000, 0, 'NONE', 'not compressed'))
        for c in CHAPTERS:
            with wave.open(str(outdir / (c['id'] + '.wav')), 'rb') as part:
                assert part.getparams()[:3] == (2, 2, 48000)
                assert part.getnframes() == round(RECEIPTS[c['id']]['video_duration'] * 48000)
                joined.writeframes(part.readframes(part.getnframes()))
    with wave.open(str(output), 'rb') as check:
        assert check.getnframes() == round(TOTAL * 48000), (check.getnframes(), TOTAL)
    save(RELEASE / 'audio-normalization.json', {'chapters': stats, 'continuous_narration_sha256': sha(output)})
    verify_audio_timing()


def verify_audio_timing():
    checks = []
    total = 0
    for chapter in CHAPTERS:
        identifier = chapter['id']
        with wave.open(str(RELEASE / 'audio' / f'{identifier}.wav'), 'rb') as audio:
            count = audio.getnframes()
            assert count == round(RECEIPTS[identifier]['video_duration'] * 48000), (identifier, count)
            assert not any(audio.readframes(24000)), identifier
            checks.append(dict(id=identifier, samples=count, initial_silent_samples=24000))
            total += count
    assert total == round(TOTAL * 48000)
    save(RELEASE / 'audio-timing.json', dict(
        trace_id='graph.riemann.video.rotation.production.audio',
        sample_rate=48000, total_samples=total, duration=total / 48000, chapters=checks, narration_delay_seconds=0.5,
    ))
    print(f'Audio timing passed: {total} samples; {total / 48000:.3f}s; all {len(CHAPTERS)} prefixes silent for 0.5s', flush=True)


def require_inputs():
    needed = [ROOT / 'renders' / f'{c["id"]}.mp4' for c in CHAPTERS] + [INTRO_CLIP, APP_IMAGE] + [clip_path(x) for x in HISTORY_CLIPS]
    missing = [str(x) for x in needed if not x.exists() or x.stat().st_size == 0]
    if missing:
        raise FileNotFoundError('Pending render inputs: ' + ', '.join(missing))
    validation = ROOT / 'renders' / 'validation.json'
    if not validation.exists():
        raise FileNotFoundError('Native full decode validation.json is not ready')
    value = json.loads(validation.read_text(encoding='utf-8'))
    assert {x['id'] for x in value['chapters']} == {c['id'] for c in CHAPTERS}
    for record in value['chapters']:
        assert record['fullDecode'] == 'passed'
        assert sha(ROOT / 'renders' / f'{record["id"]}.mp4') == record['sha256'], record['id']


def compose_visuals():
    outdir = RELEASE / 'visuals'
    outdir.mkdir(parents=True, exist_ok=True)
    intro = outdir / '01_overview.mp4'
    native = ROOT / 'renders' / '01_overview.mp4'
    intro_filter = (
        '[1:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=24,trim=duration=10,setpts=PTS-STARTPTS[art];'
        '[art][2:v]overlay=0:0:shortest=1[title];'
        '[0:v]trim=start=10,setpts=PTS-STARTPTS[native];'
        '[title][native]concat=n=2:v=1:a=0,format=yuv420p[v]'
    )
    run(['-i', native, '-i', INTRO_CLIP, '-loop', '1', '-i', OVERLAYS / 'intro-title.png',
         '-filter_complex_threads', '2', '-filter_complex', intro_filter, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'fast',
         '-crf', '19', '-threads', '4', '-r', '24', '-t', RECEIPTS['01_overview']['video_duration'],
         '-video_track_timescale', '12288', '-movflags', '+faststart', intro], 'overview-composite.log')

    history = outdir / '01b_history.mp4'
    args = ['-i', ROOT / 'renders' / '01b_history.mp4']
    for clip in HISTORY_CLIPS:
        args += ['-i', clip_path(clip)]
    for clip in HISTORY_CLIPS:
        args += ['-loop', '1', '-i', OVERLAYS / f'history-{clip["slot"]}-badge.png']
    filters = []
    prior = '0:v'
    for i, start in enumerate((0, 20, 40), 1):
        filters.append(f'[{i}:v]scale=1100:619:force_original_aspect_ratio=increase,crop=1100:619,setsar=1,fps=24,trim=duration=8,setpts=PTS-STARTPTS[clip{i}]')
        clip_name = f'clip{i}'
        filters.append(f'[{clip_name}][{i + 3}:v]overlay=0:0:shortest=1,setpts=PTS+{start}/TB[marked{i}]')
        filters.append(f'[{prior}][marked{i}]overlay=95:270:eof_action=pass:repeatlast=0:enable=\'between(t,{start},{start + 8 - 1 / 24})\'[stage{i}]')
        prior = f'stage{i}'
    filters.append('[stage3]format=yuv420p[v]')
    args += ['-filter_complex_threads', '2', '-filter_complex', ';'.join(filters), '-map', '[v]', '-an', '-c:v', 'libx264',
             '-preset', 'fast', '-crf', '19', '-threads', '4', '-r', '24', '-t', RECEIPTS['01b_history']['video_duration'],
             '-video_track_timescale', '12288', '-movflags', '+faststart', history]
    run(args, 'history-composite.log')

    screenshot = Image.open(APP_IMAGE).convert('RGB')
    screenshot.thumbnail((1100, 619), Image.Resampling.LANCZOS)
    panel = Image.new('RGB', (1100, 619), '#08111f')
    panel.paste(screenshot, ((1100 - screenshot.width) // 2, (619 - screenshot.height) // 2))
    ImageDraw.Draw(panel).rectangle((0, 0, 1099, 618), outline='#76cfcf', width=2)
    panel.save(OVERLAYS / 'embedded-app.png')
    run(['-i', ROOT / 'renders' / '10_outro.mp4', '-loop', '1', '-i', OVERLAYS / 'embedded-app.png',
         '-filter_complex_threads', '2', '-filter_complex', "[0:v][1:v]overlay=95:270:enable='lt(t,12)',format=yuv420p[v]",
         '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-threads', '4', '-r', '24',
         '-t', RECEIPTS['10_outro']['video_duration'], '-video_track_timescale', '12288', '-movflags', '+faststart',
         outdir / '10_outro.mp4'], 'outro-app-composite.log')

    listing = []
    for c in CHAPTERS:
        path = outdir / f'{c["id"]}.mp4' if c['id'] in ('01_overview', '01b_history', '10_outro') else ROOT / 'renders' / f'{c["id"]}.mp4'
        assert "'" not in str(path)
        listing.append("file '" + path.as_posix() + "'")
    (RELEASE / 'visuals.concat.txt').write_text('\n'.join(listing) + '\n', encoding='utf-8')
    run(['-f', 'concat', '-safe', '0', '-i', RELEASE / 'visuals.concat.txt', '-map', '0:v:0', '-an', '-c:v', 'copy',
         '-t', TOTAL, '-movflags', '+faststart', RELEASE / 'visuals.mp4'], 'visual-concat.log')


def mux():
    run(['-i', RELEASE / 'visuals.mp4', '-i', RELEASE / 'narration.wav', '-f', 'ffmetadata', '-i', RELEASE / 'chapters.ffmetadata',
         '-i', RELEASE / 'captions.en.srt', '-map', '0:v:0', '-map', '1:a:0', '-map', '3:0', '-map_metadata', '2', '-map_chapters', '2',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-c:s', 'mov_text',
         '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English (approximate timing)',
         '-t', TOTAL, '-movflags', '+faststart', FINAL], 'final-mux.log')
    print(f'Assembled {FINAL}', flush=True)


def assemble():
    require_inputs()
    normalize_audio()
    compose_visuals()
    mux()


def verify():
    verify_audio_timing()
    reader = imageio_ffmpeg.read_frames(str(FINAL), pix_fmt='rgb24')
    info = next(reader)
    reader.close()
    assert info['size'] == (1920, 1080) and abs(info['fps'] - 24) < 1e-6, info
    assert 600 <= info['duration'] <= 900 and abs(info['duration'] - TOTAL) < 0.15, info
    run(['-v', 'error', '-threads', '2', '-i', FINAL, '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], 'final-full-decode.log')
    peak = run(['-i', FINAL, '-vn', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], 'final-loudness.log')
    loudness = parse_loudness(peak.stderr.decode(errors='replace'))
    assert abs(float(loudness['input_i']) + 16) < 0.8, loudness
    assert float(loudness['input_tp']) <= -1.4, loudness

    rows = timeline()
    samples = [('art-intro', 2.0)]
    history = next(x for x in rows if x['id'] == '01b_history')
    samples += [('history-' + name, history['start'] + offset) for name, offset in zip(['paper', 'native', 'chalk', 'computer'], [3, 12, 23, 43])]
    samples += [(r['id'], r['start'] + r['duration'] * 0.5) for r in rows if r['id'] != '01b_history']
    samples.append(('outro-embedded-app', next(r['start'] for r in rows if r['id'] == '10_outro') + 5))
    samples.append(('outro-final', TOTAL - 3))

    qadir = RELEASE / 'qa'
    qadir.mkdir(parents=True, exist_ok=True)
    sheet = Image.new('RGB', (1920, math.ceil(len(samples) / 3) * 400), '#08111f')
    dr = ImageDraw.Draw(sheet)
    for i, (name, position) in enumerate(samples):
        dest = qadir / f'{name}.png'
        run(['-ss', position, '-i', FINAL, '-frames:v', '1', '-vf', 'scale=640:360', dest], f'qa-{name}.log')
        x = (i % 3) * 640
        y = (i // 3) * 400
        sheet.paste(Image.open(dest).convert('RGB'), (x, y))
        text(dr, (x + 12, y + 365), clock(position) + '  ' + name, 21)
    sheet.save(RELEASE / 'contact-sheet.png')

    metadata = run(['-i', FINAL, '-f', 'ffmetadata', '-'], 'final-metadata.log').stdout.decode('utf-8', errors='replace')
    assert metadata.count('[CHAPTER]') == len(CHAPTERS), metadata
    (RELEASE / 'verified.ffmetadata').write_text(metadata, encoding='utf-8')

    validation = dict(
        trace_id='graph.riemann.video.rotation.production.validation',
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        video=str(FINAL), video_sha256=sha(FINAL), bytes=FINAL.stat().st_size,
        duration=info['duration'], expected_duration=TOTAL, size=list(info['size']),
        fps=info['fps'], video_codec=info.get('codec'), full_video_audio_decode='passed',
        chapters=len(CHAPTERS), loudness=loudness,
        subtitle_timing='Approximate sentence weights; embedded mov_text and separate SRT.',
        audio_policy='Uniform local edge-tts voice (en-US-AvaNeural); all stock/AI clip source audio discarded.',
    )
    save(RELEASE / 'validation.json', validation)

    provenance = [
        ROOT / 'script.json', ROOT / 'assemble.py', ROOT / 'render.py', ROOT / 'synthesize_audio.py',
        ROOT / 'audio' / 'receipts.json', ROOT / 'renders' / 'validation.json',
        ROOT / 'math' / 'rotation-data.json', ROOT / 'math' / 'audit-notes.md',
        ROOT / 'math' / 'julia' / 'main.maths.riemann.video.rotation.julia.results.json',
        V1_ROOT / 'math' / 'scale-check.json',
        PROJECT / 'research' / 'zeta-surface' / 'surface-data.json',
        PROJECT / 'research' / 'zeta-surface' / 'output-data.json',
        INTRO_CLIP, APP_IMAGE, OVERLAYS / 'embedded-app.png',
        RELEASE / 'audio-timing.json', RELEASE / 'audio-normalization.json',
        ROOT / 'production-edits.json',
    ]
    provenance += [clip_path(x) for x in HISTORY_CLIPS]
    provenance += [ROOT / 'audio' / f'{c["id"]}.mp3' for c in CHAPTERS]
    provenance += [ROOT / 'renders' / f'{c["id"]}.mp4' for c in CHAPTERS]
    provenance += [FINAL, RELEASE / 'thumbnail.png', RELEASE / 'captions.en.srt', RELEASE / 'youtube-description.txt']

    manifest = dict(
        trace_id='graph.riemann.video.rotation.production.media',
        validation=validation,
        files=[dict(path=p.relative_to(PROJECT).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in provenance],
    )
    save(ROOT / 'media-manifest.json', manifest)

    publication = json.loads((ROOT / 'publication.json').read_text(encoding='utf-8'))
    publication.update(
        status='assembled_verified_not_uploaded',
        publication_ready=True,
        video_sha256=sha(FINAL),
        duration=info['duration'],
    )
    pub_src = V1_ROOT / 'publication-source.json'
    if pub_src.exists():
        source = json.loads(pub_src.read_text(encoding='utf-8-sig'))
        publication['public_source_verified'] = not source['source_repository']['isPrivate']
        publication['source_repository'] = source['source_repository']
    save(ROOT / 'publication.json', publication)
    print(json.dumps(validation, indent=2), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['prepare', 'audio', 'audio-check', 'assemble', 'verify', 'all'])
    a = p.parse_args()
    if a.action in ('prepare', 'all'):
        prepare()
    if a.action == 'audio':
        normalize_audio()
    if a.action == 'audio-check':
        verify_audio_timing()
    if a.action in ('assemble', 'all'):
        assemble()
    if a.action in ('verify', 'all'):
        verify()
