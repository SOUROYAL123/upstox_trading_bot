# ============================================================
# MAIN TRADING BOT – Upstox v2 (Live / Simulation)
# Author: Bittu  |  Mode: Ultra Profit Live Engine
# ============================================================

import os, time, requests
from datetime import datetime, time as dt_time
from dotenv import load_dotenv
from fetch_data import get_market_data, INSTRUMENTS

# --- Load environment configuration (using improved config system) ---
# NOTE: This is the legacy main.py. Use improved_trading_engine.py for production.
# It provides better configuration, error handling, and monitoring.
from config_manager import config, ENV_FILE
load_dotenv(ENV_FILE, override=True)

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
# ORDER EXECUTION (Upstox v2 compliant) - FIXED VERSION
# ============================================================
def place_order(symbol, side="BUY", qty=1):
    """Place order with correct Upstox v2 API format"""
    
    # Get instrument key from instruments dictionary
    key = INSTRUMENTS.get(symbol.upper())
    if not key:
        print(f"❌ No instrument key for {symbol}")
        return None

    # Simulation mode
    if MODE != "LIVE":
        print(f"🧾 Simulated {side} {qty}x {symbol} (Key: {key})")
        return {"status": "success", "mode": "simulation"}

    # Live trading mode
    url = "https://api.upstox.com/v2/order/place"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # ✅ FIXED: Use correct field name "instrument_token"
    payload = {
        "instrument_token": key,        # ✅ Changed from instrumentKey
        "quantity": qty,
        "product": "I",                 # I = Intraday, D = Delivery
        "validity": "DAY",
        "price": 0,
        "tag": "trading_bot",
        "order_type": "MARKET",
        "transaction_type": side,       # BUY or SELL
        "disclosed_quantity": 0,
        "trigger_price": 0,
        "is_amo": False
    }

    try:
        print(f"📤 Placing {side} order for {symbol} (Key: {key})")
        r = requests.post(url, headers=headers, json=payload, timeout=10)
        result = r.json()
        
        if r.status_code == 200 and result.get("status") == "success":
            order_id = result.get("data", {}).get("order_id", "N/A")
            print(f"✅ {side} {symbol} - Order ID: {order_id}")
            return result
        else:
            print(f"❌ {side} {symbol} failed: {result}")
            return result
            
    except Exception as e:
        print(f"⚠️ Order failed for {symbol}: {e}")
        return None

# ============================================================
# AUTO SQUARE-OFF (3:05 PM)
# ============================================================
def auto_square_off(open_positions):
    """Close all positions at 3:05 PM"""
    now = datetime.now().time()
    if now >= dt_time(15, 5):
        print("🛑 Auto square-off triggered at 3:05 PM")
        for pos in open_positions:
            side = "SELL" if pos["side"] == "BUY" else "BUY"
            place_order(pos["symbol"], side, pos.get("qty", 1))
        print("✅ All positions closed. Exiting safely.")
        exit(0)

# ============================================================
# SIMPLE STRATEGY LOGIC (demo)
# ============================================================
def generate_signal(symbol, price):
    """Simple price-based strategy - Replace with your own logic"""
    if price < 1000:
        return "BUY"
    elif price > 2000:
        return "SELL"
    else:
        return "HOLD"

# ============================================================
# PROFIT/LOSS TRACKING
# ============================================================
def calculate_pnl(open_positions, current_prices):
    """Calculate current P&L"""
    total_pnl = 0
    for pos in open_positions:
        symbol = pos["symbol"]
        entry_price = pos["price"]
        
        # Get current price - handle MarketData object
        if symbol in current_prices:
            price_data = current_prices[symbol]
            # Check if it's a MarketData object with last_price attribute
            if hasattr(price_data, 'last_price'):
                current_price = price_data.last_price
            else:
                current_price = entry_price
        else:
            current_price = entry_price
        
        # Calculate P&L
        if pos["side"] == "BUY":
            pnl = (current_price - entry_price) * pos.get("qty", 1)
        else:  # SELL
            pnl = (entry_price - current_price) * pos.get("qty", 1)
        
        total_pnl += pnl
    
    return total_pnl

# ============================================================
# MAIN TRADING LOOP
# ============================================================
open_positions = []
profit_today = 0
loss_today = 0

print("🚀 Starting trading loop...\n")

try:
    while True:
        print(f"\n🕒 Cycle: {datetime.now().strftime('%H:%M:%S')}")
        
        # Get market data
        prices = get_market_data(WATCHLIST)
        
        # Process each symbol
        for sym, data in prices.items():
            signal = generate_signal(sym, data.last_price)
            print(f"{sym} signal → {signal}")

            if signal == "BUY" and MODE == "LIVE":
                result = place_order(sym, "BUY", 1)
                if result and result.get("status") == "success":
                    open_positions.append({
                        "symbol": sym, 
                        "side": "BUY", 
                        "price": data.last_price,
                        "qty": 1
                    })
                    
            elif signal == "SELL" and MODE == "LIVE":
                result = place_order(sym, "SELL", 1)
                if result and result.get("status") == "success":
                    open_positions.append({
                        "symbol": sym, 
                        "side": "SELL", 
                        "price": data.last_price,
                        "qty": 1
                    })

        # Calculate current P&L
        if open_positions:
            current_pnl = calculate_pnl(open_positions, prices)
            print(f"💰 Current P&L: ₹{current_pnl:.2f}")
            
            # Update daily tracking
            if current_pnl > 0:
                profit_today = max(profit_today, current_pnl)
            else:
                loss_today = min(loss_today, current_pnl)

        # --- Safety rules ---
        if profit_today >= MAX_PROFIT:
            print(f"🎯 Target profit reached: ₹{profit_today:.2f}")
            auto_square_off(open_positions)
            break
            
        if loss_today <= -MAX_LOSS:
            print(f"⚠️ Daily loss limit hit: ₹{loss_today:.2f}")
            auto_square_off(open_positions)
            break

        # Auto square-off check
        auto_square_off(open_positions)

        print(f"⏳ Next cycle in {CYCLE_INTERVAL} seconds...")
        time.sleep(CYCLE_INTERVAL)

except KeyboardInterrupt:
    print("\n⚠️ Bot stopped by user")
    if open_positions:
        print("🛑 Closing open positions...")
        auto_square_off(open_positions)
    print("✅ Shutdown complete")
except Exception as e:
    print(f"❌ Critical error: {e}")
    if open_positions:
        print("🛑 Emergency position closure...")
        auto_square_off(open_positions)