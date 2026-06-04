"""
API Layer for fetching real-time exchange rates.
Uses urllib.request (Python standard library) to query open.er-api.com
without requiring any third-party requests library. Includes complete exception handling.
"""

import urllib.request
import urllib.error
import json
from datetime import datetime
from database.db_manager import update_cached_rates, get_cached_rates

# Free public ExchangeRate-API endpoint (no API key required, fast CDN caching)
API_URL = "https://open.er-api.com/v6/latest/USD"
TIMEOUT_SECS = 5  # Fetch timeout threshold

def fetch_live_rates():
    """
    Query the online exchange rate API for the latest rates relative to USD.
    Returns:
        tuple: (status_bool, message_str, rates_dict)
        - status_bool: True if online fetch succeeded, False if offline/failed.
        - message_str: Notification status message.
        - rates_dict: Dict of rates matching config keys (e.g. {'EUR': 0.92, ...}).
    """
    try:
        # Perform HTTP request
        req = urllib.request.Request(
            API_URL, 
            headers={'User-Agent': 'Mozilla/5.0 (CurrencyPulse Desktop App)'}
        )
        
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECS) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                
                # Verify schema format
                if "rates" in data:
                    rates = data["rates"]
                    
                    # Update local database cache
                    update_cached_rates(rates)
                    return True, "Rates synced with live server successfully.", rates
                else:
                    raise KeyError("Response JSON did not contain 'rates' dictionary key.")
            else:
                raise urllib.error.HTTPError(
                    API_URL, response.status, "HTTP Error", response.headers, None
                )

    except urllib.error.HTTPError as e:
        err_msg = f"API Server returned error status: {e.code}"
        print(f"[API Error] {err_msg}")
        cached, _ = get_cached_rates()
        return False, f"Server Error ({e.code}). Loading cached rates.", cached

    except urllib.error.URLError as e:
        err_msg = "Network unreachable or DNS error."
        print(f"[API Error] {err_msg}: {e.reason}")
        cached, _ = get_cached_rates()
        return False, "Offline Mode. Loading cached rates from database.", cached

    except json.JSONDecodeError as e:
        err_msg = "Failed to parse API response JSON data."
        print(f"[API Error] {err_msg}: {e}")
        cached, _ = get_cached_rates()
        return False, "Data Parse Error. Loading cached rates.", cached

    except Exception as e:
        err_msg = f"Unexpected error during rate sync: {e}"
        print(f"[API Error] {err_msg}")
        cached, _ = get_cached_rates()
        return False, "Sync Failed. Loading cached rates.", cached
