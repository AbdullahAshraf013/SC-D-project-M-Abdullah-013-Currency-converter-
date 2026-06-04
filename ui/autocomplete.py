"""
Custom Searchable Autocomplete dialog for Currency selection in Tkinter.
Opens a modern search Toplevel modal, filters currencies as the user types,
and supports arrow keys and enter for fast accessibility.
"""

import tkinter as tk
from tkinter import ttk
from config import CURRENCY_DATA, BG_COLOR, CARD_BG, TEXT_COLOR, ACCENT_COLOR, TEXT_MUTED

class CurrencySelector(tk.Toplevel):
    """
    Searchable modal for picking a currency from the config list.
    Decoupled from Comboboxes, it functions as a modern autocomplete popup.
    """
    def __init__(self, parent, title="Select Currency", callback=None):
        super().__init__(parent)
        self.callback = callback
        
        # Windows styling configuration
        self.title(title)
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)
        
        # Remove standard window decorations for a cleaner popup feel,
        # but keep it if we want users to close it easily. Let's make it a clean modal.
        self.transient(parent)
        self.grab_set()  # Block input to main app until selection is made
        
        # Setup dimensions and center over parent window
        width, height = 320, 420
        px = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
        py = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{px}+{py}")
        
        # Focus window
        self.focus_force()

        # Build list of choices
        self.all_currencies = [
            f"{code} - {data['name']} ({data['symbol']})" 
            for code, data in CURRENCY_DATA.items()
        ]
        
        # ── UI Elements ──────────────────────────────────────────────────────
        # Search Entry Header
        header_frame = tk.Frame(self, bg=BG_COLOR, padx=10, pady=10)
        header_frame.pack(fill=tk.X)
        
        search_lbl = tk.Label(
            header_frame, text="Search Currency Code or Name:", 
            font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=BG_COLOR
        )
        search_lbl.pack(anchor=tk.W, pady=(0, 5))
        
        # Search Box Input
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        
        # Style the Entry (no borders, clean accent line)
        entry_frame = tk.Frame(header_frame, bg=CARD_BG, highlightbackground=BORDER_COLOR_FALLBACK(BG_COLOR), highlightthickness=1)
        entry_frame.pack(fill=tk.X)
        
        self.search_entry = tk.Entry(
            entry_frame, textvariable=self.search_var, 
            font=("Segoe UI", 11), bg=CARD_BG, fg=TEXT_COLOR, 
            insertbackground=TEXT_COLOR, bd=0, relief=tk.FLAT
        )
        self.search_entry.pack(fill=tk.X, padx=8, pady=6)
        self.search_entry.focus()
        
        # List Frame
        list_frame = tk.Frame(self, bg=BG_COLOR, padx=10, pady=(0, 10))
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Custom styled listbox and scrollbar
        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        
        # Basic listbox styling for dark theme
        self.listbox = tk.Listbox(
            list_frame, font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_COLOR,
            selectbackground=ACCENT_COLOR, selectforeground=TEXT_COLOR,
            activestyle="none", bd=0, highlightthickness=0,
            yscrollcommand=scrollbar.set
        )
        
        scrollbar.config(command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Event binds
        self.listbox.bind("<Double-Button-1>", self._on_select)
        self.listbox.bind("<Return>", self._on_select)
        self.search_entry.bind("<Key>", self._on_key_nav)
        self.search_entry.bind("<Down>", lambda e: self.listbox.focus_set())
        
        # Initial list load
        self._populate_list(self.all_currencies)
        
        # Select first item by default if list has entries
        if self.listbox.size() > 0:
            self.listbox.selection_set(0)

    def _populate_list(self, items):
        self.listbox.delete(0, tk.END)
        for item in items:
            self.listbox.insert(tk.END, item)

    def _on_search_change(self, *args):
        query = self.search_var.get().lower().strip()
        if not query:
            filtered = self.all_currencies
        else:
            filtered = [
                item for item in self.all_currencies 
                if query in item.lower()
            ]
        
        self._populate_list(filtered)
        if self.listbox.size() > 0:
            self.listbox.selection_set(0)

    def _on_key_nav(self, event):
        """Allows keyboard arrows to navigate Listbox from Entry."""
        if event.keysym in ("Down", "Up"):
            self.listbox.focus_set()
            return "break"

    def _on_select(self, event=None):
        selection = self.listbox.curselection()
        if selection:
            text = self.listbox.get(selection[0])
            code = text.split(" - ")[0]
            if self.callback:
                self.callback(code)
            self.destroy()

def BORDER_COLOR_FALLBACK(bg):
    """Helper fallback to create subtle board offsets."""
    return "#33333C"
