"""
Encryption module for password manager.
Provides encrypt()/decrypt() helpers and vault locking functionality.
"""
from __future__ import annotations

from typing import Optional
import secrets
import string

from pm_core.settings_store import ensure_schema, is_vault_initialized
from pm_core.vault_crypto import VaultCrypto

DB_PATH = "passwords.db"
_CRYPTO: Optional[VaultCrypto] = None

def lock_vault() -> None:
    """Clear the vault key from memory, locking the vault."""
    global _CRYPTO
    _CRYPTO = None

def is_locked() -> bool:
    """Return True if the vault is locked."""
    return _CRYPTO is None

def relock_and_unlock() -> None:
    """
    Lock vault and prompt to unlock again.
    Note: This function is deprecated and should be handled by the UI layer.
    """
    raise NotImplementedError("Relock/unlock should be handled by the UI layer")

def _to_bytes(token) -> bytes:
    if isinstance(token, bytes):
        return token
    if isinstance(token, memoryview):
        return bytes(token)
    if isinstance(token, str):
        return token.encode("utf-8")
    raise TypeError(f"Unsupported token type for decrypt(): {type(token)!r}")

def encrypt(plaintext: str) -> bytes:
    """Encrypt a plaintext string into a Fernet token (bytes) for SQLite storage."""
    if _CRYPTO is None:
        raise RuntimeError("Vault is locked. Unlock first.")
    return _CRYPTO.encrypt_text(plaintext)

def decrypt(token) -> str:
    """Decrypt a Fernet token (bytes/str/memoryview) back to plaintext string."""
    if _CRYPTO is None:
        raise RuntimeError("Vault is locked. Unlock first.")
    return _CRYPTO.decrypt_text(_to_bytes(token))

# ---- Password generator (keeps your old API name/signature) ----
def generate_secure_password(length: int = 12, include_numbers: bool = True, include_symbols: bool = True) -> str:
    """
    Generate a random password with optional numbers/symbols.
    Ensures at least one of each selected class is present when possible.
    """
    if length < 4:
        length = 4  # sane floor

    letters = string.ascii_letters
    digits = string.digits if include_numbers else ""
    symbols = string.punctuation if include_symbols else ""

    pool = letters + digits + symbols or letters

    # Guarantee inclusion for selected classes
    required = []
    if include_numbers:
        required.append(secrets.choice(string.digits))
    if include_symbols:
        required.append(secrets.choice(string.punctuation))
    required.append(secrets.choice(string.ascii_lowercase))
    required.append(secrets.choice(string.ascii_uppercase))

    # Fill the rest
    remaining = max(0, length - len(required))
    body = [secrets.choice(pool) for _ in range(remaining)]
    chars = required + body

    # Shuffle using secrets (not random)
    for i in range(len(chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]

    return "".join(chars[:length])
