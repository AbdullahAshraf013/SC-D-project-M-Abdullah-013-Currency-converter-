"""
Custom Analytics View using Tkinter Canvas.
Draws a highly polished, interactive line graph representing historical rates.
Includes horizontal/vertical grids, rate trend statistics, and hover-triggered tooltip.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from config import CARD_BG, TEXT_COLOR, TEXT_MUTED, ACCENT_COLOR, SUCCESS_COLOR, BORDER_COLOR, CURRENCY_DATA
from database.db_manager import get_historical_rates

class ChartsFrame(tk.Frame):
    """
    Analytics tab containing selection triggers and a custom line chart
    drawn directly on standard Tkinter Canvas. No external libraries needed.
    """
    def __init__(self, parent, app_controller):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = app_controller
        
        # State
        self.base_currency = "USD"
        self.target_currency = "EUR"
        
        # Chart Data Coordinates Cache
        self.chart_points = []  # Stores list of dicts: {"x": px, "y": py, "date": date, "rate": rate}
        
        # ── Setup Layout Grid ─────────────────────────────────────────────────
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)  # Canvas expands
        
        # ── Header Selection Controls ─────────────────────────────────────────
        controls = tk.Frame(self, bg=CARD_BG, pady=12, padx=20, highlightbackground=BORDER_COLOR, highlightthickness=1)
        controls.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 0))
        
        # Dropdowns setup
        lbl_pair = tk.Label(
            controls, text="Select Exchange Pair to Analyze:", 
            font=("Segoe UI", 10, "bold"), fg=TEXT_COLOR, bg=CARD_BG
        )
        lbl_pair.pack(side=tk.LEFT, padx=(0, 15))
        
        # Dropdown options
        self.currency_options = [
            f"{code} - {data['name']} ({data['symbol']})" 
            for code, data in CURRENCY_DATA.items()
        ]
        
        # Base combo
        self.combo_base = ttk.Combobox(
            controls, values=self.currency_options, state="readonly", font=("Segoe UI", 10, "bold"), width=22
        )
        self.combo_base.pack(side=tk.LEFT, padx=5)
        self.combo_base.set("USD - US Dollar ($)")
        self.combo_base.bind("<<ComboboxSelected>>", self._on_base_selected)
        
        lbl_to = tk.Label(controls, text="➔", font=("Segoe UI", 10), fg=TEXT_MUTED, bg=CARD_BG)
        lbl_to.pack(side=tk.LEFT, padx=5)
        
        # Target combo
        self.combo_target = ttk.Combobox(
            controls, values=self.currency_options, state="readonly", font=("Segoe UI", 10, "bold"), width=22
        )
        self.combo_target.pack(side=tk.LEFT, padx=5)
        self.combo_target.set("EUR - Euro (€)")
        self.combo_target.bind("<<ComboboxSelected>>", self._on_target_selected)
        
        # ── Visual Stats Summary Sub-header ────────────────────────────────────
        self.stats_lbl = tk.Label(
            controls, text="Loading historical rates...", 
            font=("Segoe UI", 10), fg=SUCCESS_COLOR, bg=CARD_BG
        )
        self.stats_lbl.pack(side=tk.RIGHT, padx=10)
        
        # ── Canvas Chart Component ────────────────────────────────────────────
        canvas_container = tk.Frame(self, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        canvas_container.grid(row=1, column=0, padx=15, pady=15, sticky="nsew")
        canvas_container.columnconfigure(0, weight=1)
        canvas_container.rowconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(
            canvas_container, bg=CARD_BG, bd=0, highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Canvas event bindings
        self.canvas.bind("<Configure>", lambda e: self.draw_chart())
        self.canvas.bind("<Motion>", self._on_canvas_hover)
        self.canvas.bind("<Leave>", self._on_canvas_leave)
        
        # Initial draw call happens implicitly on Configure event, but trigger it
        self.after(200, self.draw_chart)

    def _on_base_selected(self, event=None):
        val = self.combo_base.get()
        self.base_currency = val.split(" - ")[0]
        self.draw_chart()

    def _on_target_selected(self, event=None):
        val = self.combo_target.get()
        self.target_currency = val.split(" - ")[0]
        self.draw_chart()

    # ── Custom Graphics Drawing Engine ───────────────────────────────────────
    def draw_chart(self):
        """
        Calculates screen space mappings, draws grids, scales labels,
        renders the main line graph, and caches coordinates for tooltip hit testing.
        """
        self.canvas.delete("all")
        self.chart_points.clear()
        
        # 1. Geometry Boundaries
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        # Guard if canvas size is negligible (e.g. before initial drawing)
        if w < 100 or h < 100:
            return
            
        margin_left = 60
        margin_right = 30
        margin_top = 40
        margin_bottom = 40
        
        graph_w = w - margin_left - margin_right
        graph_h = h - margin_top - margin_bottom
        
        # 2. Fetch data from local SQLite
        data = get_historical_rates(self.base_currency, self.target_currency, days=30)
        if not data:
            self.canvas.create_text(
                w/2, h/2, text="No historical data available.", 
                font=("Segoe UI", 12), fill=TEXT_MUTED
            )
            self.stats_lbl.config(text="Historical data empty")
            return
            
        rates = [item["rate"] for item in data]
        min_rate = min(rates)
        max_rate = max(rates)
        
        # Calculate statistics
        avg_rate = sum(rates) / len(rates)
        pct_change = ((rates[-1] - rates[0]) / rates[0]) * 100 if rates[0] > 0 else 0
        trend_arrow = "▲" if pct_change >= 0 else "▼"
        color_trend = SUCCESS_COLOR if pct_change >= 0 else "#EF4444"
        
        self.stats_lbl.config(
            text=f"Min: {min_rate:.4f} | Max: {max_rate:.4f} | Change: {trend_arrow} {abs(pct_change):.2f}%",
            fg=color_trend
        )
        
        # Prevent math divide-by-zero boundary error if rates are constant
        rate_diff = (max_rate - min_rate)
        if rate_diff == 0:
            rate_diff = 1.0
            
        # Draw chart title on canvas top-left
        self.canvas.create_text(
            margin_left, 20, text=f"30-Day Historical Trend ({self.base_currency}/{self.target_currency})",
            font=("Segoe UI", 11, "bold"), fill=TEXT_COLOR, anchor="w"
        )
        
        # 3. Draw Grid Lines & Value Labels (Y Axis)
        grid_intervals = 5
        for i in range(grid_intervals + 1):
            # Calculate positions
            y_ratio = i / grid_intervals
            y_pos = margin_top + graph_h - (y_ratio * graph_h)
            rate_val = min_rate + (y_ratio * rate_diff)
            
            # Horizontal lines
            grid_color = "#202026"
            self.canvas.create_line(
                margin_left, y_pos, w - margin_right, y_pos, 
                fill=grid_color, dash=(2, 4)
            )
            
            # Y Labels
            self.canvas.create_text(
                margin_left - 10, y_pos, text=f"{rate_val:.4f}", 
                font=("Segoe UI", 8), fill=TEXT_MUTED, anchor="e"
            )
            
        # 4. Map Coordinates and Draw Main Curve
        points = []
        n = len(data)
        for i, item in enumerate(data):
            x_ratio = i / (n - 1) if n > 1 else 0.5
            x_pos = margin_left + (x_ratio * graph_w)
            
            y_ratio = (item["rate"] - min_rate) / rate_diff
            y_pos = margin_top + graph_h - (y_ratio * graph_h)
            
            points.append((x_pos, y_pos))
            
            # Cache for mouse hover logic
            self.chart_points.append({
                "x": x_pos, "y": y_pos, 
                "date": item["date"], "rate": item["rate"]
            })
            
        # Draw Filled Shading under the curve
        if len(points) > 1:
            shade_poly = [
                (margin_left, margin_top + graph_h),  # bottom left start
                *points,                              # line path
                (points[-1][0], margin_top + graph_h) # bottom right end
            ]
            # Flatten array
            flat_poly = [coord for pt in shade_poly for coord in pt]
            self.canvas.create_polygon(
                flat_poly, fill="#1B1E32", outline=""
            )
            
            # Draw Core Line
            flat_points = [coord for pt in points for coord in pt]
            self.canvas.create_line(
                flat_points, fill=ACCENT_COLOR, width=3, capstyle=tk.ROUND, joinstyle=tk.ROUND
            )
            
        # 5. Draw X Axis Labels (Dates for 0th, middle, and last indices)
        date_indices = [0, n // 2, n - 1]
        for idx in date_indices:
            if idx < len(data):
                pt = self.chart_points[idx]
                try:
                    # Re-format date string to look nicer
                    date_obj = datetime.strptime(pt["date"], "%Y-%m-%d")
                    label_str = date_obj.strftime("%b %d")
                except:
                    label_str = pt["date"]
                    
                self.canvas.create_text(
                    pt["x"], margin_top + graph_h + 15, text=label_str,
                    font=("Segoe UI", 8), fill=TEXT_MUTED, anchor="n"
                )

    # ── Interactive Hover Tooltip ──────────────────────────────────────────
    def _on_canvas_hover(self, event):
        """Finds closest point, renders marker dot and tooltip details."""
        if not self.chart_points:
            return
            
        # Find closest point by Euclidean distance (X axis bias)
        mx, my = event.x, event.y
        closest = min(self.chart_points, key=lambda pt: abs(pt["x"] - mx))
        
        # Limit trigger radius to 35 pixels
        if abs(closest["x"] - mx) > 35:
            self._on_canvas_leave()
            return
            
        # Clear previous dynamic elements
        self.canvas.delete("hover_layer")
        
        # 1. Render Hover Dot Marker
        self.canvas.create_oval(
            closest["x"] - 6, closest["y"] - 6, 
            closest["x"] + 6, closest["y"] + 6,
            fill=SUCCESS_COLOR, outline=CARD_BG, width=2, tags="hover_layer"
        )
        
        # 2. Render Vertical tracking line
        self.canvas.create_line(
            closest["x"], closest["y"] + 6, 
            closest["x"], self.canvas.winfo_height() - 40,
            fill="#33333E", dash=(2, 2), tags="hover_layer"
        )
        
        # 3. Tooltip Positioning
        tt_w = 120
        tt_h = 45
        
        tt_x = closest["x"] + 10
        tt_y = closest["y"] - 50
        
        # Boundaries adjustment to avoid clip-offs
        if tt_x + tt_w > self.canvas.winfo_width():
            tt_x = closest["x"] - tt_w - 10
        if tt_y < 5:
            tt_y = closest["y"] + 10
            
        # Render Tooltip Card Box
        self.canvas.create_rectangle(
            tt_x, tt_y, tt_x + tt_w, tt_y + tt_h,
            fill="#121214", outline=BORDER_COLOR, width=1, tags="hover_layer"
        )
        
        # Format date for tooltip
        try:
            date_obj = datetime.strptime(closest["date"], "%Y-%m-%d")
            date_str = date_obj.strftime("%d-%b-%Y")
        except:
            date_str = closest["date"]
            
        # Tooltip text
        self.canvas.create_text(
            tt_x + 8, tt_y + 8, text=date_str,
            font=("Segoe UI", 8, "bold"), fill=TEXT_MUTED, anchor="w", tags="hover_layer"
        )
        self.canvas.create_text(
            tt_x + 8, tt_y + 25, text=f"Rate: {closest['rate']:.4f}",
            font=("Segoe UI", 9, "bold"), fill=TEXT_COLOR, anchor="w", tags="hover_layer"
        )

    def _on_canvas_leave(self, event=None):
        """Clears interactive overlays when mouse leaves canvas boundaries."""
        self.canvas.delete("hover_layer")
