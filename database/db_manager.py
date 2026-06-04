"""
SQLite Database Manager for Currency Converter app.
Handles caching of exchange rates, transaction logs, custom rate alerts,
and pre-seeded historical exchange rates for canvas charts.
"""

import sqlite3
import os
from datetime import datetime, timedelta
import random
from config import DB_PATH, DEFAULT_CURRENCIES

def get_db_connection():
    """Establish a connection to the SQLite database with dict factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables and seed initial historical and cache data if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Cached Rates (Live values cache)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cached_rates (
            currency TEXT PRIMARY KEY,
            rate REAL NOT NULL,
            last_updated TEXT NOT NULL
        )
    """)

    # 2. Conversion Log
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversion_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_currency TEXT NOT NULL,
            to_currency TEXT NOT NULL,
            from_amount REAL NOT NULL,
            to_amount REAL NOT NULL,
            rate REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    # 3. Rate Alarms
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rate_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_currency TEXT NOT NULL,
            to_currency TEXT NOT NULL,
            target_rate REAL NOT NULL,
            condition_type TEXT NOT NULL, -- 'ABOVE' or 'BELOW'
            is_active INTEGER DEFAULT 1
        )
    """)

    # 4. Historical Rates (for Charting)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historical_rates (
            date_str TEXT NOT NULL,
            from_currency TEXT NOT NULL,
            to_currency TEXT NOT NULL,
            rate REAL NOT NULL,
            PRIMARY KEY (date_str, from_currency, to_currency)
        )
    """)

    conn.commit()

    # ── Seeding Cached Rates (Fallback if API is unreachable) ─────────────────
    cursor.execute("SELECT COUNT(*) FROM cached_rates")
    if cursor.fetchone()[0] == 0:
        # Standard default conversion rates (Base USD)
        default_rates = {
            "USD": 1.0, "EUR": 0.92, "GBP": 0.79, "PKR": 278.50, "INR": 83.35,
            "CAD": 1.37, "AUD": 1.51, "JPY": 156.40, "CNY": 7.24, "AED": 3.67,
            "SAR": 3.75, "CHF": 0.90, "NZD": 1.63, "SGD": 1.35, "HKD": 7.82,
            "ZAR": 18.80, "TRY": 32.20, "KRW": 1375.0, "BRL": 5.15, "MXN": 16.70
        }
        now_str = datetime.now().isoformat()
        for curr, rate in default_rates.items():
            cursor.execute(
                "INSERT INTO cached_rates (currency, rate, last_updated) VALUES (?, ?, ?)",
                (curr, rate, now_str)
            )
        conn.commit()

    # ── Seeding Historical Rates (30 days of data for charts) ──────────────────
    cursor.execute("SELECT COUNT(*) FROM historical_rates")
    if cursor.fetchone()[0] == 0:
        base_rates = {
            "EUR": 0.92, "GBP": 0.79, "PKR": 278.50, "INR": 83.35, "CAD": 1.37,
            "AUD": 1.51, "JPY": 156.40, "CNY": 7.24, "AED": 3.67, "SAR": 3.75,
            "CHF": 0.90, "NZD": 1.63, "SGD": 1.35, "HKD": 7.82, "ZAR": 18.80,
            "TRY": 32.20, "KRW": 1375.0, "BRL": 5.15, "MXN": 16.70
        }
        
        # Populate USD as base rates
        for curr, base_rate in base_rates.items():
            # Seed 30 days backward
            for i in range(30, -1, -1):
                date_val = datetime.now() - timedelta(days=i)
                date_str = date_val.strftime("%Y-%m-%d")
                
                # Create a small realistic variance
                # Using a repeatable seed based on currency name and day index to keep it stable
                random.seed(curr + str(i))
                variance = random.uniform(-0.02, 0.02) * base_rate
                rate = round(base_rate + variance, 4)
                
                cursor.execute(
                    "INSERT OR IGNORE INTO historical_rates (date_str, from_currency, to_currency, rate) VALUES (?, ?, ?, ?)",
                    (date_str, 'USD', curr, rate)
                )
                
                # Reverse rate (e.g. PKR to USD)
                cursor.execute(
                    "INSERT OR IGNORE INTO historical_rates (date_str, from_currency, to_currency, rate) VALUES (?, ?, ?, ?)",
                    (date_str, curr, 'USD', round(1.0 / rate, 6))
                )
        conn.commit()

    conn.close()

