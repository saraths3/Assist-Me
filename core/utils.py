import hashlib
import secrets


def generate_token():
    """
    Create a new random API token and its SHA3-512 hash.
    Returns `(raw_token, token_hash, prefix)`.
    """
    raw_token = f"ast_{secrets.token_urlsafe(48)}"
    token_hash = hashlib.sha3_512(raw_token.encode()).hexdigest()
    prefix = raw_token[:10]
    return raw_token, token_hash, prefix


def hash_token(raw_token: str) -> str:
    """Hash an incoming raw API token for database lookup."""
    return hashlib.sha3_512(raw_token.encode()).hexdigest()
