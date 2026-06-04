"""
Alerts View for configuring custom exchange rate alarms.
Allows setting target levels (ABOVE / BELOW) and handles active database registers
and list rendering.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import CARD_BG, TEXT_COLOR, TEXT_MUTED, BORDER_COLOR, ACCENT_COLOR, ACCENT_HOVER, SUCCESS_COLOR, ERROR_COLOR, CURRENCY_DATA
from database.db_manager import add_alert, get_alerts, delete_alert
from ui.autocomplete import CurrencySelector

class AlertsFrame(tk.Frame):
    """
    Rate Alarms Panel where users register custom target triggers
    and view/delete existing alerts.
    """
    def __init__(self, parent, app_controller):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = app_controller
        
        # State
        self.from_currency = "USD"
        self.to_currency = "EUR"
        
        # Grid configs
        self.columnconfigure(0, weight=2, uniform="alert_cols")
        self.columnconfigure(1, weight=3, uniform="alert_cols")
        self.rowconfigure(0, weight=1)
        
        # ── Left Column: Add Alert Form ───────────────────────────────────────
        form_card = tk.Frame(self, bg=CARD_BG, padx=20, pady=20, highlightbackground=BORDER_COLOR, highlightthickness=1)
        form_card.grid(row=0, column=0, padx=(15, 10), pady=15, sticky="nsew")
        form_card.columnconfigure(0, weight=1)
        
        lbl_title = tk.Label(
            form_card, text="Set New Rate Alarm", 
            font=("Segoe UI", 12, "bold"), fg=TEXT_COLOR, bg=CARD_BG
        )
        lbl_title.pack(anchor=tk.W, pady=(0, 15))
        
        # From Select
        lbl_from = tk.Label(form_card, text="Source Currency:", font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG)
        lbl_from.pack(anchor=tk.W, pady=(5, 2))
        
        self.currency_options = [
            f"{code} - {data['name']} ({data['symbol']})" 
            for code, data in CURRENCY_DATA.items()
        ]
        
        self.combo_from = ttk.Combobox(
            form_card, values=self.currency_options, state="readonly", font=("Segoe UI", 10, "bold")
        )
        self.combo_from.pack(fill=tk.X, pady=(0, 10))
        self.combo_from.set("USD - US Dollar ($)")
        self.combo_from.bind("<<ComboboxSelected>>", self._on_from_selected)
        
        # To Select
        lbl_to = tk.Label(form_card, text="Target Currency:", font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG)
        lbl_to.pack(anchor=tk.W, pady=(5, 2))
        
        self.combo_to = ttk.Combobox(
            form_card, values=self.currency_options, state="readonly", font=("Segoe UI", 10, "bold")
        )
        self.combo_to.pack(fill=tk.X, pady=(0, 10))
        self.combo_to.set("EUR - Euro (€)")
        self.combo_to.bind("<<ComboboxSelected>>", self._on_to_selected)
        
        # Trigger Condition (Above/Below)
        lbl_cond = tk.Label(form_card, text="Notify when rate goes:", font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG)
        lbl_cond.pack(anchor=tk.W, pady=(5, 2))
        
        self.cond_var = tk.StringVar(value="ABOVE")
        
        # Standard themed combobox (Clam)
        self.cond_box = ttk.Combobox(
            form_card, textvariable=self.cond_var, values=["ABOVE", "BELOW"], 
            state="readonly", font=("Segoe UI", 10)
        )
        self.cond_box.pack(fill=tk.X, pady=(0, 10))
        
        # Target Rate Value
        lbl_target = tk.Label(form_card, text="Target Rate Value:", font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG)
        lbl_target.pack(anchor=tk.W, pady=(5, 2))
        
        self.rate_var = tk.StringVar(value="1.0000")
        vcmd = (self.register(self._validate_numeric), "%P")
        
        rate_entry_wrap = tk.Frame(form_card, bg="#121214", highlightbackground=BORDER_COLOR, highlightthickness=1)
        rate_entry_wrap.pack(fill=tk.X, pady=(0, 20))
        
        self.entry_rate = tk.Entry(
            rate_entry_wrap, textvariable=self.rate_var, font=("Segoe UI", 10, "bold"),
            bg="#121214", fg=TEXT_COLOR, insertbackground=TEXT_COLOR, 
            bd=0, relief=tk.FLAT, validate="key", validatecommand=vcmd
        )
        self.entry_rate.pack(fill=tk.X, padx=10, pady=6)
        
        # Register Alert Action Button
        self.btn_create = tk.Button(
            form_card, text="Add Alarm Trigger", font=("Segoe UI", 10, "bold"),
            bg=ACCENT_COLOR, fg=TEXT_COLOR, activebackground=ACCENT_HOVER, activeforeground=TEXT_COLOR,
            relief=tk.FLAT, bd=0, padx=10, pady=10, cursor="hand2",
            command=self._add_alarm_trigger
        )
        self.btn_create.pack(fill=tk.X)
        
        # ── Right Column: Active Alarms List ──────────────────────────────────
        list_card = tk.Frame(self, bg=CARD_BG, padx=20, pady=20, highlightbackground=BORDER_COLOR, highlightthickness=1)
        list_card.grid(row=0, column=1, padx=(10, 15), pady=15, sticky="nsew")
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(1, weight=1)  # Expand active list
        
        lbl_list_title = tk.Label(
            list_card, text="Active Alarm Triggers", 
            font=("Segoe UI", 12, "bold"), fg=TEXT_COLOR, bg=CARD_BG
        )
        lbl_list_title.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Custom Canvas-based scrollable container or customized Listbox
        list_wrap = tk.Frame(list_card, bg=CARD_BG)
        list_wrap.grid(row=1, column=0, sticky="nsew")
        list_wrap.columnconfigure(0, weight=1)
        list_wrap.rowconfigure(0, weight=1)
        
        scrollbar = tk.Scrollbar(list_wrap, orient=tk.VERTICAL)
        
        self.alert_listbox = tk.Listbox(
            list_wrap, font=("Segoe UI", 10), bg="#121214", fg=TEXT_COLOR,
            selectbackground=BORDER_COLOR, selectforeground=TEXT_COLOR,
            activestyle="none", bd=0, highlightthickness=0,
            yscrollcommand=scrollbar.set
        )
        
        scrollbar.config(command=self.alert_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.alert_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Delete alarm trigger button
        self.btn_delete = tk.Button(
            list_card, text="Remove Selected Alarm", font=("Segoe UI", 9, "bold"),
            bg="#EF4444", fg=TEXT_COLOR, activebackground="#DC2626", activeforeground=TEXT_COLOR,
            relief=tk.FLAT, bd=0, padx=8, pady=8, cursor="hand2",
            command=self._delete_selected_alarm
        )
        self.btn_delete.grid(row=2, column=0, sticky="ew", pady=(15, 0))
        
        # Fetch active alarms
        self.refresh_alerts_list()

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

    def _on_from_selected(self, event=None):
        val = self.combo_from.get()
        self.from_currency = val.split(" - ")[0]

    def _on_to_selected(self, event=None):
        val = self.combo_to.get()
        self.to_currency = val.split(" - ")[0]

    def _add_alarm_trigger(self):
        """Save a new alarm threshold to SQLite database."""
        from_c = self.from_currency
        to_c = self.to_currency
        cond = self.cond_var.get()
        
        try:
            val_str = self.rate_var.get().strip()
            target_rate = float(val_str)
        except ValueError:
            messagebox.showerror("Validation Error", "Please provide a valid floating-point target rate.", parent=self)
            return
            
        if from_c == to_c:
            messagebox.showerror("Validation Error", "Source and target currencies must be different.", parent=self)
            return
            
        if target_rate <= 0:
            messagebox.showerror("Validation Error", "Target rate must be greater than zero.", parent=self)
            return
            
        # Log to DB
        add_alert(from_c, to_c, target_rate, cond)
        messagebox.showinfo("Success", f"Alert created: Notify when {from_c} to {to_c} goes {cond} {target_rate:.4f}", parent=self)
        
        # Refresh lists
        self.refresh_alerts_list()
        
        # Check alerts immediately in case it triggers with current rates
        self.app.check_rate_alerts()

    def refresh_alerts_list(self):
        """Wipes and loads active alarms from SQLite database."""
        self.alert_listbox.delete(0, tk.END)
        self.alerts_db_cache = get_alerts(active_only=True)
        
        for alert in self.alerts_db_cache:
            cond_sym = "≥" if alert["condition_type"] == "ABOVE" else "≤"
            list_text = f" {alert['from_currency']} ➔ {alert['to_currency']}  (When {cond_sym} {alert['target_rate']:.4f})"
            self.alert_listbox.insert(tk.END, list_text)

    def _delete_selected_alarm(self):
        """Removes the selected alarm trigger index from SQLite."""
        selection = self.alert_listbox.curselection()
        if not selection:
            messagebox.showwarning("Select Alarm", "Please select an alarm from the list first.", parent=self)
            return
            
        index = selection[0]
        alert_item = self.alerts_db_cache[index]
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this rate alarm?", parent=self):
            delete_alert(alert_item["id"])
            self.refresh_alerts_list()
