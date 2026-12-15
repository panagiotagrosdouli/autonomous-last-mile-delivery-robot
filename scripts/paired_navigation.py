"""Fresh isolated simulations in counterbalanced order. Preserve failed trials."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
from training.provenance import sha256_file


def schedule(seeds):
    if not seeds or len(set(seeds)) != len(seeds) or not all(0 <= s < 2**31 for s in seeds):
        raise ValueError('Provide distinct nonnegative 31-bit seeds')
    modes = ['geometry', 'semantic']
    return [(s, m) for i,s in enumerate(seeds) for m in (modes if i%2==0 else modes[::-1])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulation-only', action='store_true', required=True)
    parser.add_argument('--seeds', type=int, nargs='+', default=[42,43,44])
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    jobs = schedule(args.seeds)
    args.out.mkdir(parents=True, exist_ok=False)
    rows = []
    for seed, mode in jobs:
        dest = args.out / f'{seed}-{mode}'
        dest.mkdir()
        script = 'navigation_check' if mode=='geometry' else 'semantic_navigation_check'
        env = dict(os.environ, HERMES_RGBD_PROFILE='standard', HERMES_SEED=str(seed), HERMES_RESULTS=str(dest.resolve()))
        with (dest/'process.log').open('w') as stream:
            child = subprocess.Popen(['bash', f'scripts/{script}.sh'],env=env,
                stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                code = child.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                code = 124
            finally:
                # Confine cleanup to this trial's process group.
                import time
                for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGKILL):
                    try:
                        os.killpg(child.pid,sig)
                    except ProcessLookupError:
                        break
                    time.sleep(2)
                child.wait()
        path = dest/'navigation_trial.json'
        report = json.loads(path.read_text()) if path.exists() else {}
        rows.append(dict(mode=mode, seed=seed, exit_code=code, goal_attempted=bool(report),
                         success=code==0 and report.get('success') is True and report.get('mode')==mode,
                         trial=report, world_sha256=sha256_file('ros2_ws/src/hermes_robot/worlds/urban.sdf')))
        (args.out/'trials.json').write_text(json.dumps(rows,indent=2,allow_nan=False))
    if not all(row['success'] for row in rows):
        raise SystemExit('Incomplete trials or navigation failures recorded')


if __name__ == '__main__':
    main()
