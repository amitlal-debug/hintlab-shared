"""Run the unchanged model pipeline locally and synchronize in the background."""
import argparse
from pathlib import Path
import subprocess
import sys
import threading

from experiment_runner import DEFAULT_DB, DEMO_DB
from sync_results import CONFIG, client_from_config


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--db',type=Path)
    parser.add_argument('--demo',action='store_true')
    parser.add_argument('--owner')
    parser.add_argument('--sync-config',type=Path,default=CONFIG)
    args, _ = parser.parse_known_args()
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        return subprocess.call([sys.executable,str(Path(__file__).with_name('experiment_runner.py')),'--help'])
    try:
        client = client_from_config(args.sync_config)
    except (OSError,ValueError,KeyError):
        print('Configure synchronization first: python sync_results.py --configure',file=sys.stderr)
        return 2
    forwarded = sys.argv[1:]
    if '--sync-config' in forwarded:
        index = forwarded.index('--sync-config')
        forwarded = forwarded[:index] + forwarded[index+2:]
    forwarded = [a for a in forwarded if not a.startswith('--sync-config=')]
    if not args.owner:
        forwarded += ['--owner',client.username]
    path = (args.db or (DEMO_DB if args.demo else DEFAULT_DB)).resolve()
    stop = threading.Event()
    failures = []
    def sync():
        if not path.exists():
            return
        try:
            count = client.sync(path)
            if count:
                print(f'[shared] Synchronized {count} prediction records.',flush=True)
            failures.clear()
        except Exception as exc:
            failures.append(type(exc).__name__)
            print('[shared] Connection unavailable; local results are safe. Will retry.',flush=True)
    def watch():
        while not stop.wait(15):
            sync()
    watcher = threading.Thread(target=watch,daemon=True)
    watcher.start()
    try:
        result = subprocess.call([sys.executable,str(Path(__file__).with_name('experiment_runner.py')),*forwarded])
    except KeyboardInterrupt:
        result = 130
    finally:
        stop.set()
        watcher.join()
    sync()
    if failures:
        print('[shared] Upload pending. Later run: python sync_results.py --db "'+str(path)+'"',flush=True)
    return result


if __name__ == '__main__':
    raise SystemExit(main())
