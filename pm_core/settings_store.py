import json
import os
import sqlite3
import secrets
from typing import Optional, Dict

from .kdf import derive_fernet_key
from .vault_crypto import VaultCrypto

SETTINGS_TABLE_SQL = """CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value BLOB NOT NULL
);
"""

MIGRATIONS_TABLE_SQL = """CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY
);
"""

_DB_LOCK_FILE = None

def _lock_database(db_path: str) -> None:
    """Acquire exclusive lock on database file to prevent concurrent access."""
    global _DB_LOCK_FILE
    lock_path = f"{db_path}.lock"
    try:
        # Use 'x' mode to fail if lock file exists (atomic operation)
        _DB_LOCK_FILE = open(lock_path, "w")
        # Attempt to acquire lock (platform-specific, best-effort on Windows)
        if hasattr(_DB_LOCK_FILE, 'lockfile'):  # Unix
            import fcntl
            fcntl.flock(_DB_LOCK_FILE.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (IOError, OSError, BlockingIOError) as e:
        raise RuntimeError(f"Database is locked by another process: {e}")

def _unlock_database() -> None:
    """Release database lock on shutdown."""
    global _DB_LOCK_FILE
    if _DB_LOCK_FILE:
        try:
            _DB_LOCK_FILE.close()
        except Exception:
            pass
        _DB_LOCK_FILE = None

def _connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, isolation_level=None, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn

def ensure_schema(db_path: str) -> None:
    _lock_database(db_path)  # Acquire lock to prevent concurrent access
    conn = _connect(db_path)
    with conn:
        conn.execute(SETTINGS_TABLE_SQL)
        conn.execute(MIGRATIONS_TABLE_SQL)
        cur = conn.execute("SELECT COUNT(*) FROM schema_migrations")
        if cur.fetchone()[0] == 0:
            conn.execute("INSERT INTO schema_migrations(version) VALUES (1)")
    conn.close()

def get_setting(conn: sqlite3.Connection, key: str) -> Optional[bytes]:
    cur = conn.execute("SELECT value FROM settings WHERE key=?", (key,))
    row = cur.fetchone()
    return row[0] if row else None

def set_setting(conn: sqlite3.Connection, key: str, value: bytes) -> None:
    conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (key, value))

def bootstrap_first_run(db_path: str, master_password: str, kdf_params: Dict) -> VaultCrypto:
    ensure_schema(db_path)
    conn = _connect(db_path)
    with conn:
        if get_setting(conn, "kdf_params"):
            raise RuntimeError("Vault already initialized")
        salt = secrets.token_bytes(int(kdf_params.get("salt_bytes", 16)))
        fernet_key = derive_fernet_key(master_password, salt, kdf_params)
        set_setting(conn, "salt", salt)
        set_setting(conn, "kdf_params", json.dumps(kdf_params).encode("utf-8"))
        crypto = VaultCrypto(fernet_key)
        canary = crypto.encrypt_text("canary-ok")
        set_setting(conn, "canary", canary)
    conn.close()
    return crypto

def is_vault_initialized(db_path: str) -> bool:
    """Check if the vault has been initialized (has salt, kdf_params, and canary)."""
    if not os.path.exists(db_path):
        return False
    conn = _connect(db_path)
    try:
        salt = get_setting(conn, "salt")
        kdf_params_b = get_setting(conn, "kdf_params")
        canary = get_setting(conn, "canary")
        return bool(salt and kdf_params_b and canary)
    finally:
        conn.close()

def unlock_vault(db_path: str, master_password: str) -> VaultCrypto:
    conn = _connect(db_path)
    try:
        salt = get_setting(conn, "salt")
        kdf_params_b = get_setting(conn, "kdf_params")
        canary = get_setting(conn, "canary")
        if not (salt and kdf_params_b and canary):
            raise RuntimeError("Vault not initialized")
        kdf_params = json.loads(kdf_params_b.decode("utf-8"))
        fernet_key = derive_fernet_key(master_password, salt, kdf_params)
        crypto = VaultCrypto(fernet_key)
        try:
            txt = crypto.decrypt_text(canary)
        except Exception:
            # Normalize any decrypt failure (e.g., InvalidToken) to PermissionError
            raise PermissionError("Invalid master password")
        if txt != "canary-ok":
            raise PermissionError("Invalid master password")
        return crypto
    finally:
        conn.close()

def change_master_password(db_path: str, old_password: str, new_password: str) -> None:
    conn = _connect(db_path)
    try:
        salt = get_setting(conn, "salt")
        kdf_params_b = get_setting(conn, "kdf_params")
        canary = get_setting(conn, "canary")
        if not (salt and kdf_params_b and canary):
            raise RuntimeError("Vault not initialized")
        kdf_params = json.loads(kdf_params_b.decode("utf-8"))
        old_key = derive_fernet_key(old_password, salt, kdf_params)
        old_crypto = VaultCrypto(old_key)
        try:
            if old_crypto.decrypt_text(canary) != "canary-ok":
                raise PermissionError("Invalid current master password")
        except Exception:
            raise PermissionError("Invalid current master password")

        new_salt = os.urandom(int(kdf_params.get("salt_bytes", 16)))
        new_key = derive_fernet_key(new_password, new_salt, kdf_params)
        new_crypto = VaultCrypto(new_key)
        with conn:
            set_setting(conn, "salt", new_salt)
            set_setting(conn, "canary", new_crypto.encrypt_text("canary-ok"))
    finally:
        conn.close()
