# 🔐 Password Manager

A simple yet secure **Password Manager** built with **Python** and **Tkinter**.  
Passwords and recovery codes are encrypted at rest using keys derived from a **master password** via **Argon2id KDF**, stored in a local **SQLite** database with per-vault salt and verification. The desktop UI is built with **Tkinter** + **ttkbootstrap** with a modern menubar and auto-lock on idle.

---

## ✨ Features

- ✅ **Master password–based encryption** (Fernet; Argon2id KDF with per-vault salt)
- ✅ **Vault unlock/lock flow** with auto-lock after 5 min of inactivity
- ✅ **Encrypted storage** of passwords & recovery codes
- ✅ **CRUD operations** (Create, Read, Update, Delete)
- ✅ **Search & filter** by title or username
- ✅ **Sortable columns** with row striping
- ✅ **Password strength meter** and show/hide toggle
- ✅ **Copy to clipboard** with auto-clear (20s default)
- ✅ **Encrypted export** (`.pmjson.enc`) with optional separate passphrase
- ✅ **Change master password** (re-encrypts all secrets with new salt)
- ✅ **Cross-platform fonts** (Windows prefers **Inter**, falls back gracefully)

> **Security:**
> - Master password is never stored; only a Argon2id-derived key + canary persists.
> - All secrets are BLOB-encrypted with the vault key.
> - Vault auto-locks on idle (5 minutes) or manual lock.
> - Forgotten master password = unrecoverable data (intentional).

---

## 🛠️ Installation

### Prerequisites

- **Python 3.10+**
- **pip** (or your package manager)

### Steps

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd Password-Manager
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies

- `cryptography` — Fernet encryption
- `ttkbootstrap` — Modern Tkinter widgets & themes
- `argon2-cffi` — Argon2id key derivation (included in requirements)

---

## ▶️ Running the Application

```bash
python main.py
```

**First run:**
- You'll be prompted to set a **master password**.
- This password is used to derive a Fernet key that encrypts all secrets.
- Keep it safe; it cannot be recovered if lost.

**Subsequent runs:**
- Enter your master password to unlock the vault.
- The vault will auto-lock after 5 minutes of inactivity.
- You can manually lock via **Security → Lock Vault**.

---

## 🎯 Usage Guide

### Menubar

#### File
- **Store New** (`Ctrl+N`)
  - Add a new password entry
  - Title, username, password, optional recovery codes
  - Includes a strength meter and show/hide toggle
  
- **Generate Password** (`Ctrl+G`)
  - Create strong passwords
  - Options: length, numbers, symbols, ambiguous-char avoidance
  
- **Export (Plaintext)** (`Ctrl+E`)
  - Exports to `Exported.json` (unencrypted)
  - ⚠️ Use only for temporary migration/backups; delete after use
  
- **Export (Encrypted)** (`Ctrl+Shift+E`)
  - Creates `.pmjson.enc` (recommended)
  - Protects with vault key or separate passphrase
  
- **Exit**
  - Closes the app and locks the vault

#### Security
- **Lock Vault**
  - Immediately lock and clear the vault key from memory
  - Re-unlock required for next access
  
- **Change Master Password**
  - Safely re-encrypt all secrets with a new master password
  - Old password required to verify vault access
  - New salt generated for the new key

### Table & Interaction

- **Search** field filters by title or username (live)
- **Column headers** are sortable (click to toggle ascending/descending)
- **Double-click** a row to view full details
- **Right-click** for context menu: View, Copy, Update, Delete

### Status Bar

- **Left:** Current status (e.g., "Ready", "X item(s)", "Vault locked (idle timeout)")
- **Right:** **Lock** button for quick manual locking

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Store New password |
| `Ctrl+G` | Generate Password |
| `Ctrl+E` | Export (Plaintext) |
| `Ctrl+Shift+E` | Export (Encrypted) |

---

## 🔒 Security Model

### Master Password & Key Derivation

1. **First run:** Master password is set and a **salt** is generated.
2. **Subsequent runs:** Master password is hashed via **Argon2id** (64 MiB memory, 3 iterations, 2 parallelism).
3. **Canary:** A test ciphertext ("canary-ok") is stored to verify the correct password on unlock.
4. **Key format:** Derived key is base64-url encoded for Fernet compatibility.

