import tkinter as tk

class ClipboardManager:
    """Manages clipboard operations with automatic clearing and explicit cleanup."""
    
    def __init__(self):
        self._pending_clear = None
    
    def copy_to_clipboard(self, root: tk.Tk, text: str, timeout_seconds: int = 20) -> None:
        """Copy text to clipboard and schedule auto-clear."""
        # Cancel any pending clear from previous copy
        if self._pending_clear:
            root.after_cancel(self._pending_clear)
        
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update_idletasks()
        
        def _clear():
            try:
                root.clipboard_clear()
                root.update_idletasks()
            except Exception:
                pass
            finally:
                self._pending_clear = None
        
        self._pending_clear = root.after(int(timeout_seconds * 1000), _clear)
    
    def clear_immediately(self, root: tk.Tk) -> None:
        """Immediately clear clipboard (called on app shutdown)."""
        if self._pending_clear:
            root.after_cancel(self._pending_clear)
            self._pending_clear = None
        try:
            root.clipboard_clear()
            root.update_idletasks()
        except Exception:
            pass


# Singleton instance
_manager = ClipboardManager()


def copy_to_clipboard(root: tk.Tk, text: str, timeout_seconds: int = 20) -> None:
    """Backward-compatible wrapper."""
    _manager.copy_to_clipboard(root, text, timeout_seconds)


def clear_clipboard(root: tk.Tk) -> None:
    """Clear clipboard immediately (for use on app exit)."""
    _manager.clear_immediately(root)
