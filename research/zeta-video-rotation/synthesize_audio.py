"""Synthesize uniform local narration for Video 2 and record exact 24-fps frame durations.

defines: graph.riemann.video.rotation.production.audio.synth
publish: graph.riemann.video.rotation.production.audio
consumer: graph.riemann.video.rotation.production.script
"""
from __future__ import annotations
import argparse, asyncio, datetime, hashlib, json, math, subprocess, wave
from pathlib import Path
import edge_tts
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure_duration_seconds(mp3_path: Path, tmp_wav: Path) -> float:
    res = subprocess.run(
        [FFMPEG, '-hide_banner', '-nostdin', '-y', '-i', str(mp3_path), '-vn', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(tmp_wav)],
        capture_output=True, creationflags=FLAGS, timeout=120
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors='replace'))
    with wave.open(str(tmp_wav), 'rb') as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
    tmp_wav.unlink(missing_ok=True)
    return frames / float(rate)


async def synth_all(voice: str, rate: str, force: bool) -> None:
    script = json.loads((ROOT / 'script.json').read_text(encoding='utf-8'))
    audio_dir = ROOT / 'audio'
    audio_dir.mkdir(parents=True, exist_ok=True)
    existing_path = audio_dir / 'receipts.json'
    existing = {}
    if existing_path.exists() and not force:
        for item in json.loads(existing_path.read_text(encoding='utf-8')):
            existing[item['id']] = item

    receipts = []
    for ch in script['chapters']:
        cid = ch['id']
        text = ch['narration'].strip()
        text_sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
        mp3_path = audio_dir / f'{cid}.mp3'
        prev = existing.get(cid)
        if (not force) and prev and mp3_path.exists() and prev.get('narration_sha256') == text_sha and prev.get('voice') == voice and prev.get('rate') == rate:
            receipts.append(prev)
            print(f'Reused {cid}: audio={prev["audio_duration"]:.3f}s video={prev["video_duration"]:.3f}s', flush=True)
            continue
        comm = edge_tts.Communicate(text, voice=voice, rate=rate)
        await comm.save(str(mp3_path))
        dur = measure_duration_seconds(mp3_path, audio_dir / f'_{cid}.tmp.wav')
        min_video = 50.0 if cid == '01b_history' else 0.0
        frames_24 = max(math.ceil(min_video * 24), math.ceil((dur + 2.0) * 24))
        video_dur = frames_24 / 24.0
        rec = {
            'id': cid,
            'voice': voice,
            'rate': rate,
            'provider': 'edge-tts-local',
            'narration_sha256': text_sha,
            'mp3_sha256': sha(mp3_path),
            'audio_duration': round(dur, 6),
            'video_frames_24fps': frames_24,
            'video_duration': video_dur,
            'generated_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        receipts.append(rec)
        print(f'Synthesized {cid}: audio={dur:.2f}s -> video={video_dur:.3f}s ({frames_24} frames)', flush=True)

    existing_path.write_text(json.dumps(receipts, indent=2), encoding='utf-8')
    total = sum(r['video_duration'] for r in receipts)
    print(f'Total Video 2 runtime: {total:.3f}s ({total/60:.2f} min) across {len(receipts)} chapters', flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', default='en-US-AvaNeural')
    ap.add_argument('--rate', default='-4%')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    asyncio.run(synth_all(args.voice, args.rate, args.force))


if __name__ == '__main__':
    main()
