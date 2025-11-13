#!/usr/bin/env python3

print("Script starting...")
print("Loading imports...")

import sys
import os
import time
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import logging

print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")
print(f"Script file: {__file__}")

# Import basic libraries first
print("Loading basic libraries...")
import argparse
import json
import sqlite3
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import math
import statistics

print("Loading numpy...")
try:
    import numpy as np
    print("✓ Numpy loaded successfully")
except ImportError as e:
    print(f"✗ Numpy import failed: {e}")
    print("Installing numpy...")
    os.system("pip install numpy")
    import numpy as np

print("Loading additional libraries...")
try:
    from dotenv import load_dotenv
    print("✓ python-dotenv loaded")
except ImportError:
    print("Installing python-dotenv...")
    os.system("pip install python-dotenv")
    from dotenv import load_dotenv

try:
    import requests
    print("✓ requests loaded")
except ImportError:
    print("Installing requests...")
    os.system("pip install requests")
    import requests

# Skip pandas for now - we don't actually need it for basic trading bot functionality
print("⚠️ Skipping pandas - using built-in data structures")

print("All essential imports completed successfully!")

# =============================================================================
# ENHANCED ENUMS AND DATA CLASSES
# =============================================================================

class TradingMode(Enum):
    PAPER = "paper"
    LIVE = "live"

