"""
Modern PySide6 dialogs for password manager.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QCheckBox, QTextEdit,
    QFormLayout, QFrame, QApplication
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QIcon


class MasterPasswordDialog(QDialog):
    """Dialog for setting up master password on first run."""
    
    def __init__(self, parent=None, title="Set Master Password"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(400)
        self.result = None
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Header
        header = QLabel("Create Your Master Password")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header)
        
        # Info text
        info = QLabel(
            "Your master password must be:\n"
            "• At least 12 characters long\n"
            "• Contain at least 3 of: uppercase, lowercase, numbers, symbols"
        )
        info.setStyleSheet("color: #666; padding: 8px;")
        layout.addWidget(info)
        
        # Form
        form = QFormLayout()
        form.setSpacing(12)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter master password")
        self.password_input.textChanged.connect(self._check_validity)
        form.addRow("Password:", self.password_input)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Confirm master password")
        self.confirm_input.textChanged.connect(self._check_validity)
        form.addRow("Confirm:", self.confirm_input)
        
        layout.addLayout(form)
        
        # Status message
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #d32f2f; font-size: 11px;")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.continue_btn = QPushButton("Continue")
        self.continue_btn.setEnabled(False)
        self.continue_btn.clicked.connect(self._on_continue)
        self.continue_btn.setMinimumWidth(100)
        button_layout.addWidget(self.continue_btn)
        
        layout.addLayout(button_layout)
        
        # Focus on first input
        self.password_input.setFocus()
        
    def _check_validity(self):
        p1 = self.password_input.text()
        p2 = self.confirm_input.text()
        
        # Check length
        if len(p1) < 12:
            self.status_label.setText("Password must be at least 12 characters")
            self.continue_btn.setEnabled(False)
            return
            
        # Check character classes
        has_upper = any(c.isupper() for c in p1)
        has_lower = any(c.islower() for c in p1)
        has_digit = any(c.isdigit() for c in p1)
        has_symbol = any(not c.isalnum() for c in p1)
        classes = sum([has_upper, has_lower, has_digit, has_symbol])
        
        if classes < 3:
            self.status_label.setText("Password needs at least 3 character types")
            self.continue_btn.setEnabled(False)
            return
            
        # Check match
        if p1 != p2:
            self.status_label.setText("Passwords do not match")
            self.continue_btn.setEnabled(False)
            return
            
        # All good
        self.status_label.setText("")
        self.continue_btn.setEnabled(True)
        
    def _on_continue(self):
        self.result = self.password_input.text()
        self.accept()


class UnlockDialog(QDialog):
    """Dialog for unlocking vault with master password."""
    
    def __init__(self, parent=None, title="Unlock Vault"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(380)
        self.result = None
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Header
        header = QLabel("🔒 Unlock Password Manager")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Info
        info = QLabel("Enter your master password to continue")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #666;")
        layout.addWidget(info)
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Master password")
        self.password_input.returnPressed.connect(self._on_unlock)
        layout.addWidget(self.password_input)
        
        # Show password checkbox
        self.show_checkbox = QCheckBox("Show password")
        self.show_checkbox.stateChanged.connect(self._toggle_visibility)
        layout.addWidget(self.show_checkbox)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        self.unlock_btn = QPushButton("Unlock")
        self.unlock_btn.clicked.connect(self._on_unlock)
        self.unlock_btn.setDefault(True)
        self.unlock_btn.setMinimumWidth(100)
        button_layout.addWidget(self.unlock_btn)
        
        layout.addLayout(button_layout)
        
        # Focus on password input
        self.password_input.setFocus()
        
    def _toggle_visibility(self, state):
        if self.show_checkbox.isChecked():
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            
    def _on_unlock(self):
        password = self.password_input.text()
        if password:
            self.result = password
            self.accept()


class RecoveryCodesDialog(QDialog):
    """Dialog for displaying recovery codes."""
    
    def __init__(self, parent, codes, title="Recovery Codes"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        self.codes = codes
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Header
        header = QLabel("⚠️ Save Your Recovery Codes")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header)
        
        # Warning
        warning = QLabel(
            "Store these codes in a safe place. They can be used to recover "
            "your account if you forget your master password."
        )
        warning.setWordWrap(True)
        warning.setStyleSheet("color: #f57c00; padding: 8px; background: #fff3e0; border-radius: 4px;")
        layout.addWidget(warning)
        
        # Codes display
        codes_text = QTextEdit()
        codes_text.setReadOnly(True)
        codes_text.setPlainText("\n".join(self.codes))
        codes_text.setStyleSheet(
            "font-family: 'Courier New', monospace; "
            "font-size: 12px; "
            "padding: 12px; "
            "background: #f5f5f5;"
        )
        codes_text.setMinimumHeight(150)
        layout.addWidget(codes_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        copy_btn = QPushButton("📋 Copy to Clipboard")
        copy_btn.clicked.connect(self._copy_codes)
        button_layout.addWidget(copy_btn)
        
        button_layout.addStretch()
        
        done_btn = QPushButton("I've Saved These Codes")
        done_btn.clicked.connect(self.accept)
        done_btn.setMinimumWidth(150)
        button_layout.addWidget(done_btn)
        
        layout.addLayout(button_layout)
        
    def _copy_codes(self):
        clipboard = QApplication.clipboard()
        clipboard.setText("\n".join(self.codes))


class PlainExportWarningDialog(QDialog):
    """Warning dialog for plaintext export."""
    
    def __init__(self, parent=None, confirm_text="I UNDERSTAND"):
        super().__init__(parent)
        self.setWindowTitle("⚠️ Plaintext Export Warning")
        self.setModal(True)
        self.setMinimumWidth(450)
        self.confirm_text = confirm_text
        self.ok = False
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Warning icon and text
        warning = QLabel(
            "⚠️ DANGER: Plaintext Export\n\n"
            "Exporting to plaintext JSON will write your secrets "
            "UNENCRYPTED to disk. This is extremely dangerous and "
            "could compromise all your passwords.\n\n"
            f"Type '{self.confirm_text}' to proceed:"
        )
        warning.setWordWrap(True)
        warning.setStyleSheet(
            "color: #d32f2f; "
            "padding: 16px; "
            "background: #ffebee; "
            "border-left: 4px solid #d32f2f;"
        )
        layout.addWidget(warning)
        
        # Confirmation input
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText(f"Type: {self.confirm_text}")
        self.confirm_input.textChanged.connect(self._check_confirmation)
        layout.addWidget(self.confirm_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        self.proceed_btn = QPushButton("Proceed Anyway")
        self.proceed_btn.setEnabled(False)
        self.proceed_btn.clicked.connect(self._on_proceed)
        self.proceed_btn.setStyleSheet("background-color: #d32f2f; color: white;")
        button_layout.addWidget(self.proceed_btn)
        
        layout.addLayout(button_layout)
        
    def _check_confirmation(self):
        self.proceed_btn.setEnabled(
            self.confirm_input.text() == self.confirm_text
        )
        
    def _on_proceed(self):
        self.ok = True
        self.accept()
