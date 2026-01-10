"""
Modern Password Manager Main Window - Three Panel Design
Replicates professional vault-style UI with sidebar, list, and detail panels.
"""
import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMessageBox, QFileDialog, QStatusBar
)
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QFont, QIcon, QAction
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtGui import QPixmap, QPainter

# Backend modules
from database import (
    create_tables, list_passwords, get_password_details,
    store_password, update_password, delete_password_entry,
    list_credit_cards, list_notes, get_favorites, toggle_favorite,
    list_categories
)
from encryption import lock_vault
from pm_core.clipboard import copy_to_clipboard
from pm_core.export_import import export_encrypted
from pm_core.rotation import rotate_master_password
from pm_core.theme import get_theme, ThemeMode
from pm_core.ui.three_panel_layout import ThreePanelLayout
from pm_core.ui.dialogs import (
    MasterPasswordDialog, UnlockDialog, RecoveryCodesDialog,
    PlainExportWarningDialog
)


class ModernPasswordManagerWindow(QMainWindow):
    """Modern three-panel password manager window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vault - Password Manager")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 800)
        
        # Set window icon from SVG
        icon_path = os.path.join(os.path.dirname(__file__), "icon.svg")
        if os.path.exists(icon_path):
            # Convert SVG to QIcon
            renderer = QSvgRenderer(icon_path)
            pixmap = QPixmap(256, 256)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            self.setWindowIcon(QIcon(pixmap))
        
        # Initialize database
        create_tables()
        
        # Current view state
        self.current_view = "logins"  # logins, cards, notes, favorites
        self.current_category = None
        self.selected_item_id = None
        
        # Setup UI
        self._setup_ui()
        self._setup_menubar()
        self._setup_statusbar()
        
        # Load initial data
        self.load_items()
        
        # Auto-lock timer
        self.idle_timer = QTimer()
        self.idle_timer.timeout.connect(self._check_idle_lock)
        self.idle_timer.start(60000)
        
    def _setup_ui(self):
        """Setup the main UI layout."""
        # Create three-panel layout
        self.three_panel = ThreePanelLayout()
        self.setCentralWidget(self.three_panel)
        
        # Connect signals
        self.three_panel.sidebar.navigation_changed.connect(self._on_navigation_changed)
        self.three_panel.sidebar.category_clicked.connect(self._on_category_clicked)
        self.three_panel.item_list_panel.item_selected.connect(self._on_item_selected)
        self.three_panel.item_list_panel.search_input.textChanged.connect(self._on_search_changed)
        self.three_panel.detail_panel.edit_clicked.connect(self._on_edit_item)
        self.three_panel.detail_panel.favorite_clicked.connect(self._on_toggle_favorite)
        
        # Set default active navigation
        self.three_panel.sidebar.set_active_navigation("logins")
        
        # Apply theme
        self.theme = get_theme()
        self.theme.apply_to_app(QApplication.instance())
        
    def _setup_menubar(self):
        """Setup the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        file_menu.addAction("➕ New Login", self._add_new_login, "Ctrl+N")
        file_menu.addAction("➕ New Card", self._add_new_card)
        file_menu.addAction("➕ New Note", self._add_new_note)
        file_menu.addSeparator()
        
        file_menu.addAction("📤 Export (Plaintext)", self.export_plaintext, "Ctrl+E")
        file_menu.addAction("🔒 Export (Encrypted)", self.export_encrypted_file, "Ctrl+Shift+E")
        file_menu.addSeparator()
        
        file_menu.addAction("🚪 Exit", self.close, "Ctrl+Q")
        
        # Security menu
        security_menu = menubar.addMenu("&Security")
        security_menu.addAction("🔒 Lock Vault", self.lock_vault_action, "Ctrl+L")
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
        
        self._update_theme_menu()
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        help_menu.addAction("ℹ About", self.show_about)
        
    def _setup_statusbar(self):
        """Setup the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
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
        self.theme.apply_to_app(QApplication.instance())
        self._update_theme_menu()
        
        mode_name = {
            ThemeMode.LIGHT: "Light Mode",
            ThemeMode.DARK: "Dark Mode",
            ThemeMode.SYSTEM: "Follow System"
        }.get(mode, "Unknown")
        self.status_bar.showMessage(f"Theme changed to {mode_name}", 3000)
        
    @Slot(str)
    def _on_navigation_changed(self, key):
        """Handle navigation change."""
        if key == "new_item":
            self._add_new_login()
            return
            
        self.current_view = key
        self.current_category = None
        self.selected_item_id = None
        self.load_items()
        self.three_panel.detail_panel.show_empty_state()
        
    @Slot(str)
    def _on_category_clicked(self, category):
        """Handle category click."""
        self.current_category = category
        self.selected_item_id = None
        self.load_items()
        self.three_panel.detail_panel.show_empty_state()
        
    @Slot(str)
    def _on_search_changed(self, text):
        """Handle search text change."""
        self.load_items()
        
    @Slot(int)
    def _on_item_selected(self, item_id):
        """Handle item selection."""
        self.selected_item_id = item_id
        self.show_item_details(item_id)
        
    def load_items(self):
        """Load items based on current view and filters."""
        self.three_panel.item_list_panel.clear_items()
        
        search_term = self.three_panel.item_list_panel.search_input.text().lower()
        
        if self.current_view == "logins":
            items = list_passwords()
            for item in items:
                item_id, title, username, category, is_favorite = item
                
                # Apply filters
                if self.current_category and category != self.current_category:
                    continue
                if search_term and search_term not in title.lower() and search_term not in (username or "").lower():
                    continue
                    
                # Determine icon based on title
                icon = self._get_service_icon(title)
                self.three_panel.item_list_panel.add_item(item_id, icon, title, username or "No username")
                
        elif self.current_view == "cards":
            items = list_credit_cards()
            for item in items:
                item_id, title, category, is_favorite = item
                
                if self.current_category and category != self.current_category:
                    continue
                if search_term and search_term not in title.lower():
                    continue
                    
                self.three_panel.item_list_panel.add_item(item_id, "💳", title, "Credit Card")
                
        elif self.current_view == "notes":
            items = list_notes()
            for item in items:
                item_id, title, category, is_favorite = item
                
                if self.current_category and category != self.current_category:
                    continue
                if search_term and search_term not in title.lower():
                    continue
                    
                self.three_panel.item_list_panel.add_item(item_id, "📝", title, "Secure Note")
                
        elif self.current_view == "favorites":
            favorites = get_favorites()
            
            for item in favorites["passwords"]:
                item_id, title, username = item
                if search_term and search_term not in title.lower() and search_term not in (username or "").lower():
                    continue
                icon = self._get_service_icon(title)
                self.three_panel.item_list_panel.add_item(item_id, icon, title, username or "No username")
                
            for item in favorites["cards"]:
                item_id, title = item
                if search_term and search_term not in title.lower():
                    continue
                self.three_panel.item_list_panel.add_item(item_id, "💳", title, "Credit Card")
                
            for item in favorites["notes"]:
                item_id, title = item
                if search_term and search_term not in title.lower():
                    continue
                self.three_panel.item_list_panel.add_item(item_id, "📝", title, "Secure Note")
        
        # Update status
        item_count = self.three_panel.item_list_panel.item_list.count()
        self.status_bar.showMessage(f"Showing {item_count} item(s)")
        
    def _get_service_icon(self, title):
        """Get icon based on service title."""
        title_lower = title.lower()
        
        # Service icon mapping
        icons = {
            "amazon": "📦",
            "apple": "🍎",
            "disney": "🏰",
            "hbo": "🎬",
            "hulu": "📺",
            "netflix": "🎥",
            "spotify": "🎵",
            "twitch": "🎮",
            "youtube": "📹",
            "facebook": "📘",
            "twitter": "🐦",
            "instagram": "📷",
            "github": "💻",
            "gmail": "📧",
            "microsoft": "🪟",
            "google": "🔍",
            "linkedin": "💼",
            "slack": "💬",
            "zoom": "📞",
        }
        
        for keyword, icon in icons.items():
            if keyword in title_lower:
                return icon
                
        return "🔑"  # Default icon
        
    def show_item_details(self, item_id):
        """Show details for selected item."""
        if self.current_view == "logins" or (self.current_view == "favorites" and self.selected_item_id):
            details = get_password_details(item_id)
            if details:
                icon = self._get_service_icon(details['title'])
                detail_fields = [
                    ("Website", details.get('website') or "Not specified", False),
                    ("Username", details['username'], True),
                    ("Password", "•" * 12, True),
                    ("Recovery Codes", details.get('recovery_codes') or "None", False),
                    ("Category", details.get('category') or "Uncategorized", False),
                    ("Last Modified", details.get('updated_at', details['created_at'])[:10], False),
                ]
                self.three_panel.detail_panel.show_item_details(icon, details['title'], detail_fields)
                
        # TODO: Add credit card and note detail views
        
    @Slot()
    def _on_edit_item(self):
        """Edit the selected item."""
        if not self.selected_item_id:
            return
            
        # TODO: Implement edit dialog
        QMessageBox.information(self, "Edit", "Edit functionality coming soon!")
        
    @Slot()
    def _on_toggle_favorite(self):
        """Toggle favorite status of selected item."""
        if not self.selected_item_id:
            return
            
        item_type = "password" if self.current_view == "logins" else self.current_view.rstrip('s')
        toggle_favorite(item_type, self.selected_item_id)
        self.load_items()
        self.status_bar.showMessage("Favorite toggled", 2000)
        
    def _add_new_login(self):
        """Add new login (placeholder)."""
        QMessageBox.information(self, "Add Login", "Add login dialog coming soon!")
        
    def _add_new_card(self):
        """Add new credit card (placeholder)."""
        QMessageBox.information(self, "Add Card", "Add credit card dialog coming soon!")
        
    def _add_new_note(self):
        """Add new note (placeholder)."""
        QMessageBox.information(self, "Add Note", "Add note dialog coming soon!")
        
    @Slot()
    def export_plaintext(self):
        """Export passwords as plaintext JSON."""
        warning_dialog = PlainExportWarningDialog(self)
        if not warning_dialog.exec() or not warning_dialog.ok:
            return
            
        from database import export_passwords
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
    def lock_vault_action(self):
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
            self, "About Vault Password Manager",
            "<h3>Vault - Password Manager</h3>"
            "<p>Secure password storage with modern three-panel UI</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Passwords, Credit Cards, and Notes</li>"
            "<li>AES-256 encryption with Argon2id KDF</li>"
            "<li>Categories and Favorites</li>"
            "<li>Dark mode support</li>"
            "<li>Encrypted export/import</li>"
            "</ul>"
            "<p><small>Built with PySide6</small></p>"
        )
        
    def _check_idle_lock(self):
        """Check if vault should be locked due to inactivity."""
        # Simplified - full implementation would track actual user activity
        pass


def main():
    """Main entry point."""
    from pm_core.settings_store import ensure_schema, is_vault_initialized, unlock_vault, bootstrap_first_run
    from pm_core.config import DEFAULTS
    import encryption
    
    app = QApplication(sys.argv)
    app.setApplicationName("Vault Password Manager")
    
    # Set modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Initialize vault (prompt for master password)
    try:
        temp_widget = QWidget()
        ensure_schema(encryption.DB_PATH)
        
        if is_vault_initialized(encryption.DB_PATH):
            # Vault exists - unlock it
            dialog = UnlockDialog(temp_widget)
            if dialog.exec():
                password = dialog.result
                encryption._CRYPTO = unlock_vault(encryption.DB_PATH, password)
            else:
                return
        else:
            # First run - set up master password
            dialog = MasterPasswordDialog(temp_widget, title="Setup Master Password")
            if dialog.exec():
                password = dialog.result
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
                encryption._CRYPTO = bootstrap_first_run(encryption.DB_PATH, password, params)
            else:
                return
    except SystemExit:
        return
    except Exception as e:
        QMessageBox.critical(None, "Initialization Error", str(e))
        return
    
    # Create and show main window
    window = ModernPasswordManagerWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
