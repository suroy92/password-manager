import tkinter as tk
from typing import Callable

class SessionLock:
    def __init__(self, root: tk.Tk, timeout_minutes: int, on_lock: Callable[[], None], 
                 on_minimize: bool = True, on_sleep: bool = True):
        self.root = root
        self.ms = int(timeout_minutes * 60_000)
        self.on_lock = on_lock
        self._timer = None
        self._minimized = False
        
        # Bind a few common activity events to reset the timer
        for ev in ("<Motion>", "<Key>", "<Button>"):
            root.bind_all(ev, self._reset)
        
        if on_minimize:
            # Detect window minimize (window goes unmapped)
            root.bind_all("<Unmap>", self._on_minimize)
            # Reset timeout when window is restored (mapped)
            root.bind_all("<Map>", self._on_restore)
        
        self._arm()

    def _on_minimize(self, *_):
        """Lock immediately when window is minimized."""
        if not self._minimized:
            self._minimized = True
            self._cancel()
            try:
                self.on_lock()
            except Exception:
                pass

    def _on_restore(self, *_):
        """Reset timer when window is restored."""
        self._minimized = False
        self._arm()

    def _arm(self):
        self._cancel()
        self._timer = self.root.after(self.ms, self._lock)

    def _cancel(self):
        if self._timer is not None:
            try:
                self.root.after_cancel(self._timer)
            except Exception:
                pass
            self._timer = None

    def _reset(self, *_):
        if not self._minimized:  # Don't reset if minimized
            self._arm()

    def _lock(self):
        try:
            self.on_lock()
        finally:
            self._arm()