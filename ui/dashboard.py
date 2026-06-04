"""
Dashboard View representing the primary currency conversion panel.
Provides input validation, live calculation on keystrokes, currency swapping,
and history log integration.
"""

import tkinter as tk
from tkinter import messagebox, ttk
from config import (
    CARD_BG, TEXT_COLOR, TEXT_MUTED, ACCENT_COLOR, ACCENT_HOVER, 
    SUCCESS_COLOR, BORDER_COLOR, CURRENCY_DATA
)
from ui.autocomplete import CurrencySelector
from database.db_manager import log_conversion

class DashboardFrame(tk.Frame):
    """
    Main conversion tab where users input amounts and choose currency pairs.
    Updates calculations instantly on-the-fly.
    """
    def __init__(self, parent, app_controller):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = app_controller
        
        # Current UI State Variables
        self.from_currency = "USD"
        self.to_currency = "EUR"
        
        # ── Setup Layout Grid ─────────────────────────────────────────────────
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        
        # Main Elevated Card Container
        card = tk.Frame(self, bg=CARD_BG, padx=30, pady=30, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.grid(row=0, column=0, padx=40, pady=40, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=0)
        card.columnconfigure(2, weight=1)
        
        # ── Section 1: Amount Entry ──────────────────────────────────────────
        amount_frame = tk.Frame(card, bg=CARD_BG)
        amount_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 25))
        
        lbl_amount = tk.Label(
            amount_frame, text="Enter Conversion Amount:", 
            font=("Segoe UI", 10, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        lbl_amount.pack(anchor=tk.W, pady=(0, 8))
        
        # Validation for numeric input
        vcmd = (self.register(self._validate_numeric), "%P")
        
        self.amount_var = tk.StringVar(value="1.00")
        self.amount_var.trace_add("write", self._on_amount_change)
        
        entry_wrap = tk.Frame(amount_frame, bg="#121214", highlightbackground=BORDER_COLOR, highlightthickness=1)
        entry_wrap.pack(fill=tk.X)
        
        self.entry_amount = tk.Entry(
            entry_wrap, textvariable=self.amount_var, font=("Segoe UI", 24, "bold"),
            bg="#121214", fg=TEXT_COLOR, insertbackground=TEXT_COLOR, 
            bd=0, relief=tk.FLAT, justify=tk.CENTER, validate="key", validatecommand=vcmd
        )
        self.entry_amount.pack(fill=tk.X, padx=15, pady=10)
        
        # ── Section 2: From Currency Selector ──────────────────────────────────
        from_frame = tk.Frame(card, bg=CARD_BG)
        from_frame.grid(row=1, column=0, sticky="nsew")
        
        lbl_from = tk.Label(
            from_frame, text="Source Currency:", 
            font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        lbl_from.pack(anchor=tk.W, pady=(0, 5))
        
        # Dropdown options
        self.currency_options = [
            f"{code} - {data['name']} ({data['symbol']})" 
            for code, data in CURRENCY_DATA.items()
        ]
        
        self.combo_from = ttk.Combobox(
            from_frame, values=self.currency_options, state="readonly", font=("Segoe UI", 11, "bold")
        )
        self.combo_from.pack(fill=tk.X)
        self.combo_from.set("USD - US Dollar ($)")
        self.combo_from.bind("<<ComboboxSelected>>", self._on_from_selected)
        
        # ── Section 3: Swap Button (Middle) ───────────────────────────────────
        swap_frame = tk.Frame(card, bg=CARD_BG)
        swap_frame.grid(row=1, column=1, padx=15)
        
        # Unicode horizontal double arrow
        self.btn_swap = tk.Button(
            swap_frame, text=" ⇄ ", font=("Segoe UI", 16, "bold"),
            bg=ACCENT_COLOR, fg=TEXT_COLOR, activebackground=ACCENT_HOVER, activeforeground=TEXT_COLOR,
            relief=tk.FLAT, bd=0, padx=10, pady=5, cursor="hand2",
            command=self._swap_currencies
        )
        self.btn_swap.pack()
        
        # ── Section 4: To Currency Selector ────────────────────────────────────
        to_frame = tk.Frame(card, bg=CARD_BG)
        to_frame.grid(row=1, column=2, sticky="nsew")
        
        lbl_to = tk.Label(
            to_frame, text="Target Currency:", 
            font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        lbl_to.pack(anchor=tk.W, pady=(0, 5))
        
        self.combo_to = ttk.Combobox(
            to_frame, values=self.currency_options, state="readonly", font=("Segoe UI", 11, "bold")
        )
        self.combo_to.pack(fill=tk.X)
        self.combo_to.set("EUR - Euro (€)")
        self.combo_to.bind("<<ComboboxSelected>>", self._on_to_selected)
        
        # ── Section 5: Results Panel (Bottom Card Grid) ───────────────────────
        self.result_frame = tk.Frame(card, bg="#121214", padx=20, pady=20, highlightbackground=BORDER_COLOR, highlightthickness=1)
        self.result_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(30, 0))
        
        self.lbl_result_val = tk.Label(
            self.result_frame, text="0.00 EUR", 
            font=("Segoe UI", 26, "bold"), fg=SUCCESS_COLOR, bg="#121214"
        )
        self.lbl_result_val.pack()
        
        self.lbl_rate_info = tk.Label(
            self.result_frame, text="1 USD = 0.9200 EUR | 1 EUR = 1.0870 USD", 
            font=("Segoe UI", 10), fg=TEXT_MUTED, bg="#121214"
        )
        self.lbl_rate_info.pack(pady=(5, 0))
        
        # Trigger initial display
        self.update_conversion_display()

    # ── Input Sanitization / Formatting ──────────────────────────────────────
    def _validate_numeric(self, new_val):
        """Allows only numeric chars and a single decimal point."""
        if not new_val:
            return True
        if "-" in new_val:
            return False
        try:
            # Allow digit entry or single floating point
            if new_val == ".":
                return True
            float(new_val)
            return True
        except ValueError:
            return False

    def _on_amount_change(self, *args):
        """Triggers updates on keystrokes instantly."""
        self.update_conversion_display()

    # ── Currency Selection Events ────────────────────────────────────────────
    def _on_from_selected(self, event=None):
        val = self.combo_from.get()
        self.from_currency = val.split(" - ")[0]
        self.update_conversion_display()

    def _on_to_selected(self, event=None):
        val = self.combo_to.get()
        self.to_currency = val.split(" - ")[0]
        self.update_conversion_display()

    def _swap_currencies(self):
        """Swap source and target selections with variable reassignment."""
        from_temp = self.from_currency
        to_temp = self.to_currency
        
        self.from_currency = to_temp
        self.to_currency = from_temp
        
        from_data = CURRENCY_DATA[to_temp]
        self.combo_from.set(f"{to_temp} - {from_data['name']} ({from_data['symbol']})")
        
        to_data = CURRENCY_DATA[from_temp]
        self.combo_to.set(f"{from_temp} - {to_data['name']} ({to_data['symbol']})")
        
        self.update_conversion_display()

    # ── Calculation Engine ───────────────────────────────────────────────────
    def update_conversion_display(self):
        """
        Executes conversion formula using live or cached rates from parent,
        updates labels, and saves results into SQLite history ledger.
        """
        rates = self.app.exchange_rates
        if not rates or self.from_currency not in rates or self.to_currency not in rates:
            self.lbl_result_val.config(text="Rates Loading...", fg=TEXT_MUTED)
            return

        try:
            # Safely fetch input amount
            amt_str = self.amount_var.get().strip()
            if not amt_str or amt_str == ".":
                amount = 0.0
            else:
                amount = float(amt_str)
        except ValueError:
            self.lbl_result_val.config(text="Invalid Amount", fg=ERROR_COLOR)
            return

        try:
            # Rates are relative to USD.
            # Convert Source -> USD, then USD -> Target
            rate_usd_from = rates[self.from_currency]
            rate_usd_to = rates[self.to_currency]
            
            # Formulate: 1 From = (rate_usd_to / rate_usd_from) To
            conversion_rate = rate_usd_to / rate_usd_from
            result_amount = amount * conversion_rate
            
            # Format display strings
            sym_to = CURRENCY_DATA[self.to_currency]["symbol"]
            sym_from = CURRENCY_DATA[self.from_currency]["symbol"]
            
            self.lbl_result_val.config(
                text=f"{sym_to} {result_amount:,.2f} {self.to_currency}", 
                fg=SUCCESS_COLOR
            )
            
            # Set conversion detail text:
            inv_rate = 1.0 / conversion_rate if conversion_rate != 0 else 0.0
            self.lbl_rate_info.config(
                text=f"1 {self.from_currency} = {conversion_rate:.4f} {self.to_currency} | "
                     f"1 {self.to_currency} = {inv_rate:.4f} {self.from_currency}"
            )
            
            # Log successful conversions larger than 0 to history database
            if amount > 0:
                log_conversion(
                    self.from_currency, self.to_currency, amount, 
                    round(result_amount, 2), round(conversion_rate, 4)
                )
                
                # Signal history view refresh in case it's open
                self.app.refresh_history_views()

        except ZeroDivisionError:
            self.lbl_result_val.config(text="Divide by Zero Error", fg=ERROR_COLOR)
        except Exception as e:
            self.lbl_result_val.config(text=f"Calculation Error", fg=ERROR_COLOR)
            print(f"[UI Error] Conversion calculation failed: {e}")
