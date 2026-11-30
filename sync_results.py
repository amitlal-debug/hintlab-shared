"""Configure a local runner once; sync saved results without running models."""
import argparse
import getpass
import json
from pathlib import Path
import time

from experiment_runner import DEFAULT_DB
from shared.sync import Client

CONFIG = Path(__file__).resolve().parent/'.hintlab/client.json'


def client_from_config(path=CONFIG):
    settings = json.loads(Path(path).read_text())
    return Client(settings['url'],settings['username'],settings['token'],allow_local=settings.get('allow_local',False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--configure',action='store_true')
    parser.add_argument('--url')
    parser.add_argument('--username')
    parser.add_argument('--db',type=Path,default=DEFAULT_DB)
    parser.add_argument('--experiment')
    parser.add_argument('--watch',action='store_true')
    parser.add_argument('--force',action='store_true',help='Resend all local chunks, e.g. after restoring an older server backup')
    parser.add_argument('--config',type=Path,default=CONFIG)
    args = parser.parse_args()
    if args.configure:
        url = args.url or input('Portal HTTPS URL: ').strip()
        username = args.username or input('Your username: ').strip()
        token = getpass.getpass('Runner token (hidden): ').strip()
        client = Client(url,username,token)
        info = client.call('/api/me')
        if info['username'] != username:
            raise SystemExit('Server returned a different identity; no configuration saved')
        args.config.parent.mkdir(parents=True,exist_ok=True)
        args.config.write_text(json.dumps({'url':url,'username':username,'token':token}))
        args.config.chmod(0o600)
        print('Configured. Token saved only in ignored local .hintlab/client.json.')
        return
    client = client_from_config(args.config)
    while True:
        try:
            count = client.sync(args.db,args.experiment,force=args.force)
            print(f'Synchronized {count} new/updated prediction records.',flush=True)
        except Exception as exc:
            print(f'Sync failed ({type(exc).__name__}). Local results are preserved; retry when connected.',flush=True)
            if not args.watch:
                raise SystemExit(1)
        if not args.watch:
            break
        args.force = False
        time.sleep(15)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped synchronization. Local results remain saved.')
