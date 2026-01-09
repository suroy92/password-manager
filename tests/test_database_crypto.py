"""Tests for database.py CRUD operations with vault-key encryption."""

import sqlite3
import tempfile
from pathlib import Path

from pm_core.settings_store import ensure_schema, bootstrap_first_run
from pm_core.kdf import derive_fernet_key
import sys
import os

# Mock encryption module for testing
class MockCrypto:
    def __init__(self, key):
        from pm_core.vault_crypto import VaultCrypto
        self.vc = VaultCrypto(key)
    
    def encrypt(self, text):
        return self.vc.encrypt_text(text)
    
    def decrypt(self, token):
        return self.vc.decrypt_text(token)


def test_database_store_and_retrieve_encrypted(tmp_path):
    """Test that passwords and recovery codes are stored encrypted and retrieved decrypted."""
    db_path = tmp_path / "test.db"
    master_password = "TestMaster123!"
    
    # Bootstrap vault
    ensure_schema(str(db_path))
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
        "salt_bytes": 16,
    }
    crypto = bootstrap_first_run(str(db_path), master_password, params)
    
    # Mock the encryption module
    import database
    original_encrypt = database.encrypt
    original_decrypt = database.decrypt
    
    database.encrypt = crypto.encrypt_text
    database.decrypt = crypto.decrypt_text
    
    try:
        # Create table
        # Ensure database module uses the test database path
        database.DB_FILE = str(db_path)
        database.create_tables()
        
        # Store a password
        database.store_password(
            title="GitHub",
            username="user@example.com",
            password="my-secret-token-xyz",
            recovery_codes="CODE1,CODE2,CODE3"
        )
        
        # Verify the DB stores encrypted blobs
        conn = sqlite3.connect(str(db_path))
        cur = conn.execute("SELECT password, recovery_codes FROM passwords LIMIT 1")
        row = cur.fetchone()
        conn.close()
        
        stored_pw, stored_codes = row
        assert stored_pw != b"my-secret-token-xyz"  # Should be encrypted
        assert stored_codes != b"CODE1,CODE2,CODE3"
        
        # Retrieve and verify decryption
        details = database.get_password_details(1)
        assert details["password"] == "my-secret-token-xyz"
        assert details["recovery_codes"] == "CODE1,CODE2,CODE3"
        assert details["title"] == "GitHub"
        assert details["username"] == "user@example.com"
    finally:
        database.encrypt = original_encrypt
        database.decrypt = original_decrypt


def test_database_unlock_wrong_password(tmp_path):
    """Test that unlock with wrong password fails."""
    db_path = tmp_path / "test.db"
    
    ensure_schema(str(db_path))
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
        "salt_bytes": 16,
    }
    bootstrap_first_run(str(db_path), "CorrectPassword123", params)
    
    # Try to unlock with wrong password
    from pm_core.settings_store import unlock_vault
    try:
        unlock_vault(str(db_path), "WrongPassword")
        assert False, "Should have raised PermissionError"
    except PermissionError:
        pass  # Expected
