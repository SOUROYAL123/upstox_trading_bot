#!/usr/bin/env python3
"""
TEST DIRECT ORDER
For: SOUROYAL123
Date: 2025-08-25 06:47:10 UTC
Purpose: Place a direct test order using the fixed compatibility layer
"""

import os
import json
import logging
import time
from datetime import datetime

# Import the fixed compatibility layer
from upstox_compat_fixed import UpstoxCompatFixed

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | TEST-ORDER | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

def test_direct_order():
    """Place a direct test order"""
    print("\n" + "="*60)
    print("TEST DIRECT ORDER")
    print(f"Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*60 + "\n")
    
    # Get access token
    access_token = None
    if os.path.exists('config.json'):
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                if 'access_token' in config:
                    access_token = config['access_token']
        except Exception as e:
            print(f"Error loading config: {e}")
    
    if not access_token:
        access_token = input("Enter your Upstox access token: ")
    
    # Create client
    client = UpstoxCompatFixed.create_client(access_token)
    if not client:
        print("Failed to create client. Exiting.")
        return
    
    # Get market data
    symbol = "NSE_EQ|INE002A01018"  # RELIANCE
    print(f"Getting market data for {symbol}...")
    
    market_data = UpstoxCompatFixed.get_market_data(client, symbol)
    if market_data and hasattr(market_data, 'data') and symbol in market_data.data:
        price = market_data.data[symbol]['last_price']
        print(f"Current price: ₹{price:.2f}")
    else:
        price = 1000.0
        print(f"Failed to get market data. Using default price: ₹{price:.2f}")
    
    # Calculate quantity
    position_size = 1000.0  # Small position size for testing
    quantity = max(1, int(position_size / price))
    
    # Prepare order
    order_data = {
        "instrument_key": symbol,
        "transaction_type": "BUY",
        "quantity": quantity,
        "product": "I",  # Intraday
        "order_type": "MARKET",
        "price": 0,
        "trigger_price": 0,
        "disclosed_quantity": 0,
        "validity": "DAY",
        "tag": f"TEST_{int(time.time())}"
    }
    
    print(f"\nPreparing to place a TEST ORDER:")
    print(f"- Symbol: {symbol}")
    print(f"- Action: BUY")
    print(f"- Quantity: {quantity}")
    print(f"- Price: Market Order")
    print(f"- Product: Intraday")
    
    print("\n⚠️ WARNING: This will place a REAL ORDER with REAL MONEY!")
    confirm = input("Type 'CONFIRM' to proceed or anything else to cancel: ")
    
    if confirm != "CONFIRM":
        print("Order cancelled.")
        return
    
    # Place the order
    print("\nPlacing order...")
    result = UpstoxCompatFixed.place_order(client, order_data)
    
    if result and hasattr(result, 'data') and hasattr(result.data, 'order_id'):
        print(f"\n✅ ORDER PLACED SUCCESSFULLY!")
        print(f"Order ID: {result.data.order_id}")
    else:
        print("\n❌ Failed to place order.")
        print("Result:", result)
    
    print("\n" + "="*60)
    print("TEST COMPLETED")
    print("="*60)

if __name__ == "__main__":
    test_direct_order()