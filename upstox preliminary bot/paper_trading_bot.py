#!/usr/bin/env python3
"""
PAPER TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:51:30 UTC
Purpose: Paper trading bot using the final compatibility layer
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Import the compatibility layer
from upstox_final_compatibility import UpstoxCompat

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | PAPER-BOT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

class PaperTradingBot:
    """Paper trading bot that uses the compatibility layer"""
    
    def __init__(self):
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.client = None
        self.is_running = False
        self.market_data = {}
        self.paper_positions = []
        self.orders = []
        
        # Configuration
        self.symbols = [
            "NSE_EQ|INE002A01018",  # RELIANCE
            "NSE_EQ|INE467B01029",  # TCS
            "NSE_EQ|INE009A01021",  # INFY
            "NSE_EQ|INE040A01034",  # HDFCBANK
            "NSE_EQ|INE090A01021"   # ICICIBANK
        ]
        self.cycle_interval = 30  # seconds
        self.max_positions = 5
        self.position_size = 5000  # rupees
        self.paper_balance = 100000  # rupees
    
    def connect(self):
        """Connect to Upstox API"""
        if not self.access_token:
            self.access_token = input("Enter your Upstox access token: ")
        
        self.client = UpstoxCompat.create_client(self.access_token)
        return self.client is not None
    
    def update_market_data(self):
        """Update market data for all symbols"""
        for symbol in self.symbols:
            try:
                response = UpstoxCompat.get_market_data(self.client, symbol)
                if response and hasattr(response, 'data') and symbol in response.data:
                    data = response.data[symbol]
                    price = data.get('last_price', 0.0)
                    
                    # Store in market_data
                    self.market_data[symbol] = {
                        'price': price,
                        'timestamp': datetime.now(),
                        'volume': data.get('volume', 0),
                        'change': data.get('net_change_percentage', 0.0),
                        'bid': data.get('bid_price', price - 5),
                        'ask': data.get('ask_price', price + 5)
                    }
                    
                    logger.info(f"{symbol}: ₹{price:.2f} ({data.get('net_change_percentage', 0.0):+.2f}%)")
                else:
                    logger.warning(f"No data for {symbol}")
            except Exception as e:
                logger.error(f"Error getting data for {symbol}: {e}")
    
    def check_for_signals(self):
        """Check for trading signals"""
        signals = []
        
        for symbol in self.symbols:
            if symbol not in self.market_data:
                continue
            
            # Simple random signal generation for paper trading
            # In a real bot, you would implement your actual trading strategy here
            if random.random() < 0.1:  # 10% chance of signal
                signal_type = random.choice(["BUY", "SELL"])
                confidence = random.uniform(0.6, 0.95)
                
                # Only generate signals for symbols we don't already have positions in
                if signal_type == "BUY" and not self.has_position(symbol):
                    signals.append({
                        'symbol': symbol,
                        'type': signal_type,
                        'price': self.market_data[symbol]['price'],
                        'confidence': confidence
                    })
                elif signal_type == "SELL" and self.has_position(symbol):
                    signals.append({
                        'symbol': symbol,
                        'type': signal_type,
                        'price': self.market_data[symbol]['price'],
                        'confidence': confidence
                    })
        
        return signals
    
    def has_position(self, symbol):
        """Check if we have a position in a symbol"""
        for position in self.paper_positions:
            if position['symbol'] == symbol:
                return True
        return False
    
    def execute_paper_trade(self, signal):
        """Execute a paper trade"""
        symbol = signal['symbol']
        trade_type = signal['type']
        price = signal['price']
        confidence = signal['confidence']
        
        # Calculate quantity based on position size
        quantity = int(self.position_size / price)
        if quantity <= 0:
            logger.warning(f"Calculated quantity is too small for {symbol}")
            return None
        
        # Generate a unique order ID
        order_id = f"PAPER_{int(time.time())}_{random.randint(1000, 9999)}"
        
        # Log the trade
        logger.info(f"PAPER {trade_type}: {quantity} x {symbol} @ ₹{price:.2f} (Conf: {confidence:.2f})")
        
        # Update paper positions
        if trade_type == "BUY":
            # Add to positions
            self.paper_positions.append({
                'symbol': symbol,
                'quantity': quantity,
                'entry_price': price,
                'entry_time': datetime.now(),
                'order_id': order_id
            })
            
            # Update balance
            self.paper_balance -= (price * quantity)
        elif trade_type == "SELL":
            # Find the position
            for i, position in enumerate(self.paper_positions):
                if position['symbol'] == symbol:
                    # Calculate profit/loss
                    entry_price = position['entry_price']
                    pnl = (price - entry_price) * position['quantity']
                    pnl_percent = ((price / entry_price) - 1) * 100
                    
                    logger.info(f"CLOSING: {symbol} with P&L: ₹{pnl:.2f} ({pnl_percent:+.2f}%)")
                    
                    # Update balance
                    self.paper_balance += (price * position['quantity'])
                    
                    # Remove the position
                    self.paper_positions.pop(i)
                    break
        
        # Add to order history
        self.orders.append({
            'order_id': order_id,
            'symbol': symbol,
            'type': trade_type,
            'quantity': quantity,
            'price': price,
            'timestamp': datetime.now()
        })
        
        return order_id
    
    def print_status(self):
        """Print current status"""
        print("\n" + "="*50)
        print(f"PAPER TRADING STATUS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*50)
        
        # Print balance
        print(f"\nPaper Balance: ₹{self.paper_balance:.2f}")
        
        # Print positions
        print(f"\nOpen Positions ({len(self.paper_positions)}):")
        if self.paper_positions:
            for position in self.paper_positions:
                symbol = position['symbol']
                quantity = position['quantity']
                entry_price = position['entry_price']
                
                # Calculate current value if we have market data
                if symbol in self.market_data:
                    current_price = self.market_data[symbol]['price']
                    pnl = (current_price - entry_price) * quantity
                    pnl_percent = ((current_price / entry_price) - 1) * 100
                    print(f"  {symbol}: {quantity} @ ₹{entry_price:.2f} | Current: ₹{current_price:.2f} | P&L: ₹{pnl:.2f} ({pnl_percent:+.2f}%)")
                else:
                    print(f"  {symbol}: {quantity} @ ₹{entry_price:.2f} | Current: No data")
        else:
            print("  No open positions")
        
        # Print recent orders
        recent_orders = self.orders[-5:] if self.orders else []
        print(f"\nRecent Orders ({len(recent_orders)}):")
        if recent_orders:
            for order in reversed(recent_orders):
                print(f"  {order['timestamp'].strftime('%H:%M:%S')} - {order['type']}: {order['quantity']} x {order['symbol']} @ ₹{order['price']:.2f}")
        else:
            print("  No recent orders")
        
        print("\n" + "="*50)
    
    def run(self):
        """Run the paper trading bot"""
        print("\n" + "="*70)
        print("PAPER TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*70 + "\n")
        
        # Connect to Upstox
        print("Connecting to Upstox...")
        if not self.connect():
            print("❌ Failed to connect to Upstox")
            return
        
        # Get initial market data
        print("\nFetching initial market data...")
        self.update_market_data()
        
        # Ask for confirmation
        print("\nPaper Trading Configuration:")
        print(f"- Symbols: {len(self.symbols)} stocks")
        print(f"- Position Size: ₹{self.position_size}")
        print(f"- Paper Balance: ₹{self.paper_balance}")
        print(f"- Max Positions: {self.max_positions}")
        print(f"- Cycle Interval: {self.cycle_interval} seconds")
        
        confirm = input("\nStart paper trading? (y/n): ").lower().strip()
        if confirm != 'y':
            print("Paper trading cancelled")
            return
        
        # Run trading cycles
        print("\nStarting paper trading...")
        self.is_running = True
        cycle_count = 0
        
        try:
            while self.is_running:
                cycle_count += 1
                logger.info(f"Trading cycle {cycle_count} started")
                
                # Update market data
                self.update_market_data()
                
                # Check for signals
                signals = self.check_for_signals()
                if signals:
                    logger.info(f"Found {len(signals)} signals")
                    
                    # Process signals
                    for signal in signals:
                        # Check if we can take more positions for buys
                        if signal['type'] == "BUY" and len(self.paper_positions) >= self.max_positions:
                            logger.info(f"Skipping {signal['symbol']} BUY - max positions reached")
                            continue
                        
                        # Execute trade if confidence is high enough
                        if signal['confidence'] >= 0.75:
                            self.execute_paper_trade(signal)
                
                # Print status every 5 cycles
                if cycle_count % 5 == 0:
                    self.print_status()
                
                # Wait for next cycle
                logger.info(f"Cycle {cycle_count} completed. Waiting {self.cycle_interval} seconds...")
                
                # Check if we should continue
                if cycle_count >= 50:  # Limit to 50 cycles for safety
                    logger.info("Reached maximum cycle count")
                    break
                
                # Ask for continuation every 10 cycles
                if cycle_count % 10 == 0:
                    should_continue = input("\nContinue paper trading? (y/n): ").lower().strip()
                    if should_continue != 'y':
                        logger.info("User requested stop")
                        break
                
                time.sleep(self.cycle_interval)
                
        except KeyboardInterrupt:
            logger.info("User interrupted trading")
        finally:
            self.is_running = False
            
            # Print final status
            self.print_status()
            
            print("\n" + "="*70)
            print("✅ PAPER TRADING COMPLETED")
            print("="*70)
            print("\nThis paper trading bot demonstrates using the compatibility layer")
            print("with real market data. You can now adapt this approach to your main bot.")

if __name__ == "__main__":
    bot = PaperTradingBot()
    bot.run()