# ============================================================
# MAIN TRADING BOT – Upstox v2 (Live / Simulation)
# Author: Bittu  |  Mode: Ultra Profit Live Engine
# ============================================================

import os, time, requests
from datetime import datetime, time as dt_time
from dotenv import load_dotenv
from fetch_data import get_market_data, INSTRUMENTS

# --- Load environment configuration ---
load_dotenv("C:\\Users\\user\\Desktop\\upstox trading bot\\.env", override=True)

# --- Global Settings ---
MODE = os.getenv("TRADING_MODE", "simulation").upper()
CAPITAL = float(os.getenv("CAPITAL_AMOUNT", "0"))
TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN")
BASE = "https://api.upstox.com/v2"
WATCHLIST = ["RELIANCE", "INFY", "HDFCBANK", "TCS", "HINDUNILVR"]
MAX_PROFIT = float(os.getenv("MAX_DAILY_PROFIT", "500"))
MAX_LOSS = float(os.getenv("MAX_DAILY_LOSS", "200"))
CYCLE_INTERVAL = int(os.getenv("CYCLE_INTERVAL_SEC", "150"))

print("🎮 TRADING BOT - ULTRA PROFIT MODE")
print(f"💰 Mode: {MODE} | Capital: ₹{CAPITAL}")
print("✅ Environment loaded - Starting engine...\n")

# ============================================================
# ORDER EXECUTION (Upstox v2 compliant)
# ============================================================
def place_order(symbol, side="BUY", qty=1):
    key = INSTRUMENTS.get(symbol.upper())
    if not key:
        print(f"❌ No instrument key for {symbol}")
        return

    if MODE != "LIVE":
        print(f"🧾 Simulated {side} {qty}x {symbol}")
        return

    url = "https://api.upstox.com/v2/order/place"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "instrumentKey": key,           # Correct field for Upstox v2
        "quantity": qty,
        "product": "I",                 # I = Intraday
        "transaction_type": side,       # BUY / SELL
        "order_type": "MARKET",
        "price": 0,
        "trigger_price": 0,
        "is_amo": False,
        "validity": "DAY"
    }

    try:
        r = requests.post(url, headers=headers, json=payload, timeout=10)
        print(f"🧾 {side} {symbol}: {r.text}")
    except Exception as e:
        print(f"⚠️ Order failed for {symbol}: {e}")

# ============================================================
# AUTO SQUARE-OFF (3:05 PM)
# ============================================================
def auto_square_off(open_positions):
    now = datetime.now().time()
    if now >= dt_time(15, 5):
        print("🛑 Auto square-off triggered.")
        for pos in open_positions:
            side = "SELL" if pos["side"] == "BUY" else "BUY"
            place_order(pos["symbol"], side)
        print("✅ All positions closed. Exiting safely.")
        exit(0)

# ============================================================
# SIMPLE STRATEGY LOGIC  (demo)
# ============================================================
def generate_signal(symbol, price):
    if price < 1000:
        return "BUY"
    elif price > 2000:
        return "SELL"
    else:
        return "HOLD"

# ============================================================
# MAIN TRADING LOOP
# ============================================================
open_positions = []
profit_today = 0
loss_today = 0

while True:
    print(f"\n🕒 Cycle: {datetime.now().strftime('%H:%M:%S')}")
    prices = get_market_data(WATCHLIST)

    for sym, data in prices.items():
        signal = generate_signal(sym, data.last_price)
        print(f"{sym} signal → {signal}")

        if signal == "BUY":
            place_order(sym, "BUY", 1)
            open_positions.append({"symbol": sym, "side": "BUY", "price": data.last_price})
        elif signal == "SELL":
            place_order(sym, "SELL", 1)
            open_positions.append({"symbol": sym, "side": "SELL", "price": data.last_price})

    # --- Safety rules ---
    if profit_today >= MAX_PROFIT:
        print("🎯 Target profit reached. Stopping trading.")
        break
    if loss_today <= -MAX_LOSS:
        print("⚠️ Daily loss limit hit. Stopping trading.")
        break

    auto_square_off(open_positions)

    print(f"Cycle sleeping {CYCLE_INTERVAL} sec...\n")
    time.sleep(CYCLE_INTERVAL)
