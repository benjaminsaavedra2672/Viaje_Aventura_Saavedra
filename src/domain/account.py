from dataclasses import dataclass
import hashlib
import hmac
import secrets

@dataclass(frozen=True)
class Account:
    id: int
    name: str
    role: str


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000)
    return salt + ':' + digest.hex()


def verify_password(password, stored):
    try:
        salt, digest = stored.split(':')
        actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000)
        return hmac.compare_digest(actual.hex(), digest)
    except (ValueError, TypeError):
        return False
