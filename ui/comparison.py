"""
Comparison Matrix View for checking exchange rates against multiple targets.
Calculates and displays a tabular conversion ledger using a custom styled
ttk.Treeview for real-time comparative analysis.
"""

import tkinter as tk
from tkinter import ttk
from config import CARD_BG, TEXT_COLOR, TEXT_MUTED, BORDER_COLOR, DEFAULT_CURRENCIES, CURRENCY_DATA

class ComparisonFrame(tk.Frame):
    """
    Comparison Matrix dashboard allowing rapid checks of a base amount
    mapped against all major default currencies.
    """
    def __init__(self, parent, app_controller):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = app_controller
        
        self.base_currency = "USD"
        
        # ── Setup Layout Grid ─────────────────────────────────────────────────
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)  # Table expands
        
        # ── Top Control Strip ──────────────────────────────────────────────────
        top_bar = tk.Frame(self, bg=CARD_BG, pady=15, padx=20, highlightbackground=BORDER_COLOR, highlightthickness=1)
        top_bar.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 0))
        
        lbl_base = tk.Label(
            top_bar, text="Base Currency:", 
            font=("Segoe UI", 10, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        lbl_base.pack(side=tk.LEFT, padx=(0, 10))
        
        # Base Selection Combobox
        self.currency_options = [
            f"{code} - {data['name']} ({data['symbol']})" 
            for code, data in CURRENCY_DATA.items()
        ]
        
        self.combo_base = ttk.Combobox(
            top_bar, values=self.currency_options, state="readonly", font=("Segoe UI", 10, "bold"), width=22
        )
        self.combo_base.pack(side=tk.LEFT, padx=(0, 25))
        self.combo_base.set("USD - US Dollar ($)")
        self.combo_base.bind("<<ComboboxSelected>>", self._on_base_selected)
        
        lbl_amt = tk.Label(
            top_bar, text="Compare Amount:", 
            font=("Segoe UI", 10, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        lbl_amt.pack(side=tk.LEFT, padx=(0, 10))
        
        # Amount Sync Variable
        self.amount_var = tk.StringVar(value="100.00")
        self.amount_var.trace_add("write", self._on_amount_changed)
        
        vcmd = (self.register(self._validate_numeric), "%P")
        
        entry_wrap = tk.Frame(top_bar, bg="#121214", highlightbackground=BORDER_COLOR, highlightthickness=1)
        entry_wrap.pack(side=tk.LEFT)
        
        self.entry_amount = tk.Entry(
            entry_wrap, textvariable=self.amount_var, font=("Segoe UI", 10, "bold"),
            bg="#121214", fg=TEXT_COLOR, insertbackground=TEXT_COLOR, 
            bd=0, relief=tk.FLAT, width=15, justify=tk.CENTER,
            validate="key", validatecommand=vcmd
        )
        self.entry_amount.pack(padx=8, pady=4)
        
        # ── Table Treeview Container ──────────────────────────────────────────
        table_container = tk.Frame(self, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        table_container.grid(row=1, column=0, padx=15, pady=15, sticky="nsew")
        table_container.columnconfigure(0, weight=1)
        table_container.rowconfigure(0, weight=1)
        
        # Scrollbar setup
        scrollbar = tk.Scrollbar(table_container, orient=tk.VERTICAL)
        
        # Setup Treeview Columns
        cols = ("code", "name", "rate", "value")
        self.tree = ttk.Treeview(
            table_container, columns=cols, show="headings", 
            yscrollcommand=scrollbar.set, selectmode="browse"
        )
        
        scrollbar.config(command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        
        # Heading configuration
        self.tree.heading("code", text="Currency Code", anchor=tk.W)
        self.tree.heading("name", text="Currency Name", anchor=tk.W)
        self.tree.heading("rate", text="Exchange Rate (1 Base = x)", anchor=tk.W)
        self.tree.heading("value", text="Converted Value", anchor=tk.W)
        
        self.tree.column("code", width=100, minwidth=80, stretch=tk.NO)
        self.tree.column("name", width=220, minwidth=150)
        self.tree.column("rate", width=180, minwidth=120)
        self.tree.column("value", width=180, minwidth=120)
        
        # Configure dark aesthetic Treeview styling hooks
        self._apply_theme_styles()
        
        # Perform initial loading
        self.refresh_matrix()

    def _apply_theme_styles(self):
        style = ttk.Style()
        # Clean Flat UI theme override
        style.theme_use("clam")
        
        # Base Treeview Styling
        style.configure(
            "Treeview", 
            background=CARD_BG, 
            foreground=TEXT_COLOR, 
            fieldbackground=CARD_BG,
            rowheight=35,
            borderwidth=0
        )
        # Heading borders/colors removal
        style.configure(
            "Treeview.Heading", 
            background="#121214", 
            foreground=TEXT_COLOR,
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            borderwidth=1,
            bordercolor=BORDER_COLOR
        )
        # Selected highlight overrides
        style.map(
            "Treeview", 
            background=[("selected", "#6366F1")],
            foreground=[("selected", TEXT_COLOR)]
        )

    def _validate_numeric(self, new_val):
        if not new_val:
            return True
        if "-" in new_val:
            return False
        try:
            if new_val == ".":
                return True
            float(new_val)
            return True
        except ValueError:
            return False

    def _on_amount_changed(self, *args):
        self.refresh_matrix()

    def _on_base_selected(self, event=None):
        val = self.combo_base.get()
        self.base_currency = val.split(" - ")[0]
        self.refresh_matrix()

    def refresh_matrix(self):
        """Re-calculate and insert conversion table contents."""
        # Clear existing rows
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        rates = self.app.exchange_rates
        if not rates or self.base_currency not in rates:
            return
            
        try:
            amt_str = self.amount_var.get().strip()
            amount = float(amt_str) if amt_str and amt_str != "." else 0.0
        except ValueError:
            return
            
        rate_usd_base = rates[self.base_currency]
        
        # Populate conversion rows
        for code in DEFAULT_CURRENCIES:
            if code == self.base_currency:
                continue
                
            rate_usd_target = rates.get(code)
            if not rate_usd_target:
                continue
                
            # Exchange Rate formula
            relative_rate = rate_usd_target / rate_usd_base
            converted_val = amount * relative_rate
            
            name = CURRENCY_DATA[code]["name"]
            symbol = CURRENCY_DATA[code]["symbol"]
            
            self.tree.insert(
                "", tk.END,
                values=(
                    code, 
                    name, 
                    f"1 {self.base_currency} = {relative_rate:.4f} {code}",
                    f"{symbol} {converted_val:,.2f}"
                )
            )
