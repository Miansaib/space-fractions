"""PIN hashing and verification (ASR-2 security).

The admin PIN is never stored in plain text: only a salted hash is kept. A
per-hash random salt is generated with :func:`os.urandom` and PKBDF2-HMAC-SHA256
is used to derive the key, which is stored as ``salt$key`` hex.
"""

from __future__ import annotations

import hashlib
import hmac
import os

_ITERATIONS = 100_000
DEFAULT_PIN = "1234"


def _derive(pin: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt, _ITERATIONS)


def hash_pin(pin: str, salt: bytes = None) -> str:
    """Return a salted hash string for ``pin`` (plaintext never stored)."""
    if salt is None:
        salt = os.urandom(16)
    key = _derive(pin, salt)
    return f"{salt.hex()}${key.hex()}"


def verify_pin(pin: str, stored_hash: str) -> bool:
    """Constant-time verify of ``pin`` against a stored salted hash."""
    try:
        salt_hex, key_hex = stored_hash.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(key_hex)
    except (ValueError, TypeError):
        return False
    actual = _derive(pin, salt)
    return hmac.compare_digest(actual, expected)
