"""
Presentation View for display of interactive slides inside the Tkinter UI.
Allows step-by-step review of project objectives, scope, architecture,
and robust design implementations to impress during submission.
"""

import tkinter as tk
from config import CARD_BG, TEXT_COLOR, TEXT_MUTED, ACCENT_COLOR, ACCENT_HOVER, SLIDE_DATA

class PresentationFrame(tk.Frame):
    """
    Project slides component, creating an embedded interactive slideshow
    to present the application right from within the Tkinter window.
    """
    def __init__(self, parent, app_controller):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = app_controller
        self.slide_index = 0
        
        # ── Setup Layout Grid ─────────────────────────────────────────────────
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)  # Slide content expands
        self.rowconfigure(1, weight=0)  # Footer navigation strip
        
        # ── Main Slide Display Surface ────────────────────────────────────────
        self.slide_card = tk.Frame(
            self, bg=CARD_BG, padx=40, pady=40, 
            highlightbackground="#2D2D34", highlightthickness=1
        )
        self.slide_card.grid(row=0, column=0, padx=40, pady=(40, 20), sticky="nsew")
        self.slide_card.columnconfigure(0, weight=1)
        
        # Elements to redraw on slide change
        self.title_lbl = tk.Label(
            self.slide_card, text="", font=("Segoe UI", 22, "bold"), 
            fg=ACCENT_COLOR, bg=CARD_BG, justify=tk.CENTER, wraplength=700
        )
        self.title_lbl.pack(pady=(10, 10))
        
        self.subtitle_lbl = tk.Label(
            self.slide_card, text="", font=("Segoe UI", 12, "italic"), 
            fg=TEXT_MUTED, bg=CARD_BG, justify=tk.CENTER, wraplength=700
        )
        self.subtitle_lbl.pack(pady=(0, 25))
        
        # Separator line
        self.sep_line = tk.Frame(self.slide_card, height=2, bg="#33333C")
        self.sep_line.pack(fill=tk.X, pady=(0, 25))
        
        # Container for bullet points
        self.bullets_container = tk.Frame(self.slide_card, bg=CARD_BG)
        self.bullets_container.pack(fill=tk.BOTH, expand=True)
        
        self.active_bullet_labels = []

        # ── Footer Navigation Strip ──────────────────────────────────────────
        nav_strip = tk.Frame(self, bg=parent.cget("bg"))
        nav_strip.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 30))
        
        # Prev Button
        self.btn_prev = tk.Button(
            nav_strip, text="◀  Previous Slide", font=("Segoe UI", 10, "bold"),
            bg=CARD_BG, fg=TEXT_COLOR, activebackground=ACCENT_COLOR, activeforeground=TEXT_COLOR,
            relief=tk.FLAT, bd=0, padx=20, pady=8, cursor="hand2",
            highlightbackground="#2D2D34", highlightthickness=1,
            command=self._prev_slide
        )
        self.btn_prev.pack(side=tk.LEFT)
        
        # Index Label (Middle)
        self.lbl_index = tk.Label(
            nav_strip, text="Slide 1 of 5", font=("Segoe UI", 10, "bold"),
            fg=TEXT_MUTED, bg=parent.cget("bg")
        )
        self.lbl_index.pack(side=tk.LEFT, expand=True)
        
        # Next Button
        self.btn_next = tk.Button(
            nav_strip, text="Next Slide  ▶", font=("Segoe UI", 10, "bold"),
            bg=CARD_BG, fg=TEXT_COLOR, activebackground=ACCENT_COLOR, activeforeground=TEXT_COLOR,
            relief=tk.FLAT, bd=0, padx=20, pady=8, cursor="hand2",
            highlightbackground="#2D2D34", highlightthickness=1,
            command=self._next_slide
        )
        self.btn_next.pack(side=tk.RIGHT)
        
        # Bind arrow keys for slide navigation if focused
        self.bind_all("<Left>", lambda e: self._prev_slide())
        self.bind_all("<Right>", lambda e: self._next_slide())
        
        # Load first slide
        self.update_slide()

    def update_slide(self):
        """Redraws the title, subtitle, bullets and updates navigation states."""
        slide = SLIDE_DATA[self.slide_index]
        
        # 1. Update Headings
        self.title_lbl.config(text=slide["title"])
        self.subtitle_lbl.config(text=slide["subtitle"])
        
        # 2. Rebuild Bullet Points
        for lbl in self.active_bullet_labels:
            lbl.destroy()
        self.active_bullet_labels.clear()
        
        for bullet_text in slide["bullets"]:
            bullet_frame = tk.Frame(self.bullets_container, bg=CARD_BG)
            bullet_frame.pack(fill=tk.X, anchor=tk.W, pady=8)
            self.active_bullet_labels.append(bullet_frame)
            
            # Bullet marker
            dot = tk.Label(
                bullet_frame, text="•", font=("Segoe UI", 16, "bold"),
                fg=ACCENT_COLOR, bg=CARD_BG
            )
            dot.pack(side=tk.LEFT, anchor=tk.N, padx=(10, 10))
            
            # Content text (with wrap configuration to fit cards)
            txt = tk.Label(
                bullet_frame, text=bullet_text, font=("Segoe UI", 11),
                fg=TEXT_COLOR, bg=CARD_BG, justify=tk.LEFT, anchor="w",
                wraplength=620
            )
            txt.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
        # 3. Update Nav Status Controls
        self.lbl_index.config(text=f"Slide {self.slide_index + 1} of {len(SLIDE_DATA)}")
        
        # Enable/Disable triggers at boundaries
        if self.slide_index == 0:
            self.btn_prev.config(state=tk.DISABLED, bg="#16161a", fg="#4d4d54")
        else:
            self.btn_prev.config(state=tk.NORMAL, bg=CARD_BG, fg=TEXT_COLOR)
            
        if self.slide_index == len(SLIDE_DATA) - 1:
            self.btn_next.config(text="Finish Presentation", bg=ACCENT_COLOR)
        else:
            self.btn_next.config(text="Next Slide  ▶", bg=CARD_BG)

    def _next_slide(self):
        """Navigate forward with loop boundaries limit check."""
        if self.slide_index < len(SLIDE_DATA) - 1:
            self.slide_index += 1
            self.update_slide()
        else:
            # If they hit finish, maybe switch back to Dashboard!
            self.app.switch_tab("Dashboard")

    def _prev_slide(self):
        """Navigate backward with loop boundaries limit check."""
        if self.slide_index > 0:
            self.slide_index -= 1
            self.update_slide()
