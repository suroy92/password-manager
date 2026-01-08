"""Tests for password rotation (key re-derivation with new salt)."""

import sqlite3
import tempfile
from pathlib import Path

from pm_core.settings_store import ensure_schema, bootstrap_first_run, unlock_vault
from pm_core.rotation import rotate_master_password


def test_rotate_master_password(tmp_path):
    """Test that rotating master password re-encrypts all rows with new salt."""
    db_path = tmp_path / "test.db"
    old_password = "OldPassword123!"
    new_password = "NewPassword456!"
    
    # Bootstrap vault
    ensure_schema(str(db_path))
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
        "salt_bytes": 16,
    }
    old_crypto = bootstrap_first_run(str(db_path), old_password, params)
    
    # Insert test data with old key
    conn = sqlite3.connect(str(db_path))
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY,
                title TEXT,
                username TEXT,
                password BLOB,
                recovery_codes BLOB,
                created_at TEXT
            )
        """)
        pw_token = old_crypto.encrypt_text("secret-password")
        code_token = old_crypto.encrypt_text("CODE123,CODE456")
        conn.execute(
            "INSERT INTO passwords (title, username, password, recovery_codes, created_at) VALUES (?,?,?,?,?)",
            ("GitHub", "user@example.com", pw_token, code_token, "2026-01-08T12:00:00Z")
        )
    conn.close()
    
    # Rotate to new password
    count = rotate_master_password(
        str(db_path),
        old_password,
        new_password,
        table_name="passwords",
        encrypted_fields=("password", "recovery_codes"),
        id_column="id"
    )
    
    assert count == 1
    
    # Verify we can unlock with new password and decrypt
    new_crypto = unlock_vault(str(db_path), new_password)
    conn = sqlite3.connect(str(db_path))
    cur = conn.execute("SELECT password, recovery_codes FROM passwords WHERE id=1")
    row = cur.fetchone()
    conn.close()
    
    pw_decrypted = new_crypto.decrypt_text(row[0])
    code_decrypted = new_crypto.decrypt_text(row[1])
    
    assert pw_decrypted == "secret-password"
    assert code_decrypted == "CODE123,CODE456"
    
    # Verify old password no longer works
    try:
        unlock_vault(str(db_path), old_password)
        assert False, "Old password should not work"
    except PermissionError:
        pass  # Expected
