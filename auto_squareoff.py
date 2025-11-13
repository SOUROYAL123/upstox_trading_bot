#!/usr/bin/env python3
"""
🧹 UNIVERSAL AUTO SQUARE-OFF SCRIPT
Version: 3.0 (Production Safe)
Purpose: Instantly square off all open Upstox positions.
"""

import os
import sys
import time
import json
import requests
from dotenv import load_dotenv

# =====================================================================
# CONFIGURATION
# =====================================================================

load_dotenv()
BASE_URL = "https://api.upstox.com/v2"

ACCESS_TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN", "").strip()
if not ACCESS_TOKEN:
    print("❌ No UPSTOX_ACCESS_TOKEN found in environment.")
    sys.exit(1)

HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Accept": "application/json",
    "Content-Type": "application/json",
}

# =====================================================================
# FETCH POSITIONS (robust multi-endpoint fallback)
# =====================================================================

def get_positions():
    endpoints = ["/positions", "/portfolio/short-term-positions", "/portfolio/positions"]
    for ep in endpoints:
        try:
            r = requests.get(f"{BASE_URL}{ep}", headers=HEADERS, timeout=15)
            data = r.json()
            if data.get("status") == "success" and data.get("data"):
                print(f"✅ Positions fetched from {ep}")
                return data["data"]
        except Exception as e:
            print(f"⚠️ Endpoint {ep} failed: {str(e)[:100]}")
    print("✅ No open positions found or all endpoints returned empty data.")
    return []

# =====================================================================
# SQUARE-OFF FUNCTION
# =====================================================================

def square_off_position(symbol, instrument_token, quantity):
    action = "SELL" if quantity > 0 else "BUY"
    payload = {
        "quantity": abs(quantity),
        "product": "I",  # Intraday
        "validity": "DAY",
        "price": 0,
        "tag": "auto_squareoff",
        "instrument_token": instrument_token,
        "order_type": "MARKET",
        "transaction_type": action,
        "disclosed_quantity": 0,
        "trigger_price": 0,
        "is_amo": False,
    }

    try:
        r = requests.post(f"{BASE_URL}/order/place", headers=HEADERS, json=payload, timeout=15)
        res = r.json()
        if r.status_code == 200 and res.get("status") == "success":
            oid = res.get("data", {}).get("order_id", "UNKNOWN")
            print(f"✅ Closed {symbol} | Qty: {quantity} | Order ID: {oid}")
            return True
        else:
            print(f"❌ Failed to close {symbol}: {r.text[:200]}")
            return False
    except Exception as e:
        print(f"⚠️ Error closing {symbol}: {e}")
        return False

# =====================================================================
# MAIN EXECUTION
# =====================================================================

def main():
    print("=" * 70)
    print("🚨 UNIVERSAL AUTO SQUARE-OFF")
    print("=" * 70)

    positions = get_positions()
    if not positions:
        print("✅ No open positions to close.")
        return

    log_file = "squareoff_log.txt"
    with open(log_file, "a", encoding="utf-8") as log:
        log.write(f"\n\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")

        for pos in positions:
            try:
                symbol = pos.get("trading_symbol") or pos.get("symbol") or "UNKNOWN"
                instrument_token = pos.get("instrument_token") or pos.get("instrument_key")
                quantity = int(pos.get("quantity", 0))
                if quantity == 0:
                    continue

                success = square_off_position(symbol, instrument_token, quantity)
                status = "CLOSED" if success else "FAILED"
                log.write(f"{symbol},{quantity},{status}\n")
                time.sleep(1)

            except Exception as e:
                print(f"⚠️ Error processing position: {e}")
                continue

    print("\n✅ Square-off process complete.")
    print(f"📄 Log saved to {log_file}")

# =====================================================================
# ENTRY POINT
# =====================================================================

if __name__ == "__main__":
    main()
