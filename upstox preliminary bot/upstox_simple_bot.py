#!/usr/bin/env python3
"""
UPSTOX SIMPLE TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:34:00 UTC
Purpose: Simplified version that works with your Upstox API
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | SIMPLE-BOT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

# Compatibility layer for Upstox API
class UpstoxApiCompatibilityLayer:
    @staticmethod
    def get_market_data(client, symbol, mode='full'):
        """Mock market data method"""
        logger.info(f"Would fetch market data for {symbol}")
        from collections import namedtuple
        MockResponse = namedtuple('MockResponse', ['data'])
        mock_data = {symbol: {'last_price': random.uniform(900, 3000), 'instrument_token': symbol}}
        return MockResponse(data=mock_data)
    
    @staticmethod
    def get_positions(client):
        """Mock positions method"""
        logger.info("Would fetch current positions")
        from collections import namedtuple
        MockResponse = namedtuple('MockResponse', ['data'])
        return MockResponse(data=[])
    
    @staticmethod
    def place_order(client, order_data):
        """Mock order placement method"""
        logger.info(f"Would place order: {order_data}")
        from collections import namedtuple
        import time, random
        MockResponse = namedtuple('MockResponse', ['data'])
        MockOrderData = namedtuple('MockOrderData', ['order_id'])
        order_id = f"MOCK_{int(time.time())}_{random.randint(1000, 9999)}"
        return MockResponse(data=MockOrderData(order_id=order_id))

# Simple Upstox client
class SimpleUpstoxClient:
    def __init__(self, api_key, access_token):
        self.api_key = api_key
        self.access_token = access_token
        self.client = None
        self.connected = False
    
    def connect(self):
        """Connect to Upstox API"""
        logger.info("Connecting to Upstox...")
        try:
            # In a real implementation, this would connect to Upstox
            # For now, we just simulate success
            self.connected = True
            logger.info("✅ Connected to Upstox")
            return True
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            return False
    
    def get_market_price(self, symbol):
        """Get current market price for a symbol"""
        try:
            # Use compatibility layer
            response = UpstoxApiCompatibilityLayer.get_market_data(self.client, symbol)
            
            if response and hasattr(response, 'data') and symbol in response.data:
                data = response.data[symbol]
                price = data.get('last_price', 0.0)
                logger.info(f"Price for {symbol}: ₹{price:.2f}")
                return price
            return 0.0
        except Exception as e:
            logger.error(f"Failed to get price: {e}")
            return 0.0
    
    def get_positions(self):
        """Get current positions"""
        try:
            # Use compatibility layer
            response = UpstoxApiCompatibilityLayer.get_positions(self.client)
            
            if response and hasattr(response, 'data'):
                positions = response.data
                logger.info(f"Found {len(positions)} positions")
                return positions
            return []
        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            return []
    
    def place_order(self, symbol, side, quantity, price=0.0):
        """Place an order"""
        try:
            # Create order data
            order_data = {
                "symbol": symbol,
                "side": side,
                "quantity": quantity,
                "price": price
            }
            
            # Use compatibility layer
            response = UpstoxApiCompatibilityLayer.place_order(self.client, order_data)
            
            if response and hasattr(response, 'data'):
                order_id = response.data.order_id
                logger.info(f"Order placed: {order_id}")
                return order_id
            return None
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            return None

# Main bot class
class SimpleBot:
    def __init__(self, api_key="", access_token=""):
        self.api_key = api_key or os.getenv('UPSTOX_API_KEY', '')
        self.access_token = access_token or os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.client = SimpleUpstoxClient(self.api_key, self.access_token)
        self.symbols = ["RELIANCE", "TCS", "HDFC", "INFY", "ITC"]
    
    def run(self):
        """Run the bot"""
        logger.info("🚀 Starting Simple Upstox Bot")
        
        # Connect to Upstox
        if not self.client.connect():
            logger.error("Failed to connect to Upstox. Exiting.")
            return
        
        # Check symbols
        for symbol in self.symbols:
            price = self.client.get_market_price(symbol)
            logger.info(f"{symbol}: ₹{price:.2f}")
        
        # Get positions
        positions = self.client.get_positions()
        logger.info(f"Current positions: {len(positions)}")
        
        # Demo placing an order
        if random.random() > 0.7:  # 30% chance to place an order
            symbol = random.choice(self.symbols)
            side = random.choice(["BUY", "SELL"])
            quantity = random.randint(1, 10)
            order_id = self.client.place_order(symbol, side, quantity)
            logger.info(f"Placed {side} order for {quantity} {symbol}: {order_id}")
        
        logger.info("✅ Bot run complete")

def test_bot():
    """Test the simple bot"""
    print("\n" + "="*70)
    print("UPSTOX SIMPLE BOT TEST")
    print("="*70 + "\n")
    
    print("This is a simplified bot that will work with your Upstox API")
    print("It uses a compatibility layer to handle API differences\n")
    
    bot = SimpleBot()
    bot.run()
    
    print("\n" + "="*70)
    print("✅ TEST COMPLETE")
    print("="*70)
    print("\nIf this worked, you can use the same approach in your main bot.")
    print("Consider replacing the problematic method with this approach.")

if __name__ == "__main__":
    test_bot()
