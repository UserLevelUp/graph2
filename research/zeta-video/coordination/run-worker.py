"""Bounded, read-only Gemini reviews through the installed Antigravity host."""
from pathlib import Path
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import time
import uuid

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parents[2]
HOST = Path('C:/ProgramData/chocolatey/bin/agy.exe')
MODELS = {'carbon': 'gemini-4-carbon-medium', 'hydrogen': 'gemini-4-hydrogen-medium'}

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('worker', choices=MODELS)
    parser.add_argument('--prompt', type=Path)
    args = parser.parse_args()
    prompt_path = args.prompt or BASE / (args.worker + '-prompt.txt')
    prompt = prompt_path.read_text(encoding='utf-8-sig')
    run_id = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    run_dir = BASE / args.worker / run_id
    run_dir.mkdir(parents=True)
    trace = 'graph.riemann.video.' + ('math.carbon' if args.worker == 'carbon' else 'animation.hydrogen')
    command = [str(HOST), '--model', MODELS[args.worker], '--effort', 'medium', '--sandbox',
               '--disable-slash-commands', '--print-timeout', '170s', '--print', prompt]
    metadata = dict(worker=args.worker, model=MODELS[args.worker], host=str(HOST),
                    run_id=run_id, trace_id=trace, prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                    cwd=str(run_dir), argv=command[:-1] + ['<prompt in assignment.txt>'])
    (run_dir / 'assignment.txt').write_text(prompt, encoding='utf-8')
    (run_dir / 'invocation.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    (BASE / args.worker / 'latest.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    def publish(state, **extra):
        record = dict(metadata, at=now(), state=state, **extra)
        (run_dir / 'status.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        with (run_dir / 'events.jsonl').open('a', encoding='utf-8') as out:
            out.write(json.dumps(record) + '\n')
        event = BASE / 'eventness' / (trace + '.' + run_id + '.current.md')
        event.write_text('publish: ' + trace + '\nartifact.refs = ["' +
                         (run_dir / 'status.json').relative_to(PROJECT).as_posix() + '"]\n\n' +
                         'State: ' + state + '. UTC: ' + record['at'] + '\n', encoding='utf-8')
        print(json.dumps({k: record[k] for k in ['trace_id', 'run_id', 'at', 'state']} | extra), flush=True)
    publish('launching')
    watch = Path.home() / '.cargo/bin/recur-watch.exe'
    try:
        drained = subprocess.run([str(watch), 'topic', 'drain', 'graph.riemann.video.reviews',
                                  '--id', args.worker, '--max-events', '20', '--confirm',
                                  '-d', str(PROJECT), '--json'], capture_output=True,
                                 text=True, encoding='utf-8', timeout=20)
        (run_dir / 'received-traces.json').write_text(drained.stdout, encoding='utf-8')
        (run_dir / 'watch-stderr.txt').write_text(drained.stderr, encoding='utf-8')
        if drained.returncode != 0:
            publish('notification_failed', exit_code=drained.returncode)
            return 2
    except (OSError, subprocess.TimeoutExpired) as error:
        publish('notification_failed', error=str(error))
        return 2
    started = time.monotonic()
    with (run_dir / 'review.md').open('w', encoding='utf-8') as stdout, (run_dir / 'stderr.txt').open('w', encoding='utf-8') as stderr:
        proc = subprocess.Popen(command, cwd=run_dir, stdout=stdout, stderr=stderr)
        publish('running', pid=proc.pid)
        checkpoint = False
        while proc.poll() is None:
            elapsed = time.monotonic() - started
            if elapsed >= 180 and not checkpoint:
                publish('checkpoint', pid=proc.pid, elapsed_seconds=round(elapsed, 2), note='Host is still running; no content claim made.')
                checkpoint = True
            if elapsed >= 205:
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True, timeout=15)
                proc.wait(timeout=15)
                publish('timed_out', elapsed_seconds=round(elapsed, 2), exit_code=proc.returncode)
                return 2
            time.sleep(1)
    body = (run_dir / 'review.md').read_text(encoding='utf-8', errors='replace')
    state = 'review_returned' if proc.returncode == 0 and 'VERDICT:' in body else 'review_incomplete'
    publish(state, exit_code=proc.returncode, elapsed_seconds=round(time.monotonic() - started, 2),
            report=(run_dir / 'review.md').relative_to(PROJECT).as_posix(),
            note='A returned report still requires coordinator review; it is not acceptance.')
    return 0 if state == 'review_returned' else 1

if __name__ == '__main__':
    raise SystemExit(main())
