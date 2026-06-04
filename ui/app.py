"""
Main Window Controller (ui/app.py) for the Currency Converter desktop application.
Establishes the main grid layouts, sidebar navigation buttons with active states,
and coordinates the background threads for fetching live rates.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime

from config import (
    BG_COLOR, CARD_BG, TEXT_COLOR, TEXT_MUTED, ACCENT_COLOR, 
    SUCCESS_COLOR, WARNING_COLOR, BORDER_COLOR
)
from api.exchange_api import fetch_live_rates
from database.db_manager import get_cached_rates, get_alerts, deactivate_alert
from ui.dashboard import DashboardFrame
from ui.charts import ChartsFrame
from ui.comparison import ComparisonFrame
from ui.alerts import AlertsFrame
from ui.presentation import PresentationFrame

class MainApp(tk.Tk):
    """
    Main application shell implementing sidebar navigation and coordinating
    threading, database caching, and rate checking events.
    """
    def __init__(self):
        super().__init__()
        
        self.title("Currency Pulse — Desktop Dashboard")
        self.configure(bg=BG_COLOR)
        
        # High DPI awareness scaling on Windows
        try:
            self.tk.call('tk', 'scaling', 1.33)
        except Exception:
            pass
            
        # Exchange Rates State Cache (loaded from DB first, updated by API thread)
        self.exchange_rates = {}
        self.last_updated_str = "Loading..."
        self.connection_status = "Syncing..."
        
        # ── Setup Decoupled Base Grids ────────────────────────────────────────
        self.columnconfigure(0, weight=0)  # Sidebar: fixed width
        self.columnconfigure(1, weight=1)  # Content view: occupies remainder
        self.rowconfigure(0, weight=1)
        
        # ── 1. Create Navigation Sidebar ─────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=CARD_BG, width=220, highlightbackground=BORDER_COLOR, highlightthickness=1)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)  # Force width limit
        
        # App Title Logo in Sidebar
        self.logo_lbl = tk.Label(
            self.sidebar, text="CURRENCY\nPULSE", 
            font=("Segoe UI", 16, "bold"), fg=ACCENT_COLOR, bg=CARD_BG, justify=tk.LEFT
        )
        self.logo_lbl.pack(padx=20, pady=(30, 20), anchor=tk.W)
        
        # Sync Status Indicator Dot
        self.status_frame = tk.Frame(self.sidebar, bg=CARD_BG)
        self.status_frame.pack(padx=20, pady=(0, 30), anchor=tk.W)
        
        self.status_dot = tk.Label(
            self.status_frame, text="●", font=("Segoe UI", 12), fg=WARNING_COLOR, bg=CARD_BG
        )
        self.status_dot.pack(side=tk.LEFT)
        
        self.status_text = tk.Label(
            self.status_frame, text="Loading DB Rates", font=("Segoe UI", 9, "bold"), fg=TEXT_MUTED, bg=CARD_BG
        )
        self.status_text.pack(side=tk.LEFT, padx=(5, 0))
        
        # Sidebar navigation buttons container
        self.nav_buttons = {}
        self.active_tab = None
        self._build_sidebar_menu()
        
        # ── 2. Create Content Surface Container ──────────────────────────────
        self.content_container = tk.Frame(self, bg=BG_COLOR)
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.columnconfigure(0, weight=1)
        self.content_container.rowconfigure(0, weight=1)
        
        # Instantiate frames into dictionary
        self.frames = {}
        for FrameClass in (DashboardFrame, ChartsFrame, ComparisonFrame, AlertsFrame, PresentationFrame):
            name = FrameClass.__name__.replace("Frame", "")
            frame = FrameClass(parent=self.content_container, app_controller=self)
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
            # Hide initially
            frame.grid_remove()
            
        # ── 3. Start Database Initialization and Sync Workers ───────────────
        self._load_local_db_cache()
        self.switch_tab("Dashboard")
        
        # Run live rate updates in a non-blocking background worker thread
        self.after(500, self._start_rate_sync_thread)

    # ── Sidebar Navigation Core ──────────────────────────────────────────────
    def _build_sidebar_menu(self):
        """Generates list of custom buttons for navigation."""
        menu_items = [
            ("Dashboard", "Dashboard"),
            ("Charts", "Historical Analytics"),
            ("Comparison", "Comparison Matrix"),
            ("Alerts", "Rate Alarms"),
            ("Presentation", "Project Slideshow"),
        ]
        
        for tab_id, display_name in menu_items:
            btn = tk.Button(
                self.sidebar, text=f"  {display_name}", font=("Segoe UI", 10, "bold"),
                bg=CARD_BG, fg=TEXT_MUTED, activebackground=BG_COLOR, activeforeground=TEXT_COLOR,
                relief=tk.FLAT, bd=0, height=2, anchor=tk.W, cursor="hand2",
                command=lambda tid=tab_id: self.switch_tab(tid)
            )
            btn.pack(fill=tk.X, padx=10, pady=4)
            
            # Hover bindings for visual responsive effects
            btn.bind("<Enter>", lambda e, b=btn: self._on_nav_hover(b, True))
            btn.bind("<Leave>", lambda e, b=btn: self._on_nav_hover(b, False))
            
            self.nav_buttons[tab_id] = btn

    def _on_nav_hover(self, btn, entering):
        """Sets minor button color highlights on mouse hover."""
        if btn["state"] == tk.DISABLED:
            # Active selected button is disabled so it stays highlighted
            return
        if entering:
            btn.config(bg="#1E1E24", fg=TEXT_COLOR)
        else:
            btn.config(bg=CARD_BG, fg=TEXT_MUTED)

    def switch_tab(self, tab_id):
        """Hides the current visible panel and displays the target frame."""
        if self.active_tab == tab_id:
            return
            
        # Hide current frame if exists
        if self.active_tab:
            current_frame = self.frames[self.active_tab]
            current_frame.grid_remove()
            self.nav_buttons[self.active_tab].config(state=tk.NORMAL, bg=CARD_BG, fg=TEXT_MUTED)
            
        # Set new active panel
        self.active_tab = tab_id
        target_frame = self.frames[tab_id]
        target_frame.grid()
        
        # Mark navigation button as active/disabled
        self.nav_buttons[tab_id].config(state=tk.DISABLED, bg=ACCENT_COLOR, fg=TEXT_COLOR)
        
        # Panel-specific refresh events
        if tab_id == "Charts":
            target_frame.draw_chart()
        elif tab_id == "Comparison":
            target_frame.refresh_matrix()
        elif tab_id == "Alerts":
            target_frame.refresh_alerts_list()

    # ── Database Cache Initialization ────────────────────────────────────────
    def _load_local_db_cache(self):
        """Read initial rates from local sqlite database cache to support instant loading."""
        cached_rates, last_upd = get_cached_rates()
        if cached_rates:
            self.exchange_rates = cached_rates
            self.last_updated_str = last_upd
            self.status_text.config(text="Cached Rates Ready")
            self.status_dot.config(fg=WARNING_COLOR)
            
            # Update views
            self.frames["Dashboard"].update_conversion_display()

    # ── Asynchronous Sync Thread Manager ─────────────────────────────────────
    def _start_rate_sync_thread(self):
        """Creates and launches the background daemon thread worker."""
        worker = threading.Thread(target=self._sync_rates_worker, daemon=True)
        worker.start()

    def _sync_rates_worker(self):
        """Background routine running live HTTP sync calls periodically."""
        while True:
            print("[Sync Worker] Checking for live rates updates...")
            success, msg, rates = fetch_live_rates()
            
            # Post updates safely into the Tkinter Main Thread event loop
            self.after(0, self._handle_sync_result, success, msg, rates)
            
            # Poll server once every 60 seconds
            time.sleep(60)

    def _handle_sync_result(self, success, msg, rates):
        """Applies new rates, triggers alerts checks, and updates UI status labels."""
        if success:
            self.exchange_rates = rates
            self.last_updated_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.status_text.config(text="Live Connection")
            self.status_dot.config(fg=SUCCESS_COLOR)
        else:
            self.status_text.config(text="Offline Mode")
            self.status_dot.config(fg=ERROR_COLOR)
            
        # Re-calc conversion output on the dashboard if rates changed
        self.frames["Dashboard"].update_conversion_display()
        
        # Check alerts threshold conditions
        self.check_rate_alerts()

    # ── Alert Trigger Verification ──────────────────────────────────────────
    def check_rate_alerts(self):
        """
        Compare current rates against user set target alarms,
        trigger popups and deactivate triggered alerts to prevent looping popups.
        """
        if not self.exchange_rates:
            return
            
        active_alerts = get_alerts(active_only=True)
        rates = self.exchange_rates
        
        for alert in active_alerts:
            from_c = alert["from_currency"]
            to_c = alert["to_currency"]
            
            if from_c in rates and to_c in rates:
                # Calculate relative rate
                rel_rate = rates[to_c] / rates[from_c]
                target_rate = alert["target_rate"]
                cond = alert["condition_type"]
                
                triggered = False
                if cond == "ABOVE" and rel_rate >= target_rate:
                    triggered = True
                elif cond == "BELOW" and rel_rate <= target_rate:
                    triggered = True
                    
                if triggered:
                    # Deactivate in database first so it won't repeat
                    deactivate_alert(alert["id"])
                    
                    # Show visual alert pop-up (Run after a small delay to prevent blocking the UI loop)
                    cond_sym = "above" if cond == "ABOVE" else "below"
                    self.after(100, lambda f=from_c, t=to_c, r=rel_rate, c=cond_sym, tg=target_rate: 
                        messagebox.showinfo(
                            "Rate Alarm Triggered! 🚨",
                            f"Exchange Rate for {f} ➔ {t} has gone {c} your target limit!\n\n"
                            f"Target Rate: {tg:.4f}\n"
                            f"Current Rate: {r:.4f}",
                            parent=self
                        )
                    )
                    
                    # Refresh alerts panel list if visible
                    if self.active_tab == "Alerts":
                        self.frames["Alerts"].refresh_alerts_list()

    def refresh_history_views(self):
        """Hook called when conversion logging happens (can connect to other dashboards)."""
        pass
