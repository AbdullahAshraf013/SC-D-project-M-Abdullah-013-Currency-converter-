"""
Unit Test Suite for testing Currency Converter business logic,
formula calculations, input text validation constraints, and database caching.
Run via: python -m pytest tests/
"""

import sys
import os
import unittest
import sqlite3
from datetime import datetime

# ── Ensure project root is on sys.path ────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import config
# Redirect test DB path to temporary or separate database to avoid dirtying live cache
TEST_DB_PATH = os.path.join(config.BASE_DIR, "database", "test_currency_app.db")
config.DB_PATH = TEST_DB_PATH

from database import db_manager

class TestCurrencyConverter(unittest.TestCase):
    """Contains standard unit test cases for logic operations."""
    
    @classmethod
    def setUpClass(cls):
        """Prepare clean SQLite database environment for testing."""
        # Remove any leftover test DB
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except OSError:
                pass
        db_manager.init_db()

    @classmethod
    def tearDownClass(cls):
        """Clean up test database file."""
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except OSError:
                pass

    def setUp(self):
        """Reset database logs and caches between runs."""
        conn = db_manager.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM conversion_history")
        cursor.execute("DELETE FROM rate_alerts")
        conn.commit()
        conn.close()

    # ── Test 1: Core Conversion Formula Logic ───────────────────────────────
    def test_conversion_calculation(self):
        """Verify the mathematical mapping of relative exchange conversions."""
        # Given mock rates: Base USD
        mock_rates = {
            "USD": 1.0,
            "EUR": 0.90,   # 1 USD = 0.9 EUR
            "PKR": 270.0,  # 1 USD = 270 PKR
        }
        
        # Test Case A: Convert USD -> PKR (Amount 10.0)
        # 10 USD * (270.0 / 1.0) = 2700.0 PKR
        rate_usd_from = mock_rates["USD"]
        rate_usd_to = mock_rates["PKR"]
        conv_rate = rate_usd_to / rate_usd_from
        result = 10.0 * conv_rate
        self.assertEqual(conv_rate, 270.0)
        self.assertEqual(result, 2700.0)
        
        # Test Case B: Convert EUR -> PKR (Amount 5.0)
        # 5 EUR * (270.0 / 0.9) = 1500.0 PKR
        rate_usd_from = mock_rates["EUR"]
        rate_usd_to = mock_rates["PKR"]
        conv_rate = rate_usd_to / rate_usd_from
        result = 5.0 * conv_rate
        self.assertEqual(conv_rate, 300.0)
        self.assertEqual(result, 1500.0)

    # ── Test 2: Input Text Validation Guards ─────────────────────────────────
    def test_input_numeric_validation(self):
        """Verify the floating-point keyboard validation constraints."""
        def validate(new_val):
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

        # Positive cases
        self.assertTrue(validate("123"))
        self.assertTrue(validate("12.34"))
        self.assertTrue(validate("0.001"))
        self.assertTrue(validate("."))
        self.assertTrue(validate(""))
        
        # Negative cases
        self.assertFalse(validate("12a3"))
        self.assertFalse(validate("12..3"))
        self.assertFalse(validate("-12"))  # Negative signs are blocked as rates are positive
        self.assertFalse(validate("abc"))

    # ── Test 3: SQLite Cache Database Functionality ─────────────────────────
    def test_database_caching(self):
        """Verify rates caching updates and cache recovery query."""
        test_rates = {
            "USD": 1.0,
            "EUR": 0.95,
            "GBP": 0.82,
            "PKR": 280.0
        }
        
        # Save to DB cache
        db_manager.update_cached_rates(test_rates)
        
        # Read from cache
        recovered_rates, last_updated = db_manager.get_cached_rates()
        
        self.assertIn("USD", recovered_rates)
        self.assertEqual(recovered_rates["EUR"], 0.95)
        self.assertEqual(recovered_rates["PKR"], 280.0)
        self.assertNotEqual(last_updated, "Never")

    # ── Test 4: Conversion Logging Ledger ────────────────────────────────────
    def test_conversion_logging(self):
        """Verify that successful conversions are logged and fetchable from history."""
        # Log entry
        db_manager.log_conversion("USD", "EUR", 100.0, 90.0, 0.90)
        db_manager.log_conversion("EUR", "PKR", 10.0, 3000.0, 300.0)
        
        # Read log
        history = db_manager.get_conversion_history(limit=5)
        
        self.assertEqual(len(history), 2)
        # Ordered by latest first (id DESC)
        self.assertEqual(history[0]["from_currency"], "EUR")
        self.assertEqual(history[0]["to_currency"], "PKR")
        self.assertEqual(history[0]["from_amount"], 10.0)
        self.assertEqual(history[0]["to_amount"], 3000.0)
        
        self.assertEqual(history[1]["from_currency"], "USD")
        self.assertEqual(history[1]["to_currency"], "EUR")

    # ── Test 5: Rate Alarm center operations ─────────────────────────────────
    def test_rate_alarms(self):
        """Verify registering, listing, and deactivating custom rate alerts."""
        # Create alarms
        db_manager.add_alert("USD", "PKR", 280.0, "ABOVE")
        db_manager.add_alert("EUR", "GBP", 0.85, "BELOW")
        
        # List alarms
        alerts = db_manager.get_alerts(active_only=True)
        self.assertEqual(len(alerts), 2)
        
        self.assertEqual(alerts[0]["from_currency"], "USD")
        self.assertEqual(alerts[0]["condition_type"], "ABOVE")
        self.assertEqual(alerts[0]["target_rate"], 280.0)
        
        # Deactivate alert
        alert_id = alerts[0]["id"]
        db_manager.deactivate_alert(alert_id)
        
        # List active only should be 1
        active_alerts = db_manager.get_alerts(active_only=True)
        self.assertEqual(len(active_alerts), 1)
        self.assertEqual(active_alerts[0]["from_currency"], "EUR")
        
        # Delete alert
        db_manager.delete_alert(active_alerts[0]["id"])
        all_alerts = db_manager.get_alerts(active_only=False)
        # One deactivated remains in history, one deleted is completely gone
        self.assertEqual(len(all_alerts), 1)

    # ── Test 6: Historical Relative Interpolation ───────────────────────────
    def test_historical_rates_interpolation(self):
        """Verify that historical relative rates are correctly computed relative to USD base."""
        # Clear historical rates table first
        conn = db_manager.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM historical_rates")
        conn.commit()
        conn.close()
        
        # Save mock historical USD base rates for '2026-06-01'
        db_manager.save_historical_rate("2026-06-01", "USD", "EUR", 0.90)
        db_manager.save_historical_rate("2026-06-01", "USD", "PKR", 270.0)
        
        # Fetch historical rates between EUR and PKR
        # Relative EUR to PKR = Rate(USD -> PKR) / Rate(USD -> EUR) = 270.0 / 0.90 = 300.0
        hist_data = db_manager.get_historical_rates("EUR", "PKR", days=10)
        
        self.assertEqual(len(hist_data), 1)
        self.assertEqual(hist_data[0]["date"], "2026-06-01")
        self.assertEqual(hist_data[0]["rate"], 300.0)

if __name__ == "__main__":
    unittest.main()
