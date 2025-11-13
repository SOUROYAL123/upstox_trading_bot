# ============================================================
# FETCH MARKET DATA – FINAL PRODUCTION VERSION (Upstox v2)
# ============================================================

import os, csv, requests, time
from datetime import datetime
from dotenv import load_dotenv
from nse500_live_trading_production import MarketData

# --- Disable proxy interference ---
os.environ["HTTP_PROXY"] = ""
os.environ["HTTPS_PROXY"] = ""
os.environ["NO_PROXY"] = "api.upstox.com,upstox.com"

# --- Load environment variables ---
load_dotenv("C:\\Users\\user\\Desktop\\upstox trading bot\\.env", override=True)

# --- Load trading_symbol → instrument_key mapping ---
def load_keys(path="C:\\Users\\user\\Desktop\\upstox trading bot\\instruments.csv"):
    mapping = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            mapping[row["trading_symbol"].strip().upper()] = row["instrument_key"].strip()
    print(f"✅ Loaded {len(mapping)} instruments from CSV")
    return mapping

INSTRUMENTS = load_keys()

# --- Fetch latest market data for given symbols ---
def get_market_data(symbols):
    token = os.getenv("UPSTOX_ACCESS_TOKEN")
    if not token:
        print("⚠️ Missing UPSTOX_ACCESS_TOKEN in .env")
        return {}

    headers = {"Authorization": f"Bearer {token}"}
    base = "https://api.upstox.com/v2/market-quote/ltp"
    results = {}

    for sym in symbols:
        key = INSTRUMENTS.get(sym.upper())
        if not key:
            print(f"❌ Instrument key not found for {sym}")
            continue

        try:
            resp = requests.get(f"{base}?symbol={key}", headers=headers, timeout=10)
            if resp.status_code == 200:
                json_resp = resp.json()
                data_dict = json_resp.get("data", {})

                # Upstox returns keys like NSE_EQ:RELIANCE
                found_item = None
                for k, v in data_dict.items():
                    if sym.upper() in k:
                        found_item = v
                        break

                if found_item and "last_price" in found_item:
                    price = found_item["last_price"]
                    results[sym] = MarketData(
                        symbol=sym,
                        last_price=price,
                        change_percent=0.0,
                        volume=0,
                        high=price,
                        low=price,
                        open=price,
                        prev_close=price,
                        timestamp=datetime.now()
                    )
                    print(f"💹 {sym} → ₹{price}")
                else:
                    print(f"⚠️ No LTP for {sym}: {resp.text}")
            else:
                print(f"⚠️ API error {resp.status_code} for {sym}: {resp.text}")

        except Exception as e:
            print(f"⚠️ Exception for {sym}: {e}")
        time.sleep(0.4)

    if not results:
        print("⚠️ No data fetched. Check token or network.")
    return results


# --- Manual test section ---
if __name__ == "__main__":
    symbols = ["RELIANCE", "INFY", "HDFCBANK"]
    data = get_market_data(symbols)
    print("Final output:", data)
