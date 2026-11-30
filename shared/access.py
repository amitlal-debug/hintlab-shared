"""Credentials and signed browser sessions. Plaintext secrets never enter Git."""
import base64
import hashlib
import hmac
import json
import re
import secrets
import time

USER = re.compile(r'^[A-Za-z0-9_-]{1,40}$')


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 600_000).hex()
    return f'{salt}${digest}'


def check_password(password, encoded):
    return hmac.compare_digest(password_hash(password, encoded.split('$')[0]), encoded)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Access:
    def __init__(self, users, secret):
        if len(secret) < 32 or not users:
            raise ValueError('Configure a session secret (32+ characters) and at least one user')
        for name, settings in users.items():
            if not USER.fullmatch(name) or not settings.get('password_hash') or len(settings.get('token_hash', '')) != 64:
                raise ValueError('Invalid shared user configuration')
        self.users, self.secret = users, secret.encode()

    def session(self, user):
        data = {'user':user, 'expires':int(time.time()) + 8*3600,
                'stamp':token_hash(self.users[user]['password_hash'])}
        body = base64.urlsafe_b64encode(json.dumps(data, separators=(',', ':')).encode()).decode()
        return body + '.' + hmac.new(self.secret, body.encode(), 'sha256').hexdigest()

    def identify(self, cookie):
        try:
            body, signature = cookie.split('.')
            if not hmac.compare_digest(hmac.new(self.secret, body.encode(), 'sha256').hexdigest(), signature):
                return None
            data = json.loads(base64.urlsafe_b64decode(body))
            user = data['user']
            if user in self.users and data['expires'] > time.time() and data['stamp'] == token_hash(self.users[user]['password_hash']):
                return user
        except (ValueError, KeyError, TypeError):
            pass
        return None

    def bearer(self, user, token):
        encoded = self.users.get(user, {}).get('token_hash', '0'*64)
        return user if hmac.compare_digest(token_hash(token), encoded) and user in self.users else None
