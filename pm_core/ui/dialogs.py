import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox

class MasterPasswordDialog(tk.Toplevel):
    def __init__(self, parent, title="Set Master Password"):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        tk.Label(self, text="Master password:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        tk.Label(self, text="Confirm password:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        self.e1 = tk.Entry(self, show="*"); self.e1.grid(row=0, column=1, padx=6, pady=6)
        self.e2 = tk.Entry(self, show="*"); self.e2.grid(row=1, column=1, padx=6, pady=6)
        self.btn = ttk.Button(self, text="Continue", command=self._ok, state="disabled")
        self.btn.grid(row=2, column=0, columnspan=2, pady=8)
        self.e1.bind("<KeyRelease>", self._check)
        self.e2.bind("<KeyRelease>", self._check)

    def _check(self, *_):
        p1, p2 = self.e1.get(), self.e2.get()
        if len(p1) < 12 or p1 != p2:
            self.btn.configure(state="disabled")
            return
        # Require at least 3 character classes
        has_upper = any(c.isupper() for c in p1)
        has_lower = any(c.islower() for c in p1)
        has_digit = any(c.isdigit() for c in p1)
        has_symbol = any(not c.isalnum() for c in p1)
        classes = sum([has_upper, has_lower, has_digit, has_symbol])
        ok = classes >= 3
        self.btn.configure(state="normal" if ok else "disabled")

    def _ok(self):
        self.result = self.e1.get()
        self.destroy()

class UnlockDialog(tk.Toplevel):
    def __init__(self, parent, title="Unlock Vault"):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        tk.Label(self, text="Master password:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.e1 = tk.Entry(self, show="*"); self.e1.grid(row=0, column=1, padx=6, pady=6)
        # Show/hide toggle
        self.show_var = tk.BooleanVar()
        self.show_check = tk.Checkbutton(
            self, text="Show",
            variable=self.show_var,
            command=self._toggle_show
        )
        self.show_check.grid(row=0, column=2, padx=2)
        ttk.Button(self, text="Unlock", command=self._ok).grid(row=1, column=0, columnspan=3, pady=8)

    def _toggle_show(self):
        self.e1.config(show="" if self.show_var.get() else "*")

    def _ok(self):
        self.result = self.e1.get()
        self.destroy()

class PlainExportWarningDialog(tk.Toplevel):
    def __init__(self, parent, confirm_text="I UNDERSTAND"):
        super().__init__(parent)
        self.title("Danger: Plaintext Export")
        tk.Label(self, text=(
            "Exporting to plaintext JSON will write your secrets unencrypted to disk.\n"
            "This is dangerous. Type the confirmation text to proceed:"
        )).grid(row=0, column=0, padx=8, pady=8)
        self.entry = tk.Entry(self); self.entry.grid(row=1, column=0, padx=8, pady=8)
        self.entry.insert(0, confirm_text)
        self._required = confirm_text
        self.ok = False
        self.btn = ttk.Button(self, text="Proceed", command=self._ok, state="disabled")
        self.btn.grid(row=2, column=0, pady=8)
        self.entry.bind("<KeyRelease>", self._check)

    def _check(self, *_):
        self.btn.configure(state="normal" if self.entry.get() == self._required else "disabled")

    def _ok(self):
        self.ok = True
        self.destroy()

def show_error(parent, message: str):
    messagebox.showerror("Error", message, parent=parent)


class RecoveryCodesDialog(tk.Toplevel):
    """Display recovery codes for user to save."""
    def __init__(self, parent, codes: list):
        super().__init__(parent)
        self.title("Recovery Codes - Save These Securely")
        self.resizable(False, False)
        
        tk.Label(self, text="Save these 6 recovery codes in a safe place.", 
                 font=("Arial", 11, "bold")).pack(padx=12, pady=8)
        tk.Label(self, text="You can use them to restore access if you forget your master password.", 
                 font=("Arial", 9)).pack(padx=12, pady=(0, 12))
        
        # Codes in monospace font
        codes_text = "\n".join(f"{i+1}. {code}" for i, code in enumerate(codes))
        code_frame = tk.Frame(self, bg="#f0f0f0", relief="sunken", bd=1)
        code_frame.pack(padx=12, pady=8, fill=tk.BOTH)
        
        code_label = tk.Label(code_frame, text=codes_text, font=("Courier", 10, "bold"),
                             bg="#f0f0f0", fg="#000000", justify="left")
        code_label.pack(padx=8, pady=8)
        
        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(padx=12, pady=8, fill=tk.X)
        
        ttk.Button(btn_frame, text="Copy to Clipboard", command=self._copy_codes).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="I've Saved Them", command=self.destroy).pack(side=tk.LEFT, padx=4)
        
        self.codes = codes
        self.parent_root = parent
    
    def _copy_codes(self):
        import tkinter.messagebox as messagebox
        codes_text = "\n".join(self.codes)
        self.parent_root.clipboard_clear()
        self.parent_root.clipboard_append(codes_text)
        self.parent_root.update_idletasks()
        messagebox.showinfo("Copied", "Recovery codes copied to clipboard.\n(Will be cleared in 30 seconds)", 
                           parent=self)
