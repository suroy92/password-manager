"""
Clipboard management with Qt support.
"""
from PySide6.QtWidgets import QApplication


def copy_to_clipboard(text: str, timeout_seconds: int = 20) -> None:
    """
    Copy text to clipboard.
    Note: Auto-clear after timeout is not implemented in this version.
    Qt clipboard is managed by the system.
    """
    clipboard = QApplication.clipboard()
    clipboard.setText(text)


def clear_clipboard() -> None:
    """Clear clipboard immediately."""
    clipboard = QApplication.clipboard()
    clipboard.clear()

