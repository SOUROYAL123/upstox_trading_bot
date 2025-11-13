#!/usr/bin/env python3
"""
Add mock data capabilities to nse500_signal_generator.py
"""
import random
from datetime import datetime, timedelta

def get_mock_market_data(symbol):
    """Generate realistic mock market data for development"""
    # Base price mapping for common stocks
    base_prices = {
        "RELIANCE": 2570.35,
        "HDFCBANK": 1680.45,
        "TCS": 3450.20,
        "INFY": 1430.75,
        "ICICIBANK": 980.50,
        "HINDUNILVR": 2780.15,
        "BHARTIARTL": 895.30,
        "SBIN": 645.80,
        "ITC": 440.25,
        "BAJFINANCE": 7250.40
    }
    
    # Get base price or generate random if not in mapping
    base = base_prices.get(symbol, random.uniform(500, 5000))
    
    # Create small random variations
    variation = random.uniform(-0.02, 0.02)  # ±2%
    current = base * (1 + variation)
    
    # Create OHLC with realistic relationships
    open_price = base * (1 + random.uniform(-0.01, 0.01))
    high = max(open_price, current) * (1 + random.uniform(0.001, 0.015))
    low = min(open_price, current) * (1 - random.uniform(0.001, 0.015))
    
    # Volume with realistic numbers
    volume = int(random.uniform(50000, 5000000))
    
    # Create timestamp for today's trading session
    now = datetime.now()
    market_open = datetime(now.year, now.month, now.day, 9, 15)  # 9:15 AM
    market_close = datetime(now.year, now.month, now.day, 15, 30)  # 3:30 PM
    
    if now < market_open:
        timestamp = market_open + timedelta(minutes=random.randint(1, 30))
    elif now > market_close:
        timestamp = market_close - timedelta(minutes=random.randint(1, 30))
    else:
        timestamp = now
        
    # Return formatted data matching Upstox structure
    return {
        "last_price": round(current, 2),
        "ohlc": {
            "open": round(open_price, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(base, 2)  # Previous day close
        },
        "volume": volume,
        "timestamp": timestamp.isoformat(),
        "symbol": symbol,
        "is_mock_data": True  # Flag to identify mock data
    }

# Demo usage
if __name__ == "__main__":
    symbols = ["RELIANCE", "HDFCBANK", "TCS", "ICICIBANK", "BHARTIARTL"]
    print(f"Mock Data Generator Demo ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    
    for symbol in symbols:
        data = get_mock_market_data(symbol)
        print(f"\n{symbol}: ₹{data['last_price']}")
        print(f"OHLC: {data['ohlc']}")
        print(f"Volume: {data['volume']:,}")