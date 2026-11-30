"""Generate credentials locally. Writes only ignored files, never prints secrets."""
import json
from pathlib import Path
import secrets

from shared.access import password_hash, token_hash


def main():
    directory = Path(__file__).resolve().parent/'.shared-secrets'
    directory.mkdir(mode=0o700, exist_ok=True)
    envfile = directory/'render-env.json'
    if envfile.exists():
        raise SystemExit('Credentials already exist. Refusing to replace them.')
    users = {}
    for name in ('amit','ben'):
        password, token = secrets.token_urlsafe(24), secrets.token_urlsafe(36)
        users[name] = {'password_hash':password_hash(password),'token_hash':token_hash(token)}
        file = directory/(name+'.json')
        with file.open('x') as f:
            file.chmod(0o600)
            json.dump({'username':name,'password':password,'token':token,'url':'SET_AFTER_DEPLOYMENT'},f,indent=2)
    with envfile.open('x') as f:
        envfile.chmod(0o600)
        json.dump({'HINTLAB_USERS':json.dumps(users,separators=(',',':')),
                   'HINTLAB_SESSION_SECRET':secrets.token_urlsafe(48)},f,indent=2)
    print('Created private credentials in .shared-secrets/. Do not commit or email these files.')
    print('Use render-env.json only in the new Render service; give ben.json to Ben over a private channel.')


if __name__ == '__main__':
    main()
