# Security Model & Threat Analysis

## Overview

This document outlines the **security properties**, **threat model**, and **design assumptions** for the Password Manager application.

---

## Cryptographic Primitives

### Key Derivation

- **Algorithm:** Argon2id (Argon2 variant, memory-hard, GPU-resistant)
- **Parameters:** 64 MiB memory, 3 time cost, 2 parallelism
- **Fallback:** Scrypt (N=16384, r=8, p=1) if Argon2 unavailable
- **Salt:** 16 random bytes, per-vault, stored in metadata
- **Output:** 32 bytes, base64-url encoded to 44-byte Fernet key

### Encryption

- **Algorithm:** Fernet (symmetric, authenticated encryption)
- **Composition:** AES-128-CBC + HMAC-SHA256 + timestamp
- **Properties:** Provides confidentiality, integrity, and freshness
- **Key source:** Master password → Argon2id KDF → Fernet key

### Password Verification

- **Canary approach:** A test value ("canary-ok") is encrypted and stored
- **On unlock:** Derived key is tested by decrypting the canary
- **Success:** Canary decrypts correctly → password verified
- **Failure:** Canary decryption fails → incorrect password (PermissionError)

---

## Threat Model

### In Scope (Addressed)

1. **Unauthorized access to vault file (passwords.db)**
   - ✅ All secrets are encrypted with vault key
   - ✅ Without master password, ciphertext is useless
   - ✅ No plaintext secrets in DB

2. **Memory disclosure (privileged attacker, cold boot, etc.)**
   - ✅ Master password is NOT stored in memory
   - ✅ Only derived key stored (cleared on lock/exit)
   - ✅ Session lock clears key after 5 minutes idle

3. **Brute-force attacks on master password**
   - ✅ Argon2id is memory-hard (64 MiB), resists GPU/ASIC attacks
   - ✅ 3 time-cost iterations (~50ms per attempt on modern CPU)
   - ✅ Per-vault salt prevents rainbow table attacks

4. **Clipboard leaks**
   - ✅ Copied passwords auto-clear after 20 seconds
   - ✅ Clipboard is external; we clear our copy to limit exposure

5. **Application crash or forced shutdown**
   - ✅ Key is cleared on exit (graceful shutdown handler)
   - ✅ Vault remains encrypted if process is killed (key not recoverable)

### Out of Scope (Not Addressed)

1. **Keyloggers / spyware**
   - ❌ If an attacker monitors keystrokes, they capture the master password
   - **Mitigation:** Use a trusted, isolated machine

2. **Master password weak or reused**
   - ❌ We cannot enforce password strength; the UI suggests strong passwords
   - **Mitigation:** User must choose a strong master password

3. **Weak passwords in the vault**
   - ❌ We cannot enforce; the UI provides a strength meter as guidance
   - **Mitigation:** Users should be educated on password strength

4. **UI framework vulnerabilities (Tkinter, ttkbootstrap)**
   - ❌ Out of scope; depends on upstream security patches
   - **Mitigation:** Keep dependencies updated

5. **Supply chain attacks**
   - ❌ We assume `cryptography`, `argon2-cffi`, `ttkbootstrap` are safe
   - **Mitigation:** Use verified, widely-audited libraries; monitor security advisories

6. **Network attacks (not applicable)**
   - ❌ This is a local-only application; no network I/O by default
   - **Note:** Encrypted export can be transmitted, but that's user responsibility

7. **Physical access (whole-disk encryption not part of PM)**
   - ❌ If attacker has physical access + live machine, they may bypass the lock
   - **Mitigation:** Use whole-disk encryption (BitLocker, FileVault, LUKS) at the OS level

---

## Security Guarantees

### If You Follow Best Practices

- ✅ Encrypted passwords are safe from casual filesystem inspection
- ✅ Forgetting the master password = unrecoverable vault (by design)
- ✅ Rotating master password re-encrypts all secrets safely
- ✅ Exported encrypted backups are portable and secure (if passphrase is strong)
- ✅ Auto-lock prevents shoulder surfing / unattended access
- ✅ No plaintext secrets are ever written to disk

### What We DO NOT Guarantee

- ❌ Protection against malware on the same machine
- ❌ Protection against memory attacks if app is running
- ❌ Protection if the master password is weak or exposed
- ❌ Protection against OS-level vulnerabilities or privilege escalation
- ❌ 100% recovery of destroyed sensitive data (we don't guarantee secure erasure)

---

## Design Decisions

### Why Fernet (not raw AES)?

- **Authenticated encryption:** Includes HMAC-SHA256 for integrity
- **Timestamp:** Detects replayed ciphertexts (optional use)
- **Standard library integration:** `cryptography` is widely audited
- **Simplicity:** No room for accidental misuse of low-level primitives

### Why Argon2id (not PBKDF2)?

- **Memory-hard:** Resists GPU/ASIC-accelerated attacks
- **Variance tolerance:** 2 parallelism avoids over-tuning for specific hardware
- **Modern standard:** Winner of Password Hashing Competition (2015)
- **Fallback:** Scrypt available if Argon2 library unavailable

### Why per-vault salt?

- **Uniqueness:** Each vault has a different salt
- **Rainbow tables:** Attackers cannot precompute hashes across multiple vaults
- **Key separation:** If one vault is compromised, others use different keys

### Why a canary?

- **Simple verification:** Decrypt "canary-ok" to test the key
- **Timing-safe:** Fernet's HMAC is constant-time; no timing leaks
- **No plaintext:** Canary is ciphertext, not plaintext hash

### Why auto-lock on idle?

- **Defense-in-depth:** Even if app crashes or is left unattended, key is cleared
- **Configurable timeout:** 5 minutes by default; can be extended/disabled in config
- **User agency:** Manual lock is always available

---

## Testing & Verification

### Unit Tests

- [tests/test_kdf.py](../tests/test_kdf.py) — KDF determinism, key derivation
- [tests/test_vault_crypto.py](../tests/test_vault_crypto.py) — Encrypt/decrypt round-trips
- [tests/test_database_crypto.py](../tests/test_database_crypto.py) — DB CRUD with encryption
- [tests/test_rotation.py](../tests/test_rotation.py) — Master password rotation

### Phase 1.1 Hardening (Complete)

- ✅ Master password now requires 3+ character classes (uppercase, lowercase, digit, symbol)
- ✅ Show/hide toggle for unlock dialog
- ✅ Sanitized error messages (no implementation details leaked)
- ✅ Clipboard auto-clear tracked and executed on app shutdown
- ✅ SessionLock detects window minimize and locks immediately
- ✅ Database lock prevents concurrent process access
- ✅ Atomic export file writes (no partial files on interrupt)
- ✅ Recovery codes generated and displayed on first setup
- ✅ Scrypt fallback memory increased to parity with Argon2id

### Recommended External Audits

For production deployment, consider:

1. **Cryptographic code review**
2. **Dependency audit**
3. **Penetration testing**

---

## References

- [Fernet Spec](https://github.com/fernet/spec)
- [Argon2 Paper](https://github.com/P-H-C/phc-winner-argon2)
- [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

**Last Updated:** January 8, 2026
