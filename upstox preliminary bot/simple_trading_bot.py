#!/usr/bin/env python3
"""
SIMPLE UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:43:30 UTC
Purpose: Simple trading bot using the enhanced compatibility layer
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Import the enhanced compatibility layer
from upstox_enhanced_compatibility import EnhancedUpstoxCompatibility

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | SIMPLE-BOT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

class SimpleBot:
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
    
    def run(self):
        """Run the simple trading bot"""
        print("\n" + "="*70)
        print("SIMPLE UPSTOX TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*70 + "\n")
        
        # Get access token if not set
        if not self.access_token:
            self.access_token = input("Enter your Upstox access token: ")
        
        # Create client
        print("\nConnecting to Upstox...")
        self.client = EnhancedUpstoxCompatibility.create_client(self.access_token)
        if not self.client:
            print("❌ Failed to connect to Upstox")
            return
        
        # Discover API methods
        print("\nDiscovering API methods...")
        EnhancedUpstoxCompatibility.discover_api_methods(self.client)
        
        # Test market data
        print("\nFetching market data...")
        for symbol in self.symbols:
            try:
                response = EnhancedUpstoxCompatibility.get_market_data(self.client, symbol)
                if response and hasattr(response, 'data') and symbol in response.data:
                    data = response.data[symbol]
                    price = data.get('last_price', 0.0)
                    print(f"✅ {symbol}: ₹{price:.2f}")
                else:
                    print(f"❌ Failed to get data for {symbol}")
            except Exception as e:
                print(f"❌ Error getting data for {symbol}: {e}")
        
        # Get positions
        print("\nFetching positions...")
        try:
            positions = EnhancedUpstoxCompatibility.get_positions(self.client)
            if positions and hasattr(positions, 'data'):
                print(f"✅ Found {len(positions.data)} positions")
            else:
                print("❌ Failed to get positions")
        except Exception as e:
            print(f"❌ Error getting positions: {e}")
        
        # Simulated trading signals
        print("\nGenerating trading signals (simulated)...")
        for symbol in self.symbols:
            # Simulate MA crossover with 30% probability
            if random.random() < 0.3:
                signal = random.choice(["BUY", "SELL"])
                confidence = random.uniform(0.5, 1.0)
                print(f"🔔 Signal for {symbol}: {signal} (Confidence: {confidence:.2f})")
                
                # Place order if confidence is high enough
                if confidence > 0.7:
                    try:
                        # Create order data
                        order_data = {
                            "instrument_key": symbol,
                            "transaction_type": signal,
                            "quantity": random.randint(1, 5),
                            "product": "I",
                            "order_type": "MARKET",
                            "price": 0.0,
                            "validity": "DAY",
                            "disclosed_quantity": 0,
                            "trigger_price": 0.0,
                            "is_amo": False
                        }
                        
                        print(f"Placing {signal} order for {order_data['quantity']} shares of {symbol}...")
                        
                        order_result = EnhancedUpstoxCompatibility.place_order(self.client, order_data)
                        if order_result and hasattr(order_result, 'data'):
                            print(f"✅ Order placed: {order_result.data.order_id}")
                        else:
                            print("❌ Failed to place order")
                    except Exception as e:
                        print(f"❌ Error placing order: {e}")
        
        print("\n" + "="*70)
        print("✅ SIMPLE TRADING BOT COMPLETE")
        print("="*70)
        print("\nThis simple bot demonstrates how to use the enhanced compatibility layer")
        print("with your trading strategy. It automatically adapts to your Upstox API version.")
        print("\nTo use this approach with your main trading bot:")
        print("1. Save the enhanced compatibility layer file in your bot directory")
        print("2. Import the layer in your main bot file")
        print("3. Replace API calls with calls to the compatibility layer")

if __name__ == "__main__":
    bot = SimpleBot()
    bot.run()