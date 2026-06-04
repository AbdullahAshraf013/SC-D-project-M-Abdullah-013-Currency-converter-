"""
Configuration settings, global constants, style rules, and slide details
for the Currency Converter application.
"""

import os

# ── Project Directory Paths ──────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "currency_app.db")

# Ensure subfolders exist
os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "api"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "ui"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "tests"), exist_ok=True)


# ── Color Palette (Modern Dark / Slate Purple Theme) ─────────────────────────
BG_COLOR = "#121214"         # Deep charcoal dark background
CARD_BG = "#1A1A1E"          # Elevated container dark slate
CARD_HOVER = "#24242A"       # Highlighted card surface
ACCENT_COLOR = "#6366F1"     # Indigo accent (Primary buttons, active tabs)
ACCENT_HOVER = "#4F46E5"     # Darker indigo for hovers
TEXT_COLOR = "#F3F4F6"       # Crisp off-white primary text
TEXT_MUTED = "#9CA3AF"       # Cool grey secondary text
BORDER_COLOR = "#2D2D34"     # Subtle border color
SUCCESS_COLOR = "#10B981"    # Mint green
ERROR_COLOR = "#EF4444"      # Crimson red
WARNING_COLOR = "#F59E0B"    # Amber orange

# ── Fonts ───────────────────────────────────────────────────────────────────
FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_HEADER = ("Segoe UI", 14, "bold")
FONT_LABEL_BOLD = ("Segoe UI", 11, "bold")
FONT_BODY = ("Segoe UI", 11, "normal")
FONT_SMALL = ("Segoe UI", 9, "normal")

# ── Supported Currencies and Flags / Symbols ────────────────────────────────
CURRENCY_DATA = {
    "USD": {"name": "US Dollar", "symbol": "$"},
    "EUR": {"name": "Euro", "symbol": "€"},
    "GBP": {"name": "British Pound", "symbol": "£"},
    "PKR": {"name": "Pakistani Rupee", "symbol": "₨"},
    "INR": {"name": "Indian Rupee", "symbol": "₹"},
    "CAD": {"name": "Canadian Dollar", "symbol": "$"},
    "AUD": {"name": "Australian Dollar", "symbol": "$"},
    "JPY": {"name": "Japanese Yen", "symbol": "¥"},
    "CNY": {"name": "Chinese Yuan", "symbol": "¥"},
    "AED": {"name": "UAE Dirham", "symbol": "د.إ"},
    "SAR": {"name": "Saudi Riyal", "symbol": "ر.س"},
    "CHF": {"name": "Swiss Franc", "symbol": "Fr"},
    "NZD": {"name": "New Zealand Dollar", "symbol": "$"},
    "SGD": {"name": "Singapore Dollar", "symbol": "$"},
    "HKD": {"name": "Hong Kong Dollar", "symbol": "$"},
    "ZAR": {"name": "South African Rand", "symbol": "R"},
    "TRY": {"name": "Turkish Lira", "symbol": "₺"},
    "KRW": {"name": "South Korean Won", "symbol": "₩"},
    "BRL": {"name": "Brazilian Real", "symbol": "R$"},
    "MXN": {"name": "Mexican Peso", "symbol": "$"},
}

DEFAULT_CURRENCIES = list(CURRENCY_DATA.keys())

# ── Presentation Slides Contents ─────────────────────────────────────────────
SLIDE_DATA = [
    {
        "title": "CURRENCY PULSE\nAdvanced Analytics & Converter",
        "subtitle": "Object Oriented Programming Final Project Presentation",
        "bullets": [
            "Technology Stack: Python 3, Tkinter Desktop Framework, SQLite3",
            "Designed by: Shahzeb & Team",
            "Key Objective: Delivering a high-fidelity dashboard that replaces old legacy management structures with real-time analytical capabilities."
        ]
    },
    {
        "title": "Project Scope & Design Philosophy",
        "subtitle": "Why this isn't just another standard CLI converter",
        "bullets": [
            "Real-time Synchronisation: Self-healing background sync with live exchange API.",
            "Local Offline Persistence: Integrated SQLite DB caching ensures full application functionality even without internet connection.",
            "Interactive Visuals: Smooth analytical line charts rendered natively using a custom-engineered Tkinter Canvas engine (zero matplotlib required).",
            "Elegant UX: Autocomplete search lists, rate alarms, and immediate conversions on typing."
        ]
    },
    {
        "title": "Software Architecture",
        "subtitle": "Clean Code & Design Patterns",
        "bullets": [
            "Model-View-Controller (MVC) separation ensures decoupled maintenance.",
            "Threaded API Services keep the main Tkinter UI thread responsive during data fetch tasks.",
            "Helper Utilities manage input string sanitization, input boundary limits, and decimal accuracy.",
            "Unit tested using Python Pytest for verification."
        ]
    },
    {
        "title": "Robust Exception Handling",
        "subtitle": "Guarding against real-world execution failure modes",
        "bullets": [
            "Network Faults: Graceful failover to offline cached rates in SQLite DB with persistent status bar notification.",
            "User Entry Errors: Strict keyboard entry validation, blocking invalid characters, and catching divide-by-zero occurrences.",
            "Database Corruption: Auto-rebuilding empty sqlite tables and applying transactional rollbacks on integrity errors."
        ]
    },
    {
        "title": "Core Technical Features Demo",
        "subtitle": "Highlights of the implementation",
        "bullets": [
            "Tab 1: Live Conversion Dashboard (with interactive search, swap & rapid response text inputs)",
            "Tab 2: Analytics Trend (visualizing rate volatility with Canvas line graphs & tooltip highlights)",
            "Tab 3: Grid Compare Matrix (converting a base amount into multiple major currencies instantly)",
            "Tab 4: Rate Alarm Center (polling alerts, showing alerts triggers)"
        ]
    }
]
