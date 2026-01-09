"""Tests for VaultCrypto and encryption/decryption of secrets."""

from pm_core.vault_crypto import VaultCrypto
from pm_core.kdf import derive_fernet_key
import secrets


def test_vault_crypto_encrypt_decrypt():
    """Test that VaultCrypto can round-trip encrypt/decrypt text."""
    salt = secrets.token_bytes(16)
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
    }
    key = derive_fernet_key("test-password", salt, params)
    vc = VaultCrypto(key)
    
    plaintext = "my-secret-password-123!"
    ciphertext = vc.encrypt_text(plaintext)
    assert isinstance(ciphertext, bytes)
    assert ciphertext != plaintext.encode()
    
    decrypted = vc.decrypt_text(ciphertext)
    assert decrypted == plaintext


def test_vault_crypto_json_roundtrip():
    """Test that VaultCrypto can encrypt/decrypt JSON objects."""
    salt = secrets.token_bytes(16)
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
    }
    key = derive_fernet_key("test-password", salt, params)
    vc = VaultCrypto(key)
    
    obj = {"password": "secret", "codes": ["ABC", "DEF"]}
    ciphertext = vc.encrypt_json(obj)
    assert isinstance(ciphertext, bytes)
    
    decrypted = vc.decrypt_json(ciphertext)
    assert decrypted == obj


def test_vault_crypto_different_keys_fail():
    """Test that decryption with wrong key fails."""
    salt = secrets.token_bytes(16)
    params = {
        "primary": "argon2id",
        "argon2_memory_kib": 32768,
        "argon2_time_cost": 2,
        "argon2_parallelism": 2,
    }
    
    key1 = derive_fernet_key("password-1", salt, params)
    key2 = derive_fernet_key("password-2", salt, params)
    
    vc1 = VaultCrypto(key1)
    vc2 = VaultCrypto(key2)
    
    ciphertext = vc1.encrypt_text("secret")
    
    # Decrypting with wrong key should fail
    try:
        vc2.decrypt_text(ciphertext)
        assert False, "Should have raised an exception"
    except Exception:
        pass  # Expected