### At-Rest Encryption

- All passwords and recovery codes are stored as **BLOB** columns.
- Encryption is **Fernet** (symmetric, includes authentication & timestamp).
- No plaintext secrets touch disk; all DB rows are ciphertext.

### Session & Locking

- **Auto-lock:** 5 minutes of inactivity auto-locks the vault (key cleared from memory).
- **Manual lock:** "Lock Vault" menu action or status bar button.
- **Re-unlock:** Locked vault prompts for master password on next access.
- **Shutdown:** Key is cleared from memory on app exit.

### Password Rotation

- **Change Master Password** menu action allows safe re-encryption:
  1. Old password is verified via canary.
  2. New salt is generated.
  3. All secrets are decrypted (old key) and re-encrypted (new key).
  4. Canary and salt are updated.

> **Important:** If you forget the master password and have no encrypted export, the vault is permanently locked. Plan accordingly.

---

## 📂 Project Structure

```
Password-Manager/
├── main.py                       # Tkinter UI (menus, search, dialogs)
├── database.py                   # SQLite CRUD with vault-key encryption
├── encryption.py                 # Vault init/unlock/lock; glue
├── password_manager.py           # Compatibility shim (re-exports database.py)
│
├── pm_core/
│   ├── __init__.py
│   ├── kdf.py                    # Argon2id/scrypt key derivation
│   ├── vault_crypto.py           # Fernet encryption wrapper
│   ├── settings_store.py         # DB metadata, salt, canary, KDF params
│   ├── config.py                 # Configuration defaults (timeouts, KDF params)
│   ├── export_import.py          # Encrypted export/import
│   ├── rotation.py               # Master password rotation
│   ├── clipboard.py              # Auto-clear on clipboard copy
│   ├── session_lock.py           # Idle timeout & auto-lock
│   ├── logging_setup.py          # (Optional) Structured logging
│   └── ui/
│       └── dialogs.py            # Master password & unlock dialogs
│
├── tests/
│   ├── test_kdf.py               # KDF determinism & correctness
│   ├── test_settings_store.py    # Bootstrap & unlock flow
│   ├── test_vault_crypto.py      # Encrypt/decrypt round-trips
│   ├── test_database_crypto.py   # DB CRUD with encryption
│   ├── test_export_import.py     # Export/import round-trips
│   └── test_rotation.py          # Master password rotation
│
├── docs/
│   └── SECURITY.md               # Detailed security model & threat model
│
├── requirements.txt              # Python dependencies
├── .gitignore
├── LICENSE                       # MIT License
├── README.md                     # This file
└── CHANGELOG.md                  # Version history
```

---

## 🧪 Testing

Run tests to verify the security implementation:

```bash
pytest tests/
```

**Coverage:**
- ✅ KDF determinism and fallback (Argon2id → Scrypt)
- ✅ Vault bootstrap and unlock (correct & incorrect passwords)
- ✅ Encryption/decryption round-trips (text & JSON)
- ✅ Database CRUD with vault-key encryption
- ✅ Master password rotation (re-wrap all secrets)
- ✅ Export/import round-trips (encrypted & plaintext)

---

## ⚙️ Configuration

Defaults are in [pm_core/config.py](pm_core/config.py):

```python
SessionLock:
  idle_minutes: 5

KdfParams:
  primary: "argon2id"
  argon2_memory_kib: 65536       # 64 MiB
  argon2_time_cost: 3
  argon2_parallelism: 2
```

---

## 🚀 Future Enhancements (Phase 2+)

- [ ] **SQLCipher** for whole-database encryption
- [ ] **Breach detection** (HIBP integration with k-anonymity)
- [ ] **Backup & restore** utilities
- [ ] **Multi-user** vaults or family sharing
- [ ] **Web UI** (FastAPI + React frontend)
- [ ] **Cloud sync** (Google Drive, iCloud, etc.)

---

## 📜 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE).

---

## ⚠️ Disclaimer

This password manager is provided **as-is** without any warranty. While security best practices are followed, no software is 100% secure. For production use, consider having security audits performed.

**Never rely on a single password manager for critical accounts.** Maintain encrypted backups and have recovery procedures in place.
