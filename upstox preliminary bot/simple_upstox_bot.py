#!/usr/bin/env python3
"""
SIMPLE UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:38:56 UTC
Purpose: Simplified trading bot using the compatibility layer
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Import the compatibility layer
from upstox_compatibility import UpstoxCompatibilityLayer

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | SIMPLE-BOT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

class MarketState:
    """Simple market state class"""
    def __init__(self, symbol, price, volume=0, change=0):
        self.symbol = symbol
        self.last_price = price
        self.volume = volume
        self.change_percent = change
        self.timestamp = datetime.now()

class SimpleUpstoxBot:
    def __init__(self):
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.client = None
        self.connected = False
        self.symbols = []
        self.market_data = {}
        
        # Configure trading parameters
        self.max_positions = 8
        self.position_size_percent = 4.0
        self.daily_risk = 3000
        
        # Define Nifty 50 symbols (using the same list from your bot)
        self.configure_symbols()
    
    def configure_symbols(self):
        """Configure the list of symbols to trade"""
        self.symbols = [
            "NSE_EQ|INE002A01018",  # RELIANCE
            "NSE_EQ|INE467B01029",  # TCS
            "NSE_EQ|INE009A01021",  # INFY
            "NSE_EQ|INE040A01034",  # HDFCBANK
            "NSE_EQ|INE090A01021",  # ICICIBANK
            "NSE_EQ|INE062A01020",  # SBIN
            "NSE_EQ|INE397D01024",  # BHARTIARTL
            "NSE_EQ|INE154A01025",  # ITC
            "NSE_EQ|INE237A01028",  # KOTAKBANK
            "NSE_EQ|INE018A01030"   # LT
        ]
        logger.info(f"Configured {len(self.symbols)} symbols for trading")
    
    def connect(self):
        """Connect to Upstox API"""
        logger.info("Connecting to Upstox...")
        
        if not self.access_token:
            self.access_token = input("Enter your Upstox access token: ")
            if not self.access_token:
                logger.error("No access token provided")
                return False
        
        self.client = UpstoxCompatibilityLayer.create_client(self.access_token)
        if self.client:
            self.connected = True
            logger.info("✅ Connected to Upstox API")
            return True
        else:
            logger.error("❌ Failed to connect to Upstox API")
            return False
    
    def get_market_data(self, symbol):
        """Get market data for a symbol"""
        if not self.connected:
            logger.error("Not connected to Upstox API")
            return None
        
        try:
            response = UpstoxCompatibilityLayer.get_market_data(self.client, symbol)
            
            if response and hasattr(response, 'data') and symbol in response.data:
                data = response.data[symbol]
                
                # Extract data with safe attribute access
                price = data.get('last_price', 0.0)
                volume = data.get('volume', 0)
                change = data.get('net_change_percentage', 0.0)
                
                # Update market data cache
                self.market_data[symbol] = MarketState(symbol, price, volume, change)
                
                return self.market_data[symbol]
            
            logger.warning(f"No data returned for {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get market data for {symbol}: {e}")
            return None
    
    def check_ma_crossover(self, symbol):
        """Simulate checking for MA crossover"""
        # In a real bot, you would calculate moving averages
        # For this simple version, we'll just return random results
        crossover_detected = random.random() < 0.3  # 30% chance
        if crossover_detected:
            crossover_type = random.choice(["GOLDEN_CROSS", "DEATH_CROSS"])
            confidence = random.uniform(0.5, 0.95)
            return crossover_detected, crossover_type, confidence
        else:
            return False, "NONE", 0.0
    
    def execute_trade(self, symbol, action, price, confidence):
        """Execute a trade"""
        if not self.connected:
            logger.error("Not connected to Upstox API")
            return None
        
        # Calculate position size
        capital = 100000  # Assumed capital
        position_value = capital * (self.position_size_percent / 100)
        quantity = int(position_value / price)
        
        if quantity <= 0:
            logger.warning(f"Calculated quantity is zero for {symbol}")
            return None
        
        # Create order data
        order_data = {
            "instrument_key": symbol,
            "quantity": quantity,
            "transaction_type": action,
            "product": "I",
            "order_type": "MARKET",
            "price": 0.0,
            "validity": "DAY",
            "disclosed_quantity": 0,
            "trigger_price": 0.0,
            "is_amo": False
        }
        
        logger.info(f"Placing {action} order for {quantity} shares of {symbol} @ ₹{price:.2f}")
        
        # Place order
        order_result = UpstoxCompatibilityLayer.place_order(self.client, order_data)
        
        if order_result and hasattr(order_result, 'data'):
            order_id = order_result.data.order_id
            logger.info(f"✅ Order placed: {order_id}")
            
            # Log the trade details
            logger.info(f"Trade details: {symbol} {action} {quantity} @ ₹{price:.2f} (Confidence: {confidence:.2f})")
            
            return order_id
        else:
            logger.error("Failed to place order")
            return None
    
    def run_cycle(self):
        """Run a complete trading cycle"""
        logger.info("Starting trading cycle...")
        
        for symbol in self.symbols:
            try:
                # Get market data
                market_state = self.get_market_data(symbol)
                if not market_state:
                    logger.warning(f"Skipping {symbol} - no market data")
                    continue
                
                logger.info(f"{symbol}: ₹{market_state.last_price:.2f} ({market_state.change_percent:+.2f}%)")
                
                # Check for trading signals
                crossover_detected, crossover_type, confidence = self.check_ma_crossover(symbol)
                
                if crossover_detected:
                    # Determine action based on crossover type
                    if crossover_type == "GOLDEN_CROSS":
                        action = "BUY"
                    elif crossover_type == "DEATH_CROSS":
                        action = "SELL"
                    else:
                        continue
                    
                    logger.info(f"🎯 Signal detected: {symbol} {crossover_type} (Confidence: {confidence:.2f})")
                    
                    # Check if confidence meets threshold
                    if confidence >= 0.75:  # 75% minimum confidence
                        # Execute trade
                        order_id = self.execute_trade(
                            symbol, action, market_state.last_price, confidence
                        )
                        
                        if order_id:
                            logger.info(f"✅ Trade executed: {order_id}")
                        else:
                            logger.error(f"❌ Trade execution failed")
                    else:
                        logger.info(f"⚠️ Signal rejected: low confidence ({confidence:.2f})")
                
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                continue
        
        logger.info("Trading cycle completed")
    
    def run(self):
        """Run the trading bot"""
        print("\n" + "="*70)
        print("SIMPLE UPSTOX TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*70 + "\n")
        
        print("This is a simplified version of your trading bot that uses")
        print("the new compatibility layer for Upstox API\n")
        
        # Connect to Upstox
        if not self.connect():
            print("❌ Failed to connect to Upstox. Exiting.")
            return
        
        # Run trading cycles
        try:
            cycles = int(input("How many trading cycles do you want to run? (1-10): "))
            cycles = max(1, min(10, cycles))
        except:
            cycles = 1
        
        print(f"\nRunning {cycles} trading cycles...\n")
        
        for i in range(cycles):
            print(f"\n----- CYCLE {i+1} of {cycles} -----\n")
            self.run_cycle()
            
            if i < cycles - 1:
                print("\nWaiting 5 seconds before next cycle...")
                time.sleep(5)
        
        print("\n" + "="*70)
        print("✅ SIMPLE TRADING BOT COMPLETED")
        print("="*70)
        print("\nIf this bot worked correctly with your Upstox account,")
        print("you can now adapt its approach to fix your main trading bot.")

if __name__ == "__main__":
    bot = SimpleUpstoxBot()
    bot.run()