# ── API Rate Caching ─────────────────────────────────────────────────────────
def update_cached_rates(rates_dict):
    """Save newly fetched API rates into SQLite cache."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().isoformat()
    try:
        for curr, rate in rates_dict.items():
            if curr in DEFAULT_CURRENCIES:
                cursor.execute("""
                    INSERT OR REPLACE INTO cached_rates (currency, rate, last_updated)
                    VALUES (?, ?, ?)
                """, (curr, rate, now_str))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to update cached rates: {e}")
    finally:
        conn.close()

def get_cached_rates():
    """Retrieve all rates from the SQLite cache."""
    conn = get_db_connection()
    cursor = conn.cursor()
    rates = {}
    last_updated = "Never"
    try:
        cursor.execute("SELECT currency, rate, last_updated FROM cached_rates")
        rows = cursor.fetchall()
        for r in rows:
            rates[r['currency']] = r['rate']
            last_updated = r['last_updated']
    except sqlite3.Error as e:
        print(f"[DB Error] Failed to retrieve cached rates: {e}")
    finally:
        conn.close()
    return rates, last_updated

# ── Conversion History Queries ───────────────────────────────────────────────
def log_conversion(from_curr, to_curr, from_amt, to_amt, rate):
    """Insert a record into the conversion history ledger."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute("""
            INSERT INTO conversion_history (from_currency, to_currency, from_amount, to_amount, rate, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (from_curr, to_curr, from_amt, to_amt, rate, now_str))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to log conversion: {e}")
    finally:
        conn.close()

def get_conversion_history(limit=25):
    """Fetch the latest conversion log records."""
    conn = get_db_connection()
    cursor = conn.cursor()
    history = []
    try:
        cursor.execute("""
            SELECT id, from_currency, to_currency, from_amount, to_amount, rate, timestamp
            FROM conversion_history
            ORDER BY id DESC LIMIT ?
        """, (limit,))
        history = [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"[DB Error] Failed to get conversion history: {e}")
    finally:
        conn.close()
    return history

def clear_conversion_history():
    """Wipe all logs from conversion_history."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM conversion_history")
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to clear history: {e}")
    finally:
        conn.close()

# ── Rate Alarms (Alerts) ─────────────────────────────────────────────────────
def add_alert(from_curr, to_curr, target_rate, condition_type):
    """Create a new custom exchange rate alert threshold."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO rate_alerts (from_currency, to_currency, target_rate, condition_type)
            VALUES (?, ?, ?, ?)
        """, (from_curr, to_curr, target_rate, condition_type))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to add alert: {e}")
    finally:
        conn.close()

def get_alerts(active_only=True):
    """Retrieve list of set alerts."""
    conn = get_db_connection()
    cursor = conn.cursor()
    alerts = []
    try:
        if active_only:
            cursor.execute("SELECT id, from_currency, to_currency, target_rate, condition_type, is_active FROM rate_alerts WHERE is_active = 1")
        else:
            cursor.execute("SELECT id, from_currency, to_currency, target_rate, condition_type, is_active FROM rate_alerts")
        alerts = [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"[DB Error] Failed to fetch alerts: {e}")
    finally:
        conn.close()
    return alerts

def deactivate_alert(alert_id):
    """Deactivate an alert by ID (so it won't fire repeatedly)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE rate_alerts SET is_active = 0 WHERE id = ?", (alert_id,))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to deactivate alert: {e}")
    finally:
        conn.close()

def delete_alert(alert_id):
    """Remove alert query completely."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM rate_alerts WHERE id = ?", (alert_id,))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to delete alert: {e}")
    finally:
        conn.close()

# ── Historical Rates Fetching ────────────────────────────────────────────────
def save_historical_rate(date_str, from_curr, to_curr, rate):
    """Store historical record (used for filling live values back-dated)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO historical_rates (date_str, from_currency, to_currency, rate)
            VALUES (?, ?, ?, ?)
        """, (date_str, from_curr, to_curr, rate))
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[DB Error] Failed to save historical rate: {e}")
    finally:
        conn.close()

def get_historical_rates(from_curr, to_curr, days=30):
    """
    Fetch historical rates for the requested currency pair.
    Resolves relative rates via USD base conversions if specific pairs don't exist.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    history = []
    
    try:
        # Check if direct link exists
        cursor.execute("""
            SELECT date_str, rate FROM historical_rates 
            WHERE from_currency = ? AND to_currency = ? 
            ORDER BY date_str DESC LIMIT ?
        """, (from_curr, to_curr, days))
        rows = cursor.fetchall()
        
        if len(rows) >= 5:
            # We have direct history cached
            history = [{"date": r["date_str"], "rate": r["rate"]} for r in rows]
        else:
            # Calculate via USD base:
            # Rate A to B = Rate(USD -> B) / Rate(USD -> A)
            # Fetch USD -> to_curr and USD -> from_curr
            cursor.execute("""
                SELECT t1.date_str, (t1.rate / t2.rate) as calculated_rate
                FROM historical_rates t1
                JOIN historical_rates t2 ON t1.date_str = t2.date_str
                WHERE t1.from_currency = 'USD' AND t1.to_currency = ?
                  AND t2.from_currency = 'USD' AND t2.to_currency = ?
                ORDER BY t1.date_str DESC LIMIT ?
            """, (to_curr, from_curr, days))
            rows = cursor.fetchall()
            history = [{"date": r["date_str"], "rate": round(r["calculated_rate"], 5)} for r in rows]
            
            # Special case fallback for same currency
            if from_curr == to_curr:
                history = [{"date": (datetime.now() - timedelta(days=d)).strftime("%Y-%m-%d"), "rate": 1.0} for d in range(days)]
                
    except sqlite3.Error as e:
        print(f"[DB Error] Historical fetch failed: {e}")
    finally:
        conn.close()
        
    # Reverse to chronological order (oldest to newest for plotting)
    history.reverse()
    return history
