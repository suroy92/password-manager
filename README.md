# 🔐 Password Manager

A modern, secure **Password Manager** built with **Python** and **PySide6**.  
Features a beautiful UI with custom brand colors, light/dark/system theme support, and military-grade encryption using **Argon2id KDF** with **Fernet** encryption. All passwords are stored locally in an encrypted **SQLite** database.

---

## ✨ Features

### 🎨 Modern UI
- ✅ **Professional PySide6 interface** with custom brand colors
- ✅ **Theme switching**: Light Mode, Dark Mode, or Follow System
- ✅ **Responsive layout** with modern styling and animations
- ✅ **Intuitive toolbar** with icons and keyboard shortcuts
- ✅ **Context menus** for quick actions
- ✅ **Status bar** with real-time feedback

### 🔒 Security
- ✅ **Master password-based encryption** (Fernet with Argon2id KDF)
- ✅ **Per-vault salt** and verification canary
- ✅ **256-bit AES encryption** for all stored passwords
- ✅ **Secure clipboard** management with auto-clear
- ✅ **Master password rotation** (re-encrypts all secrets)
- ✅ **Encrypted export/import** with optional separate passphrase

### 📋 Password Management
- ✅ **CRUD operations** (Create, Read, Update, Delete)
- ✅ **Live search & filter** by title or username
- ✅ **Password generator** with customizable options
- ✅ **Recovery codes** storage for 2FA backup
- ✅ **Password visibility toggle** in all dialogs
- ✅ **Double-click** to view details
- ✅ **Sortable table** columns

> **Security First:**
> - Master password is never stored—only derived keys
> - All secrets are encrypted at rest
> - Forgotten master password = unrecoverable (by design)
> - No telemetry, no cloud—100% local and private

---

## 🛠️ Installation

### Prerequisites

- **Python 3.10+**
- **pip** package manager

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

- `PySide6` — Modern Qt6 framework for Python
- `cryptography` — Fernet encryption and primitives
- `argon2-cffi` — Argon2id key derivation

---

## ▶️ Running the Application

```bash
python main.py
```

**First run:**
- Set your **master password** (12+ characters, 3+ character types)
- Save the displayed **recovery codes** in a secure location
- Your vault is now ready to use

**Subsequent runs:**
- Enter your master password to unlock
- The app remembers your theme preference
- All your passwords are securely accessible

---

## 🎯 Usage Guide

### Main Window

#### Toolbar Actions
- **➕ Add Password** (`Ctrl+N`) — Store a new password entry
- **👁 View** — View full password details (copy password)
- **✏ Edit** — Update an existing entry
- **🗑 Delete** — Remove a password entry
- **📋 Copy Password** — Copy password to clipboard (auto-clears)
- **🎲 Generate** (`Ctrl+G`) — Generate a strong password

#### Search Bar
- Type in the search field to filter by title or username
- Results update live as you type

#### Password Table
- **Double-click** any row to view full details
- **Right-click** for context menu (View, Copy, Edit, Delete)
- **Click headers** to sort by ID, Title, or Username

### Menu Bar

#### File Menu
- **Add Password** (`Ctrl+N`) — New password entry
- **Generate Password** (`Ctrl+G`) — Password generator
- **Export (Plaintext)** (`Ctrl+E`) — Export to JSON (⚠️ dangerous)
- **Export (Encrypted)** (`Ctrl+Shift+E`) — Secure encrypted export
- **Exit** (`Ctrl+Q`) — Close application

#### Security Menu
- **Lock Vault** (`Ctrl+L`) — Lock and clear vault key from memory
- **Change Master Password** — Rotate master password safely

#### View Menu
- **Theme** — Switch between Light, Dark, or System themes
  - ☀️ **Light Mode** — Bright, clean interface
  - 🌙 **Dark Mode** — Eye-friendly dark theme
  - 💻 **Follow System** — Auto-match OS theme

#### Help Menu
- **About** — Application information and features

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Add new password |
| `Ctrl+G` | Generate password |
| `Ctrl+E` | Export plaintext |
| `Ctrl+Shift+E` | Export encrypted |
| `Ctrl+L` | Lock vault |
| `Ctrl+Q` | Exit application |

---

## 🔒 Security Model

### Master Password & Key Derivation

1. **First Run:**
   - Master password is set (12+ chars, mixed types required)
   - Random salt (32 bytes) is generated
   - Argon2id derives encryption key (64 MiB memory, 3 iterations)

