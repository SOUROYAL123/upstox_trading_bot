import os, requests
from dotenv import load_dotenv

load_dotenv(".env", override=True)

BASE = "https://api.upstox.com/v2"
HEADERS = {"Authorization": f"Bearer {os.getenv('UPSTOX_ACCESS_TOKEN')}"}

def place_order(instrument_key, quantity, side="BUY"):
    payload = {
        "instrument_token": instrument_key,
        "quantity": quantity,
        "transaction_type": side,   # BUY or SELL
        "product": "I",             # Intraday
        "order_type": "MARKET",
        "duration": "DAY"
    }
    r = requests.post(f"{BASE}/order/place", headers=HEADERS, data=payload)
    print("🧾 Order Response:", r.text)
    return r.json()

def close_all_positions(positions):
    for pos in positions:
        side = "SELL" if pos["side"] == "BUY" else "BUY"
        place_order(pos["instrument_key"], pos["quantity"], side)
    print("🛑 All positions squared off.")
