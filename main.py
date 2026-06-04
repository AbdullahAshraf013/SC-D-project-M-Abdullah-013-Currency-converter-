"""
Main entry point for the Currency Converter application.
Ensures dependencies, initializes the local database cache,
and launches the MainApp controller centered on the user's screen.
"""

import sys
import os

# ── Ensure project root is on sys.path ────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

def verify_system_requirements():
    """Verify that Python standard library modules required are accessible."""
    required_modules = ["tkinter", "sqlite3", "urllib.request", "threading", "json"]
    missing = []
    
    for mod in required_modules:
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
            
    if missing:
        print("=" * 60)
        print("CRITICAL: Python is missing standard library modules needed:")
        print(f"  Missing: {', '.join(missing)}")
        print("Please check your Python installation.")
        print("=" * 60)
        return False
    return True

def main():
    # Verify environment
    if not verify_system_requirements():
        sys.exit(1)
        
    print("[Currency Pulse] Booting database subsystem...")
    # Initialize SQLite database schema
    from database.db_manager import init_db
    try:
        init_db()
    except Exception as e:
        print(f"[Boot Error] Failed to initialize database: {e}")
        sys.exit(1)
        
    print("[Currency Pulse] Launching Graphic User Interface...")
    from ui.app import MainApp
    
    # Run application
    app = MainApp()
    
    # Centre window on screen (980x640 is a perfect grid dimension for dashboard + sidebar)
    app.update_idletasks()
    w, h = 980, 640
    sw = app.winfo_screenwidth()
    sh = app.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    
    app.geometry(f"{w}x{h}+{x}+{y}")
    app.resizable(False, False)  # Keep window size static for layout consistency
    
    try:
        app.mainloop()
    except Exception as e:
        print(f"[Execution Error] Application crashed unexpectedly: {e}")

if __name__ == "__main__":
    main()