2. **Subsequent Runs:**
   - Master password is verified via encrypted canary
   - Same salt + password = same encryption key
   - Key exists only in memory during session

3. **Key Properties:**
   - **Algorithm:** Argon2id (memory-hard, side-channel resistant)
   - **Memory:** 64 MiB (prevents GPU cracking)
   - **Iterations:** 3 time cost
   - **Output:** 32-byte key for Fernet encryption

### Encryption at Rest

- **Algorithm:** Fernet (AES-128-CBC + HMAC-SHA256)
- **Authentication:** Every ciphertext includes HMAC
- **Timestamp:** Built-in for expiration (not used currently)
- **Storage:** All passwords stored as BLOBs in SQLite

### Session Management

- **In-memory only:** Encryption key never touches disk
- **Manual lock:** Clear key from memory anytime
- **Auto-lock:** Planned for future (idle timeout)
- **On exit:** Key is automatically cleared

### Password Rotation

**Change Master Password** safely re-encrypts everything:
1. Verify old password via canary
2. Generate new salt
3. Decrypt all secrets with old key
4. Re-encrypt with new key
5. Update canary and salt

> **Critical:** Lost master password = lost vault. Keep encrypted backups!

---

## 📂 Project Structure

```
Password-Manager/
├── main.py                       # PySide6 UI application
├── database.py                   # SQLite CRUD with encryption
├── encryption.py                 # Vault key management
│
├── pm_core/
│   ├── __init__.py
│   ├── kdf.py                    # Argon2id key derivation
│   ├── vault_crypto.py           # Fernet encryption wrapper
│   ├── settings_store.py         # Vault metadata (salt, canary, KDF params)
│   ├── config.py                 # Configuration defaults
│   ├── theme.py                  # Theme management (light/dark/system)
│   ├── clipboard.py              # Secure clipboard operations
│   ├── export_import.py          # Encrypted export/import
│   ├── rotation.py               # Master password rotation
│   └── ui/
│       └── dialogs.py            # Modern PySide6 dialogs
│
├── tests/
│   ├── test_kdf.py               # KDF tests
│   ├── test_vault_crypto.py      # Encryption tests
│   ├── test_database_crypto.py   # Database tests
│   ├── test_export_import.py     # Export/import tests
│   └── test_rotation.py          # Rotation tests
│
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── LICENSE                       # MIT License
├── CHANGELOG.md                  # Version history
└── SECURITY.md                   # Security documentation
```

---

## 🧪 Testing

Run the test suite to verify security implementation:

```bash
pytest tests/
```

**Test Coverage:**
- ✅ Key derivation determinism and correctness
- ✅ Vault initialization and unlock flows
- ✅ Encryption/decryption round-trips
- ✅ Database CRUD with encrypted storage
- ✅ Master password rotation
- ✅ Export/import functionality

---

## ⚙️ Configuration

Default settings in [pm_core/config.py](pm_core/config.py):

```python
KdfParams:
  primary: "argon2id"
  argon2_memory_kib: 65536       # 64 MiB
  argon2_time_cost: 3            # iterations
  argon2_parallelism: 2          # threads
  salt_bytes: 32
```

Theme preferences are saved automatically and persist across sessions.

---

## 🎨 Customization

### Brand Colors

The application uses custom brand colors defined in `pm_core/theme.py`:

**Dark Theme:**
- Background: `#0f131a`
- Primary: `#ff6b4a`
- Accent: `#3bc9db`

**Light Theme:**
- Background: `#fdfdfd`
- Primary: `#e94e2b`
- Accent: `#0099b8`

You can customize these colors by editing the theme configuration.

---

## 🚀 Future Enhancements

- [ ] **Auto-lock** on idle timeout
- [ ] **Password strength analysis** with visual meter
- [ ] **Breach detection** (Have I Been Pwned integration)
- [ ] **Categories/tags** for organizing passwords
- [ ] **Password history** tracking
- [ ] **Secure notes** storage
- [ ] **Two-factor authentication** storage
- [ ] **Cloud backup** integration (optional)
- [ ] **Browser extension** companion

---

## 📜 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE).

---

## ⚠️ Disclaimer

This password manager is provided **as-is** without warranty. While following security best practices with industry-standard encryption (Argon2id + Fernet), no software is 100% secure.

**Recommended practices:**
- Keep encrypted backups of your vault
- Store recovery codes in a separate secure location
- Use a strong, unique master password
- Never share your master password
- Consider professional security audits for critical use

**Remember:** A forgotten master password cannot be recovered. This is intentional for security—there is no "back door."
