#!/usr/bin/env python3
"""
FINAL UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:50:00 UTC
Purpose: Simplified trading bot using the fixed compatibility layer
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Import the fixed compatibility layer
from upstox_fixed_compatibility import UpstoxCompat

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | TRADING-BOT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

class SimpleTradingBot:
    def __init__(self):
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.client = None
        self.symbols = [
            "NSE_EQ|INE002A01018",  # RELIANCE
            "NSE_EQ|INE467B01029",  # TCS
            "NSE_EQ|INE009A01021",  # INFY
            "NSE_EQ|INE040A01034",  # HDFCBANK
            "NSE_EQ|INE090A01021"   # ICICIBANK
        ]
        self.market_data = {}
    
    def connect(self):
        """Connect to Upstox API"""
        if not self.access_token:
            self.access_token = input("Enter your Upstox access token: ")
        
        self.client = UpstoxCompat.create_client(self.access_token)
        return self.client is not None
    
    def get_market_data(self):
        """Get market data for all symbols"""
        for symbol in self.symbols:
            try:
                response = UpstoxCompat.get_market_data(self.client, symbol)
                if response and hasattr(response, 'data') and symbol in response.data:
                    data = response.data[symbol]
                    price = data.get('last_price', 0.0)
                    
                    # Store in market_data
                    self.market_data[symbol] = {
                        'price': price,
                        'volume': data.get('volume', 0),
                        'change': data.get('net_change_percentage', 0.0),
                        'bid': data.get('bid_price', price - 5),
                        'ask': data.get('ask_price', price + 5)
                    }
                    
                    logger.info(f"{symbol}: ₹{price:.2f}")
                else:
                    logger.warning(f"No data for {symbol}")
            except Exception as e:
                logger.error(f"Error getting data for {symbol}: {e}")
    
    def check_positions(self):
        """Check current positions"""
        try:
            positions = UpstoxCompat.get_positions(self.client)
            if positions and hasattr(positions, 'data'):
                logger.info(f"Found {len(positions.data)} positions")
                
                # Print position details if any
                if positions.data:
                    for pos in positions.data:
                        symbol = getattr(pos, 'instrument_key', 'Unknown')
                        quantity = getattr(pos, 'quantity', 0)
                        avg_price = getattr(pos, 'average_price', 0.0)
                        logger.info(f"Position: {symbol} - {quantity} shares @ ₹{avg_price:.2f}")
                
                return positions.data
            else:
                logger.warning("Failed to get positions data")
                return []
        except Exception as e:
            logger.error(f"Error checking positions: {e}")
            return []
    
    def place_test_order(self, symbol):
        """Place a test order for a symbol"""
        if symbol not in self.market_data:
            logger.warning(f"No market data for {symbol}, cannot place order")
            return None
        
        price = self.market_data[symbol]['price']
        
        # Create order data
        order_data = {
            "instrument_key": symbol,
            "transaction_type": random.choice(["BUY", "SELL"]),
            "quantity": 1,  # Minimum quantity for testing
            "product": "I",  # Intraday
            "order_type": "LIMIT",
            "price": price,
            "trigger_price": 0,
            "disclosed_quantity": 0,
            "validity": "DAY",
            "tag": f"TEST_{int(time.time())}"
        }
        
        logger.info(f"Placing {order_data['transaction_type']} order for {symbol} @ ₹{price:.2f}")
        
        try:
            order_result = UpstoxCompat.place_order(self.client, order_data)
            if order_result and hasattr(order_result, 'data'):
                order_id = order_result.data.order_id
                logger.info(f"Order placed: {order_id}")
                return order_id
            else:
                logger.warning("Failed to place order")
                return None
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def run(self):
        """Run the trading bot"""
        print("\n" + "="*70)
        print("FINAL UPSTOX TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*70 + "\n")
        
        # Connect to Upstox
        print("\nConnecting to Upstox...")
        if not self.connect():
            print("❌ Failed to connect to Upstox")
            return
        
        # Get market data
        print("\nFetching market data...")
        self.get_market_data()
        
        # Check positions
        print("\nChecking positions...")
        self.check_positions()
        
        # Ask if user wants to place a test order
        try:
            should_place_order = input("\nDo you want to place a test order? (y/n): ").lower().strip()
            if should_place_order == 'y':
                symbol = random.choice(self.symbols)
                print(f"\nPlacing test order for {symbol}...")
                order_id = self.place_test_order(symbol)
                
                if order_id:
                    print(f"✅ Test order placed: {order_id}")
                else:
                    print("❌ Failed to place test order")
        except Exception as e:
            print(f"Error during test order: {e}")
        
        print("\n" + "="*70)
        print("✅ TRADING BOT COMPLETE")
        print("="*70)
        print("\nThis bot demonstrates how to use the fixed compatibility layer")
        print("with your Upstox account. The layer handles API compatibility issues")
        print("and provides consistent interfaces regardless of API version.")
        print("\nTo use this with your main trading bot:")
        print("1. Keep the fixed compatibility layer file in your bot directory")
        print("2. Import and use UpstoxCompat in your main bot file")
        print("3. Replace direct API calls with calls through the compatibility layer")

if __name__ == "__main__":
    bot = SimpleTradingBot()
    bot.run()