class SignalAction(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class MarketData:
    symbol: str
    last_price: float
    change_percent: float
    volume: int
    high: float
    low: float
    open: float
    prev_close: float
    timestamp: datetime
    
    @property
    def volatility(self) -> float:
        """Calculate intraday volatility"""
        if self.high == self.low:
            return 0.0
        return ((self.high - self.low) / self.prev_close) * 100

@dataclass
class TechnicalIndicators:
    """Technical analysis indicators for a symbol"""
    symbol: str
    rsi: float = 50.0
    sma_20: float = 0.0
    sma_50: float = 0.0
    ema_12: float = 0.0
    ema_26: float = 0.0
    macd: float = 0.0
    macd_signal: float = 0.0
    atr: float = 0.0
    volume_sma: float = 0.0
    price_momentum: float = 0.0
    trend_strength: float = 0.0
    support_level: float = 0.0
    resistance_level: float = 0.0

@dataclass
class Signal:
    symbol: str
    action: SignalAction
    confidence: float
    entry_price: float
    quantity: int
    execution_strategy: str
    stop_loss: float = 0.0
    take_profit: float = 0.0
    risk_level: RiskLevel = RiskLevel.MEDIUM
    indicators: TechnicalIndicators = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    @property
    def position_value(self) -> float:
        return self.entry_price * self.quantity

# =============================================================================
# LIGHTWEIGHT CONFIGURATION CLASS
# =============================================================================

class Config:
    def __init__(self):
        # Trading Parameters
        self.target_symbols = [
            'RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN',
            'BHARTIARTL', 'ITC', 'KOTAKBANK', 'LT', 'HINDUNILVR', 'AXISBANK'
        ]
        self.max_positions = 10
        self.position_size_percent = 5.0
        self.cycle_interval_sec = 15  # Faster for testing
        self.trading_mode = TradingMode.PAPER
        
        # Risk Management
        self.max_portfolio_risk = 2.0
        self.default_stop_loss_percent = 5.0
        self.default_take_profit_percent = 15.0
        
        # Technical Analysis - OPTIMIZED FOR FAST SIGNALS
        self.rsi_oversold = 35
        self.rsi_overbought = 65
        self.min_confidence = 0.25  # Very low for testing
        
        # Logging
        self.log_level = "INFO"

    @classmethod
    def from_env(cls) -> 'Config':
        """Load configuration"""
        print("Loading configuration...")
        config = cls()
        
        # Override from environment if available
        try:
            load_dotenv()
            config.cycle_interval_sec = int(os.getenv("CYCLE_INTERVAL_SEC", "15"))
            config.min_confidence = float(os.getenv("MIN_CONFIDENCE", "0.25"))
            print(f"Using cycle interval: {config.cycle_interval_sec}s")
            print(f"Using min confidence: {config.min_confidence}")
        except:
            print("Using default configuration")
        
        return config

# =============================================================================
# SIMPLIFIED TECHNICAL ANALYSIS STRATEGY
# =============================================================================

class SimpleTechnicalStrategy:
    def __init__(self, config: Config):
        self.config = config
        self.price_history = {}
        self.min_history = 3  # Very low for immediate signals
        
        # Initialize logging
        self.logger = logging.getLogger(self.__class__.__name__)

    def update_price_history(self, market_data: Dict[str, MarketData]):
        """Update price history"""
        for symbol, data in market_data.items():
            if symbol not in self.price_history:
                self.price_history[symbol] = []
            
            self.price_history[symbol].append(data.last_price)
            
            # Keep only last 50 data points
            if len(self.price_history[symbol]) > 50:
                self.price_history[symbol] = self.price_history[symbol][-50:]

    def calculate_simple_rsi(self, prices: List[float], period: int = 14) -> float:
        """Simple RSI calculation"""
        if len(prices) < period + 1:
            return 50.0
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        if len(gains) < period:
            return 50.0
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_simple_sma(self, prices: List[float], period: int) -> float:
        """Simple moving average"""
        if len(prices) < period:
            return prices[-1] if prices else 0
        return sum(prices[-period:]) / period

    def calculate_indicators(self, symbol: str) -> TechnicalIndicators:
        """Calculate basic indicators"""
        if symbol not in self.price_history or len(self.price_history[symbol]) < self.min_history:
            return TechnicalIndicators(symbol=symbol)
        
        prices = self.price_history[symbol]
        indicators = TechnicalIndicators(symbol=symbol)
        
        try:
            indicators.rsi = self.calculate_simple_rsi(prices)
            indicators.sma_20 = self.calculate_simple_sma(prices, min(20, len(prices)))
            indicators.sma_50 = self.calculate_simple_sma(prices, min(50, len(prices)))
            
            # Simple momentum
            if len(prices) >= 2:
                indicators.price_momentum = ((prices[-1] - prices[-2]) / prices[-2]) * 100
            
            # Simple support/resistance
            if len(prices) >= 5:
                recent_prices = prices[-5:]
                indicators.support_level = min(recent_prices) * 0.99
                indicators.resistance_level = max(recent_prices) * 1.01
            else:
                indicators.support_level = prices[-1] * 0.99
                indicators.resistance_level = prices[-1] * 1.01
                
        except Exception as e:
            self.logger.error(f"Error calculating indicators for {symbol}: {e}")
        
        return indicators

    def generate_signals(self, market_data: Dict[str, MarketData]) -> List[Signal]:
        """Generate simple trading signals"""
        self.update_price_history(market_data)
        signals = []
        
        for symbol, data in market_data.items():
            try:
                indicators = self.calculate_indicators(symbol)
                current_price = data.last_price
                
                # Simple buy conditions
                buy_score = 0
                if indicators.rsi < self.config.rsi_oversold:
                    buy_score += 0.3
                if current_price > indicators.sma_20:
                    buy_score += 0.2
                if indicators.price_momentum > 0:
                    buy_score += 0.2
                if data.change_percent < -2:  # Price dropped significantly
                    buy_score += 0.3
                
                # Simple sell conditions  
                sell_score = 0
                if indicators.rsi > self.config.rsi_overbought:
                    sell_score += 0.3
                if current_price < indicators.sma_20:
                    sell_score += 0.2
                if indicators.price_momentum < 0:
                    sell_score += 0.2
                if data.change_percent > 2:  # Price rose significantly
                    sell_score += 0.3
                
                # Generate signals
                if buy_score >= self.config.min_confidence:
                    quantity = max(1, int(5000 / current_price))  # ~₹5000 position
                    
                    signals.append(Signal(
                        symbol=symbol,
                        action=SignalAction.BUY,
                        confidence=buy_score,
                        entry_price=current_price,
                        quantity=quantity,
                        execution_strategy="simple_buy",
                        stop_loss=current_price * (1 - self.config.default_stop_loss_percent / 100),
                        take_profit=current_price * (1 + self.config.default_take_profit_percent / 100),
                        risk_level=RiskLevel.MEDIUM,
                        indicators=indicators
                    ))
                
                elif sell_score >= self.config.min_confidence:
                    quantity = max(1, int(5000 / current_price))  # ~₹5000 position
                    
                    signals.append(Signal(
                        symbol=symbol,
                        action=SignalAction.SELL,
                        confidence=sell_score,
                        entry_price=current_price,
                        quantity=quantity,
                        execution_strategy="simple_sell",
                        stop_loss=current_price * (1 + self.config.default_stop_loss_percent / 100),
                        take_profit=current_price * (1 - self.config.default_take_profit_percent / 100),
                        risk_level=RiskLevel.MEDIUM,
                        indicators=indicators
                    ))
                
            except Exception as e:
                self.logger.error(f"Error generating signal for {symbol}: {e}")
        
        # Sort by confidence
        signals.sort(key=lambda s: s.confidence, reverse=True)
        return signals[:3]  # Max 3 signals per cycle

# =============================================================================
# SIMPLIFIED API CLIENT
# =============================================================================

class SimpleAPIClient:
    def __init__(self, config: Config):
        self.config = config
        self.paper_balance = 100000.0
        self.paper_positions = []
        
        print("📝 API client initialized in paper trading mode")

    def verify_connection(self) -> Tuple[bool, str]:
        """Test connection"""
        return True, "Paper trading mode - connection simulated"

    def get_market_data(self, symbols: List[str] = None) -> Dict[str, MarketData]:
        """Generate realistic market data"""
        if symbols is None:
            symbols = self.config.target_symbols[:8]  # Limit for performance
        
        market_data = {}
        current_time = datetime.now()
        
        # Base prices for major stocks
        base_prices = {
            'RELIANCE': 2400, 'TCS': 3500, 'INFY': 1400, 'HDFCBANK': 1600, 
            'ICICIBANK': 900, 'SBIN': 550, 'BHARTIARTL': 800, 'ITC': 450,
            'KOTAKBANK': 1800, 'LT': 2200, 'HINDUNILVR': 2600, 'AXISBANK': 1000
        }
        
        for symbol in symbols:
            base_price = base_prices.get(symbol, np.random.uniform(500, 3000))
            
            # Generate realistic price movement
            change_percent = np.random.normal(0, 2)  # ±2% typical movement
            current_price = base_price * (1 + change_percent / 100)
            
            # Generate OHLC
            high = current_price * (1 + abs(np.random.normal(0, 0.01)))
            low = current_price * (1 - abs(np.random.normal(0, 0.01)))
            open_price = current_price * (1 + np.random.normal(0, 0.005))
            prev_close = base_price
            
            # Generate volume
            volume = int(np.random.uniform(100000, 1000000))
            
            market_data[symbol] = MarketData(
                symbol=symbol,
                last_price=round(current_price, 2),
                change_percent=round(change_percent, 2),
                volume=volume,
                high=round(high, 2),
                low=round(low, 2),
                open=round(open_price, 2),
                prev_close=round(prev_close, 2),
                timestamp=current_time
            )
        
        return market_data

    def place_order(self, signal: Signal) -> Dict[str, Any]:
        """Simulate order placement"""
        try:
            # Simple slippage simulation
            slippage = np.random.uniform(-0.001, 0.001)
            execution_price = signal.entry_price * (1 + slippage)
            
            order_value = execution_price * signal.quantity
            
            # Check balance for buy orders
            if signal.action == SignalAction.BUY and order_value > self.paper_balance:
                return {'success': False, 'error': 'Insufficient funds'}
            
            # Simulate successful execution
            order_id = f"PAPER_{int(time.time())}_{np.random.randint(1000, 9999)}"
            
            if signal.action == SignalAction.BUY:
                self.paper_balance -= order_value
            else:
                self.paper_balance += order_value
            
            return {
                'success': True,
                'order_id': order_id,
                'executed_price': execution_price,
                'message': f'Order executed: {signal.action.value} {signal.quantity} {signal.symbol}'
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_account_balance(self) -> float:
        """Get account balance"""
        return self.paper_balance

    def close(self):
        """Close client"""
        pass

# =============================================================================
# SIMPLE DATABASE MANAGER
# =============================================================================

class SimpleDBManager:
    def __init__(self):
        self.db_path = "simple_trading_bot.db"
        self._init_db()

    def _init_db(self):
        """Initialize database"""
        conn = sqlite3.connect(self.db_path)
        
        # Simple trades table
        conn.execute('''CREATE TABLE IF NOT EXISTS trades 
                       (id INTEGER PRIMARY KEY,
                        symbol TEXT,
                        action TEXT,
                        quantity INTEGER,
                        price REAL,
                        timestamp TEXT,
                        status TEXT DEFAULT 'completed')''')
        
        conn.commit()
        conn.close()
        print("✓ Simple database initialized")

    def save_trade(self, signal: Signal, result: Dict) -> int:
        """Save trade"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute('''INSERT INTO trades 
                               (symbol, action, quantity, price, timestamp) 
                               VALUES (?, ?, ?, ?, ?)''',
                             (signal.symbol, signal.action.value, signal.quantity,
                              signal.entry_price, datetime.now().isoformat()))
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return trade_id

    def get_performance_summary(self) -> Dict:
        """Get performance summary"""
        conn = sqlite3.connect(self.db_path)
        
        cursor = conn.execute('SELECT COUNT(*) FROM trades')
        total_trades = cursor.fetchone()[0]
        
        cursor = conn.execute('SELECT action FROM trades')
        trades = cursor.fetchall()
        
        conn.close()
        
        buy_trades = sum(1 for t in trades if t[0] == 'BUY')
        sell_trades = sum(1 for t in trades if t[0] == 'SELL')
        
        return {
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'sell_trades': sell_trades,
            'message': f'Total: {total_trades}, Buy: {buy_trades}, Sell: {sell_trades}'
        }

    def close(self):
        """Close database"""
        pass

# =============================================================================
# MAIN TRADING BOT
# =============================================================================

class SimpleTradingBot:
    def __init__(self, config: Config):
        print("🚀 Initializing Simple Trading Bot...")
        self.config = config
        self.running = False
        self.cycle_count = 0
        self.start_time = datetime.now()
        
        # Initialize components
        self.strategy = SimpleTechnicalStrategy(config)
        self.api_client = SimpleAPIClient(config)
        self.db_manager = SimpleDBManager()
        
        print("✅ All components initialized!")

    def start(self):
        """Start trading bot"""
        self.running = True
        print(f"🚀 Simple Trading Bot STARTED at {self.start_time.strftime('%H:%M:%S')}!")
        print(f"📊 Monitoring {len(self.config.target_symbols)} symbols")
        print(f"⏱️ {self.config.cycle_interval_sec}s cycles, {self.config.min_confidence} min confidence")
        print("Press Ctrl+C to stop\n" + "-"*60)
        
        try:
            self._run_trading_loop()
        except KeyboardInterrupt:
            self.stop()

    def _run_trading_loop(self):
        """Main trading loop"""
        while self.running:
            cycle_start = time.time()
            self.cycle_count += 1
            
            print(f"\n🔄 Cycle {self.cycle_count} at {datetime.now().strftime('%H:%M:%S')}")
            
            try:
                # Get market data
                print("📈 Fetching market data...")
                market_data = self.api_client.get_market_data()
                print(f"✓ Got data for {len(market_data)} symbols")
                
                # Show sample data
                sample_symbols = list(market_data.keys())[:3]
                for symbol in sample_symbols:
                    data = market_data[symbol]
                    print(f"   {symbol}: ₹{data.last_price:.2f} ({data.change_percent:+.2f}%)")
                
                # Generate signals
                print("📊 Generating signals...")
                signals = self.strategy.generate_signals(market_data)
                print(f"✓ Generated {len(signals)} signals")
                
                # Execute trades
                for signal in signals:
                    print(f"📈 {signal.action.value} {signal.symbol} @ ₹{signal.entry_price:.2f} "
                          f"(conf: {signal.confidence:.2f})")
                    
                    result = self.api_client.place_order(signal)
                    if result['success']:
                        trade_id = self.db_manager.save_trade(signal, result)
                        print(f"✅ Trade executed (ID: {trade_id})")
                    else:
                        print(f"❌ Trade failed: {result.get('error', 'Unknown error')}")
                
                # Show status
                balance = self.api_client.get_account_balance()
                print(f"💰 Balance: ₹{balance:,.2f} | Cycle: {self.cycle_count}")
                
                # Sleep
                cycle_time = time.time() - cycle_start
                sleep_time = max(1, self.config.cycle_interval_sec - cycle_time)
                print(f"😴 Sleeping {sleep_time:.1f}s...")
                
                self._sleep(sleep_time)
                
            except Exception as e:
                print(f"❌ Cycle error: {e}")
                time.sleep(5)

    def _sleep(self, seconds: float):
        """Interruptible sleep"""
        end_time = time.time() + seconds
        while time.time() < end_time and self.running:
            time.sleep(min(1, end_time - time.time()))

    def stop(self):
        """Stop bot"""
        print("\n🛑 Stopping bot...")
        self.running = False
        
        # Show final stats
        performance = self.db_manager.get_performance_summary()
        runtime = datetime.now() - self.start_time
        
        print(f"\n📊 FINAL STATS")
        print(f"⏱️ Runtime: {runtime}")
        print(f"🔄 Cycles: {self.cycle_count}")
        print(f"📈 {performance['message']}")
        print(f"💰 Final Balance: ₹{self.api_client.get_account_balance():,.2f}")
        
        self.db_manager.close()
        self.api_client.close()
        print("✅ Bot stopped successfully!")

# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    """Main entry point"""
    print("="*60)
    print("🚀 SIMPLE NSE500 TRADING BOT")
    print("="*60)
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--paper", action="store_true", help="Paper trading mode")
    parser.add_argument("--debug", action="store_true", help="Debug mode")
    parser.add_argument("--performance", action="store_true", help="Show performance")
    
    args = parser.parse_args()
    
    try:
        # Load config
        config = Config.from_env()
        
        if args.performance:
            db = SimpleDBManager()
            perf = db.get_performance_summary()
            print(f"📊 Performance: {perf['message']}")
            return 0
        
        if args.debug:
            print("🐛 Debug mode - testing components...")
            
            # Test API
            api = SimpleAPIClient(config)
            data = api.get_market_data(['RELIANCE', 'TCS'])
            print(f"✓ API test: Got data for {len(data)} symbols")
            
            # Test strategy
            strategy = SimpleTechnicalStrategy(config)
            signals = strategy.generate_signals(data)
            print(f"✓ Strategy test: Generated {len(signals)} signals")
            
            for signal in signals:
                print(f"  {signal.symbol}: {signal.action.value} @ ₹{signal.entry_price:.2f} "
                      f"(conf: {signal.confidence:.2f})")
            
            return 0
        
        # Start bot
        bot = SimpleTradingBot(config)
        bot.start()
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())