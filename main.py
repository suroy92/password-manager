"""
Modern Password Manager with PySide6
Professional UI for secure password storage and management
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QLineEdit, QPushButton, QToolBar,
    QStatusBar, QMessageBox, QFileDialog, QDialog, QLabel, QFormLayout,
    QCheckBox, QSpinBox, QHeaderView, QMenu
)
from PySide6.QtCore import Qt, QTimer, Signal, Slot
from PySide6.QtGui import QAction, QIcon, QFont, QKeySequence

# Backend modules (keep existing logic)
from database import (
    create_tables, list_passwords, get_password_details,
    store_password, update_password, delete_password_entry,
    export_passwords, DB_FILE
)
from encryption import (
    generate_secure_password, lock_vault, is_locked
)
from pm_core.clipboard import copy_to_clipboard, clear_clipboard
from pm_core.export_import import export_encrypted
from pm_core.rotation import rotate_master_password
from pm_core.config import DEFAULTS
from pm_core.theme import get_theme, ThemeMode
from pm_core.ui.dialogs import (
    MasterPasswordDialog, UnlockDialog, RecoveryCodesDialog,
    PlainExportWarningDialog
)


class PasswordEntryDialog(QDialog):
    """Dialog for adding/updating password entries."""
    
    def __init__(self, parent=None, title="Add Password", entry_data=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        self.entry_data = entry_data or {}
        self.result = None
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        # Form
        form = QFormLayout()
        form.setSpacing(10)
        
        self.title_input = QLineEdit(self.entry_data.get('title', ''))
        self.title_input.setPlaceholderText("e.g., Gmail, GitHub, Netflix")
        form.addRow("Title:", self.title_input)
        
        self.username_input = QLineEdit(self.entry_data.get('username', ''))
        self.username_input.setPlaceholderText("Email or username")
        form.addRow("Username:", self.username_input)
        
        # Password row with show/generate buttons
        pw_layout = QHBoxLayout()
        self.password_input = QLineEdit(self.entry_data.get('password', ''))
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        pw_layout.addWidget(self.password_input, stretch=1)
        
        self.show_btn = QPushButton("👁")
        self.show_btn.setMaximumWidth(40)
        self.show_btn.clicked.connect(self._toggle_password_visibility)
        pw_layout.addWidget(self.show_btn)
        
        generate_btn = QPushButton("🎲 Generate")
        generate_btn.clicked.connect(self._generate_password)
        pw_layout.addWidget(generate_btn)
        
        form.addRow("Password:", pw_layout)
        
        self.recovery_input = QLineEdit(self.entry_data.get('recovery_codes', ''))
        self.recovery_input.setPlaceholderText("Optional recovery codes")
        form.addRow("Recovery Codes:", self.recovery_input)
        
        layout.addLayout(form)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._on_save)
        save_btn.setDefault(True)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        
    def _toggle_password_visibility(self):
        if self.password_input.echoMode() == QLineEdit.Password:
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.show_btn.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.show_btn.setText("👁")
            
    def _generate_password(self):
        dialog = PasswordGeneratorDialog(self)
        if dialog.exec():
            self.password_input.setText(dialog.generated_password)
            
    def _on_save(self):
        title = self.title_input.text().strip()
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not title or not username or not password:
            QMessageBox.warning(self, "Validation Error",
                              "Title, Username, and Password are required.")
            return
            
        self.result = {
            'title': title,
            'username': username,
            'password': password,
            'recovery_codes': self.recovery_input.text().strip() or None
        }
        self.accept()


class PasswordGeneratorDialog(QDialog):
    """Dialog for generating secure passwords."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🎲 Generate Password")
        self.setModal(True)
        self.generated_password = ""
        self._setup_ui()
        self._generate()  # Generate initial password
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Password display
        self.password_display = QLineEdit()
        self.password_display.setReadOnly(True)
        self.password_display.setStyleSheet(
            "font-family: 'Courier New', monospace; "
            "font-size: 14px; padding: 8px; "
            "background: #f5f5f5;"
        )
        layout.addWidget(self.password_display)
        
        # Options
        options_layout = QFormLayout()
        
        self.length_spin = QSpinBox()
        self.length_spin.setRange(8, 64)
        self.length_spin.setValue(16)
        self.length_spin.valueChanged.connect(self._generate)
        options_layout.addRow("Length:", self.length_spin)
        
        self.numbers_check = QCheckBox()
        self.numbers_check.setChecked(True)
        self.numbers_check.stateChanged.connect(self._generate)
        options_layout.addRow("Include Numbers:", self.numbers_check)
        
        self.symbols_check = QCheckBox()
        self.symbols_check.setChecked(True)
        self.symbols_check.stateChanged.connect(self._generate)
        options_layout.addRow("Include Symbols:", self.symbols_check)
        
        layout.addLayout(options_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        regenerate_btn = QPushButton("🔄 Regenerate")
        regenerate_btn.clicked.connect(self._generate)
        button_layout.addWidget(regenerate_btn)
        
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        use_btn = QPushButton("Use This Password")
        use_btn.clicked.connect(self.accept)
        use_btn.setDefault(True)
        button_layout.addWidget(use_btn)
        
        layout.addLayout(button_layout)
        
    def _generate(self):
        self.generated_password = generate_secure_password(
            length=self.length_spin.value(),
            include_numbers=self.numbers_check.isChecked(),
            include_symbols=self.symbols_check.isChecked()
        )
        self.password_display.setText(self.generated_password)


class PasswordViewDialog(QDialog):
    """Dialog for viewing password details."""
    
    def __init__(self, parent, entry_id):
        super().__init__(parent)
        self.setWindowTitle("🔍 Password Details")
        self.setModal(True)
        self.setMinimumWidth(450)
        self.entry_id = entry_id
        self._setup_ui()
        self._load_details()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        # Details form
        self.form = QFormLayout()
        self.form.setSpacing(10)
        
        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-size: 13px; font-weight: bold;")
        self.form.addRow("Title:", self.title_label)
        
        self.username_label = QLabel()
        self.username_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.form.addRow("Username:", self.username_label)
        
        # Password with copy button
        pw_layout = QHBoxLayout()
        self.password_label = QLabel()
        self.password_label.setStyleSheet(
            "font-family: 'Courier New', monospace; "
            "padding: 6px; background: #f5f5f5; border-radius: 4px;"
        )
        self.password_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        pw_layout.addWidget(self.password_label, stretch=1)
        
        copy_btn = QPushButton("📋 Copy")
        copy_btn.clicked.connect(self._copy_password)
        pw_layout.addWidget(copy_btn)
        
        self.form.addRow("Password:", pw_layout)
        
        self.recovery_label = QLabel()
        self.recovery_label.setWordWrap(True)
        self.recovery_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.form.addRow("Recovery Codes:", self.recovery_label)
        
        layout.addLayout(self.form)
        
        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        layout.addLayout(button_layout)
        
    def _load_details(self):
        details = get_password_details(self.entry_id)
        if details:
            self.title_label.setText(details['title'])
            self.username_label.setText(details['username'])
            self.password_label.setText(details['password'])
            self.recovery_label.setText(details.get('recovery_codes', 'N/A') or 'N/A')
            self._password = details['password']
            
    def _copy_password(self):
        copy_to_clipboard(self._password)
        QMessageBox.information(self, "Copied", "Password copied to clipboard!")


class PasswordManagerWindow(QMainWindow):
    """Modern PySide6 main window for password manager."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔐 Password Manager")
        self.setMinimumSize(900, 600)
        self.resize(1000, 650)
        
        # Initialize database
        create_tables()
        
        # Setup UI
        self._setup_ui()
        self._setup_toolbar()
        self._setup_menubar()
        self._setup_statusbar()
        
        # Load passwords
        self.refresh_passwords()
        
        # Auto-lock timer (idle detection would need additional implementation)
        self.idle_timer = QTimer()
        self.idle_timer.timeout.connect(self._check_idle_lock)
        self.idle_timer.start(60000)  # Check every minute
        
    def _setup_ui(self):
        """Setup the main UI layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 Search:")
        search_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by title or username...")
        self.search_input.textChanged.connect(self.refresh_passwords)
        search_layout.addWidget(self.search_input, stretch=1)
        
        layout.addLayout(search_layout)
        
        # Password table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Username"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 60)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._on_row_double_click)
        self.table.itemSelectionChanged.connect(self._update_action_states)
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)
        
        layout.addWidget(self.table)
        
        # Apply modern styling
        self.theme = get_theme()
        self.theme.apply_to_app(QApplication.instance())
        
    def _setup_toolbar(self):
        """Setup the toolbar with actions."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Add Password
        self.add_action = QAction("➕ Add Password", self)
        self.add_action.setShortcut(QKeySequence("Ctrl+N"))
        self.add_action.triggered.connect(self.add_password)
        toolbar.addAction(self.add_action)
        
        toolbar.addSeparator()
        
        # View
        self.view_action = QAction("👁 View", self)
        self.view_action.setEnabled(False)
        self.view_action.triggered.connect(self.view_password)
        toolbar.addAction(self.view_action)
        
        # Update
        self.update_action = QAction("✏ Edit", self)
        self.update_action.setEnabled(False)
        self.update_action.triggered.connect(self.update_password)
        toolbar.addAction(self.update_action)
        
        # Delete
        self.delete_action = QAction("🗑 Delete", self)
        self.delete_action.setEnabled(False)
        self.delete_action.triggered.connect(self.delete_password)
        toolbar.addAction(self.delete_action)
        
        toolbar.addSeparator()
        
        # Copy Password
        self.copy_action = QAction("📋 Copy Password", self)
        self.copy_action.setEnabled(False)
        self.copy_action.triggered.connect(self.copy_password)
        toolbar.addAction(self.copy_action)
        
        toolbar.addSeparator()
        
        # Generate Password
        generate_action = QAction("🎲 Generate", self)
        generate_action.setShortcut(QKeySequence("Ctrl+G"))
        generate_action.triggered.connect(self.generate_password)
        toolbar.addAction(generate_action)
        
    def _setup_menubar(self):
        """Setup the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        file_menu.addAction(self.add_action)
        file_menu.addAction("🎲 Generate Password", self.generate_password, "Ctrl+G")
        file_menu.addSeparator()
        
        file_menu.addAction("📤 Export (Plaintext)", self.export_plaintext, "Ctrl+E")
        file_menu.addAction("🔒 Export (Encrypted)", self.export_encrypted_file, "Ctrl+Shift+E")
        file_menu.addSeparator()
        
        file_menu.addAction("🚪 Exit", self.close, "Ctrl+Q")
        
        # Security menu
        security_menu = menubar.addMenu("&Security")
        security_menu.addAction("🔒 Lock Vault", self.lock_vault, "Ctrl+L")
        security_menu.addAction("🔑 Change Master Password", self.change_master_password)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        # Theme submenu
        theme_menu = view_menu.addMenu("🎨 Theme")
        
        self.light_theme_action = QAction("☀️ Light Mode", self, checkable=True)
        self.light_theme_action.triggered.connect(lambda: self.set_theme(ThemeMode.LIGHT))
        theme_menu.addAction(self.light_theme_action)
        
        self.dark_theme_action = QAction("🌙 Dark Mode", self, checkable=True)
        self.dark_theme_action.triggered.connect(lambda: self.set_theme(ThemeMode.DARK))
        theme_menu.addAction(self.dark_theme_action)
        
        self.system_theme_action = QAction("💻 Follow System", self, checkable=True)
        self.system_theme_action.triggered.connect(lambda: self.set_theme(ThemeMode.SYSTEM))
        theme_menu.addAction(self.system_theme_action)
        
        # Update checkmarks based on current theme
        self._update_theme_menu()
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        help_menu.addAction("ℹ About", self.show_about)
        
    def _setup_statusbar(self):
        """Setup the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def _refresh_theme(self):
        """Refresh theme styling."""
        self.theme.apply_to_app(QApplication.instance())
        # Force repaint
        self.update()
        
    def _update_theme_menu(self):
        """Update theme menu checkmarks."""
        current_mode = self.theme.get_theme_mode()
        self.light_theme_action.setChecked(current_mode == ThemeMode.LIGHT)
        self.dark_theme_action.setChecked(current_mode == ThemeMode.DARK)
        self.system_theme_action.setChecked(current_mode == ThemeMode.SYSTEM)
        
    @Slot()
    def set_theme(self, mode: ThemeMode):
        """Set theme mode and refresh UI."""
        self.theme.save_theme_mode(mode)
        self._refresh_theme()
        self._update_theme_menu()
        
        mode_name = {
            ThemeMode.LIGHT: "Light Mode",
            ThemeMode.DARK: "Dark Mode",
            ThemeMode.SYSTEM: "Follow System"
        }.get(mode, "Unknown")
        self.status_bar.showMessage(f"Theme changed to {mode_name}", 3000)
        
    def _update_action_states(self):
        """Enable/disable actions based on selection."""
        has_selection = len(self.table.selectedItems()) > 0
        self.view_action.setEnabled(has_selection)
        self.update_action.setEnabled(has_selection)
        self.delete_action.setEnabled(has_selection)
        self.copy_action.setEnabled(has_selection)
        
    def _show_context_menu(self, position):
        """Show context menu on right-click."""
        if not self.table.selectedItems():
            return
            
        menu = QMenu()
        menu.addAction(self.view_action)
        menu.addAction(self.copy_action)
        menu.addSeparator()
        menu.addAction(self.update_action)
        menu.addAction(self.delete_action)
        
        menu.exec(self.table.viewport().mapToGlobal(position))
        
    def _on_row_double_click(self):
        """Handle double-click on table row."""
        self.view_password()
        
    def _check_idle_lock(self):
        """Check if vault should be locked due to inactivity."""
        # Simplified - full implementation would track actual user activity
        pass
        
    @Slot()
    def refresh_passwords(self):
        """Refresh the password list from database."""
        search_term = self.search_input.text().strip().lower()
        
        try:
            passwords = list_passwords()
            
            # Client-side filtering
            if search_term:
                passwords = [
                    pwd for pwd in passwords 
                    if search_term in str(pwd[1]).lower() or search_term in str(pwd[2]).lower()
                ]
            
            self.table.setRowCount(len(passwords))
            
            for row, pwd in enumerate(passwords):
                self.table.setItem(row, 0, QTableWidgetItem(str(pwd[0])))
                self.table.setItem(row, 1, QTableWidgetItem(pwd[1]))
                self.table.setItem(row, 2, QTableWidgetItem(pwd[2]))
                
            self.status_bar.showMessage(f"Loaded {len(passwords)} password(s)")
            
        except RuntimeError as e:
            if "locked" in str(e).lower():
                QMessageBox.warning(self, "Vault Locked", 
                                   "Vault is locked. Please unlock to continue.")
                self.close()
        
    def _get_selected_id(self):
        """Get the ID of the selected row."""
        selected_rows = self.table.selectedItems()
        if selected_rows:
            return int(self.table.item(selected_rows[0].row(), 0).text())
        return None
        
    @Slot()
    def add_password(self):
        """Add a new password entry."""
        dialog = PasswordEntryDialog(self, title="Add New Password")
        if dialog.exec() and dialog.result:
            data = dialog.result
            store_password(data['title'], data['username'], 
                         data['password'], data['recovery_codes'])
            self.refresh_passwords()
            self.status_bar.showMessage("Password added successfully")
            
    @Slot()
    def view_password(self):
        """View password details."""
        entry_id = self._get_selected_id()
        if entry_id:
            dialog = PasswordViewDialog(self, entry_id)
            dialog.exec()
            
    @Slot()
    def update_password(self):
        """Update existing password entry."""
        entry_id = self._get_selected_id()
        if not entry_id:
            return
            
        details = get_password_details(entry_id)
        if details:
            dialog = PasswordEntryDialog(self, title="Update Password", 
                                        entry_data=details)
            if dialog.exec() and dialog.result:
                data = dialog.result
                update_password(entry_id, data['title'], data['username'],
                              data['password'], data['recovery_codes'])
                self.refresh_passwords()
                self.status_bar.showMessage("Password updated successfully")
                
    @Slot()
    def delete_password(self):
        """Delete password entry."""
        entry_id = self._get_selected_id()
        if not entry_id:
            return
            
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this password?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            delete_password_entry(entry_id)
            self.refresh_passwords()
            self.status_bar.showMessage("Password deleted")
            
    @Slot()
    def copy_password(self):
        """Copy password to clipboard."""
        entry_id = self._get_selected_id()
        if entry_id:
            details = get_password_details(entry_id)
            if details:
                copy_to_clipboard(details['password'])
                self.status_bar.showMessage("Password copied to clipboard", 3000)
                
    @Slot()
    def generate_password(self):
        """Generate a new password."""
        dialog = PasswordGeneratorDialog(self)
        if dialog.exec():
            copy_to_clipboard(dialog.generated_password)
            QMessageBox.information(
                self, "Password Generated",
                f"Generated password copied to clipboard:\n\n{dialog.generated_password}"
            )
            
    @Slot()
    def export_plaintext(self):
        """Export passwords as plaintext JSON."""
        warning_dialog = PlainExportWarningDialog(self)
        if not warning_dialog.exec() or not warning_dialog.ok:
            return
            
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Passwords", "", "JSON Files (*.json)"
        )
        
        if filename:
            export_passwords(filename)
            QMessageBox.information(self, "Export Complete",
                                  f"Passwords exported to:\n{filename}")
            
    @Slot()
    def export_encrypted_file(self):
        """Export passwords as encrypted file."""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Encrypted", "", "Encrypted Files (*.enc)"
        )
        
        if filename:
            export_encrypted(filename)
            QMessageBox.information(self, "Export Complete",
                                  f"Encrypted export saved to:\n{filename}")
            
    @Slot()
    def lock_vault(self):
        """Lock the vault."""
        reply = QMessageBox.question(
            self, "Lock Vault",
            "Are you sure you want to lock the vault?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            lock_vault()
            QMessageBox.information(self, "Locked", "Vault has been locked")
            self.close()
            
    @Slot()
    def change_master_password(self):
        """Change the master password."""
        reply = QMessageBox.question(
            self, "Change Master Password",
            "This will rotate all stored passwords with a new master password. Continue?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            dialog = MasterPasswordDialog(self, title="New Master Password")
            if dialog.exec() and dialog.result:
                try:
                    rotate_master_password(dialog.result)
                    QMessageBox.information(self, "Success",
                                          "Master password changed successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error",
                                       f"Failed to change password: {str(e)}")
                    
    @Slot()
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self, "About Password Manager",
            "<h3>🔐 Password Manager</h3>"
            "<p>Secure password storage with modern UI</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>AES-256 encryption</li>"
            "<li>Argon2id key derivation</li>"
            "<li>Secure clipboard management</li>"
            "<li>Password generation</li>"
            "<li>Encrypted export/import</li>"
            "</ul>"
            "<p><small>Built with PySide6</small></p>"
        )


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Password Manager")
    
    # Set modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Initialize vault (prompt for master password)
    try:
        # Create a temporary widget for initialization dialogs
        temp_widget = QWidget()
        initialize_vault(temp_widget)
    except SystemExit:
        return
    except Exception as e:
        QMessageBox.critical(None, "Initialization Error", str(e))
        return
    
    # Create and show main window
    window = PasswordManagerWindow()
    window.show()
    
    sys.exit(app.exec())


def initialize_vault(parent):
    """Initialize vault with UI dialogs."""
    from pm_core.settings_store import is_vault_initialized, bootstrap_first_run, unlock_vault
    from pm_core.config import DEFAULTS
    from encryption import DB_PATH, ensure_schema
    import secrets
    
    ensure_schema(DB_PATH)
    
    if not is_vault_initialized(DB_PATH):
        # First run - setup master password
        dialog = MasterPasswordDialog(parent, title="Setup Master Password")
        if not dialog.exec() or not dialog.result:
            raise SystemExit("Master password setup cancelled")
            
        pw = dialog.result
        params = {
            "primary": "argon2id",
            "argon2_memory_kib": DEFAULTS.kdf.argon2_memory_kib,
            "argon2_time_cost": DEFAULTS.kdf.argon2_time_cost,
            "argon2_parallelism": DEFAULTS.kdf.argon2_parallelism,
            "salt_bytes": DEFAULTS.kdf.salt_bytes,
            "scrypt_N": DEFAULTS.kdf.scrypt_N,
            "scrypt_r": DEFAULTS.kdf.scrypt_r,
            "scrypt_p": DEFAULTS.kdf.scrypt_p,
        }
        crypto = bootstrap_first_run(DB_PATH, pw, params)
        
        # Show recovery codes
        codes = [secrets.token_hex(8).upper() for _ in range(6)]
        codes_dialog = RecoveryCodesDialog(parent, codes)
        codes_dialog.exec()
        
    else:
        # Vault exists - unlock
        dialog = UnlockDialog(parent)
        if not dialog.exec() or not dialog.result:
            raise SystemExit("Unlock cancelled")
            
        pw = dialog.result
        try:
            crypto = unlock_vault(DB_PATH, pw)
        except PermissionError:
            QMessageBox.critical(parent, "Unlock Failed", "Incorrect password")
            raise SystemExit("Incorrect password")
        except Exception as e:
            QMessageBox.critical(parent, "Error", f"Unlock failed: {str(e)}")
            raise
    
    # Set the global crypto object
    import encryption
    encryption._CRYPTO = crypto


if __name__ == "__main__":
    main()
