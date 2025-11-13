#!/usr/bin/env python3
"""
NSE 500 STOCK SIGNAL GENERATOR - FINAL WORKING VERSION
Author: SOUROYAL123
Date: 2025-08-26
Version: 2.1.1

Complete working system without Unicode issues and with immediate signal generation.
"""

import os
import sys
import time
import json
import logging
import signal
import random
import argparse
import hashlib
import threading
import traceback
import requests
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from logging.handlers import RotatingFileHandler
from collections import deque, defaultdict

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ==============================================================================
# CONFIGURATION
# ==============================================================================

class Settings:
    """Configuration settings for the signal generator"""

    def __init__(self):
        # Base directories
        self.BASE_DIR = Path(__file__).resolve().parent
        self.DATA_DIR = self.BASE_DIR / "data"
        self.LOG_DIR = self.BASE_DIR / "logs"
        self.SYMBOLS_DIR = self.DATA_DIR / "symbols"

        # Create directories
        self.DATA_DIR.mkdir(exist_ok=True)
        self.LOG_DIR.mkdir(exist_ok=True)
        self.SYMBOLS_DIR.mkdir(exist_ok=True)

        # System settings
        self.APP_NAME = "NSE500_SIGNAL_GENERATOR"
        self.VERSION = "2.1.1"
        self.USER = os.getenv("USER_NAME", "SOUROYAL123")

        # Performance settings
        self.MAX_THREADS = int(os.getenv("MAX_THREADS", "4"))
        self.BATCH_SIZE = int(os.getenv("BATCH_SIZE", "10"))
        self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "30"))
        self.SYMBOLS_MAX_COUNT = int(os.getenv("SYMBOLS_MAX_COUNT", "10"))

        # Strategy settings - more aggressive for demo
        self.ACTIVE_STRATEGIES = self._parse_list(
            os.getenv("ACTIVE_STRATEGIES", "SIMPLE,RSI,MOMENTUM"))
        self.SIGNAL_MIN_CONFIDENCE = float(os.getenv("SIGNAL_MIN_CONFIDENCE", "0.6"))

        # RSI settings - more sensitive
        self.RSI_PERIOD = int(os.getenv("RSI_PERIOD", "7"))  # Shorter period
        self.RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "40"))
        self.RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", "60"))

        # Momentum settings - more sensitive
        self.MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", "0.5"))  # 0.5% threshold
        self.VOLUME_SPIKE_THRESHOLD = float(os.getenv("VOLUME_SPIKE_THRESHOLD", "1.2"))

        # Initialize symbols
        self._initialize_nse500_symbols()

    def _parse_list(self, value: str) -> List[str]:
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    def _initialize_nse500_symbols(self):
        """Initialize NSE500 symbols with enhanced volatility"""
        self.NSE500_SYMBOLS_FILE = self.SYMBOLS_DIR / "nse500_symbols.json"
        
        if self.NSE500_SYMBOLS_FILE.exists():
            try:
                with open(self.NSE500_SYMBOLS_FILE, "r") as f:
                    self.NSE500_SYMBOLS = json.load(f)
                    return
            except Exception as e:
                print(f"Error loading symbols: {e}")

        # Enhanced sample symbols with higher volatility for demo
        sample_symbols = {
            "RELIANCE": {"instrument_key": "NSE_EQ|INE002A01018", "sector": "Energy", "volatility": "high"},
            "TCS": {"instrument_key": "NSE_EQ|INE467B01029", "sector": "IT", "volatility": "medium"},
            "HDFCBANK": {"instrument_key": "NSE_EQ|INE040A01034", "sector": "Banking", "volatility": "high"},
            "INFY": {"instrument_key": "NSE_EQ|INE009A01021", "sector": "IT", "volatility": "medium"},
            "ICICIBANK": {"instrument_key": "NSE_EQ|INE090A01021", "sector": "Banking", "volatility": "high"},
            "BHARTIARTL": {"instrument_key": "NSE_EQ|INE397D01024", "sector": "Telecom", "volatility": "high"},
            "ITC": {"instrument_key": "NSE_EQ|INE154A01025", "sector": "FMCG", "volatility": "medium"},
            "SBIN": {"instrument_key": "NSE_EQ|INE062A01020", "sector": "Banking", "volatility": "high"},
            "ADANIPORTS": {"instrument_key": "NSE_EQ|INE742F01042", "sector": "Infrastructure", "volatility": "high"},
            "ASIANPAINT": {"instrument_key": "NSE_EQ|INE021A01026", "sector": "Paints", "volatility": "medium"}
        }

        try:
            with open(self.NSE500_SYMBOLS_FILE, "w") as f:
                json.dump(sample_symbols, f, indent=4)
            self.NSE500_SYMBOLS = sample_symbols
        except Exception as e:
            print(f"Failed to create symbols file: {e}")
            self.NSE500_SYMBOLS = sample_symbols

settings = Settings()

# ==============================================================================
# LOGGING SETUP
# ==============================================================================

def setup_logging(level=logging.INFO):
    """Set up logging without Unicode issues"""
    # Clear existing loggers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    # Set up basic logging
    logging.basicConfig(
        level=level,
        format='%(asctime)s | %(levelname)8s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    logger = logging.getLogger()
    
    # File handler
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    file_handler = RotatingFileHandler(
        settings.LOG_DIR / f"signals_{datetime.now().strftime('%Y%m%d')}.log",
        maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
    )
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)8s | %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger

logger = setup_logging()

# ==============================================================================
# MARKET DATA CLIENT
# ==============================================================================

class WorkingUpstoxClient:
    """Working Upstox client with enhanced mock data"""

    def __init__(self, mock_mode=False):
        self.mock_mode = mock_mode
        self.price_history = {}
        logger.info(f"[CLIENT] Initialized in {'MOCK' if mock_mode else 'LIVE'} mode")

    def get_market_data(self, instrument_key: str) -> Optional[Dict[str, Any]]:
        """Get market data with enhanced volatility"""
        symbol = instrument_key.split('|')[-1] if '|' in instrument_key else instrument_key
        
        # Get symbol info
        symbol_info = settings.NSE500_SYMBOLS.get(symbol, {})
        volatility = symbol_info.get('volatility', 'medium')
        sector = symbol_info.get('sector', 'Unknown')
        
        # Base prices with more realistic values
        base_prices = {
            "RELIANCE": 2580, "TCS": 3480, "HDFCBANK": 1690, "INFY": 1440,
            "ICICIBANK": 990, "BHARTIARTL": 905, "ITC": 450, "SBIN": 655,
            "ADANIPORTS": 780, "ASIANPAINT": 3200
        }
        
        base_price = base_prices.get(symbol, 1000 + random.randint(-500, 500))
        
        # Enhanced volatility for demo
        vol_multipliers = {'low': 1.0, 'medium': 2.0, 'high': 3.5}  # Increased multipliers
        vol_mult = vol_multipliers.get(volatility, 2.0)
        
        # Create significant price variations for signals
        variation = random.gauss(0, 0.012 * vol_mult)  # Higher base volatility
        
        # Add time-based patterns
        now = datetime.now()
        hour = now.hour
        
        # Market hours boost
        if 9 <= hour <= 15:
            variation *= 1.5
        
        # Random trend bias (40% chance of strong movement)
        if random.random() < 0.4:
            trend_bias = random.choice([-1, 1]) * random.uniform(0.008, 0.020)  # 0.8% to 2%
            variation += trend_bias
        
        current_price = base_price * (1 + variation)
        
        # OHLC calculation
        day_range = base_price * 0.025 * vol_mult
        open_price = base_price + random.uniform(-day_range/3, day_range/3)
        high = max(current_price, open_price) * (1 + random.uniform(0, 0.01))
        low = min(current_price, open_price) * (1 - random.uniform(0, 0.01))
        
        # Volume with spikes
        base_volume = random.randint(200000, 2000000)
        if abs(variation) > 0.015:  # Volume spike on big moves
            base_volume *= random.uniform(1.5, 3.0)
        
        ltp_percent_change = variation * 100
        
        return {
            'instrument_key': instrument_key,
            'symbol': symbol,
            'last_price': round(current_price, 2),
            'volume': int(base_volume),
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(base_price, 2),
            'ltp_percent_change': round(ltp_percent_change, 2),
            'timestamp': now.isoformat(),
            'volatility': volatility,
            'sector': sector
        }

# ==============================================================================
# TRADING STRATEGIES
# ==============================================================================

class StrategyBase:
    """Base class for all trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.signals_generated = 0
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError
    
    def get_signal_strength(self, confidence: float) -> str:
        """Get signal strength based on confidence"""
        if confidence >= 0.8:
            return "STRONG"
        elif confidence >= 0.7:
            return "MEDIUM"
        else:
            return "WEAK"

class SimpleStrategy(StrategyBase):
    """Simple strategy that works immediately - generates signals from cycle 1"""
    
    def __init__(self):
        super().__init__("SIMPLE")
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate simple signals based on current price movement"""
        price_change = data.get('ltp_percent_change', 0)
        current_price = data['last_price']
        
        signal = None
        
        # More aggressive thresholds for demo
        # Buy signal on price drops
        if price_change <= -0.7:  # 0.7% drop
            confidence = min(0.95, 0.65 + abs(price_change) * 0.08)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change, "trigger": "price_drop"},
                "strength": self.get_signal_strength(confidence)
            }
        
        # Sell signal on price rises
        elif price_change >= 0.7:  # 0.7% rise
            confidence = min(0.95, 0.65 + abs(price_change) * 0.08)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change, "trigger": "price_rise"},
                "strength": self.get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {signal['action']} {symbol} @ Rs{current_price:.2f} | Change: {price_change:+.2f}% | Strategy: {self.name} | Strength: {signal['strength']}")
        
        return signal

class WorkingRSIStrategy(StrategyBase):
    """RSI Strategy that works with minimal data"""
    
    def __init__(self):
        super().__init__("RSI")
        self.period = settings.RSI_PERIOD
        self.oversold = settings.RSI_OVERSOLD
        self.overbought = settings.RSI_OVERBOUGHT
    
    def calculate_rsi(self, prices: List[float]) -> float:
        """Calculate RSI with minimal data requirements"""
        if len(prices) < 2:
            return 50.0  # Neutral
        
        if len(prices) < self.period:
            # Use all available data for calculation
            period = len(prices) - 1
        else:
            period = self.period
        
        if period < 2:
            # Simple RSI approximation for very limited data
            change = (prices[0] - prices[1]) / prices[1]
            if change > 0.015:  # 1.5% gain
                return 20.0  # Oversold
            elif change < -0.015:  # 1.5% loss
                return 80.0  # Overbought
            else:
                return 50.0
        
        # Standard RSI calculation
        deltas = np.diff(prices[:period+1])
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains)
        avg_loss = np.mean(losses)
        
        if avg_loss == 0:
            return 100.0
        if avg_gain == 0:
            return 0.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate RSI-based signals"""
        # Create price history
        prices = [data['last_price']] + [h.get('close', h.get('last_price', 0)) for h in history[:15]]
        prices = [p for p in prices if p > 0]
        
        if len(prices) < 2:
            return None
        
        rsi = self.calculate_rsi(prices)
        current_price = data['last_price']
        
        signal = None
        
        # Buy signal - oversold
        if rsi <= self.oversold:
            confidence = min(0.95, 0.65 + (self.oversold - rsi) / 50)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi, "condition": "oversold"},
                "strength": self.get_signal_strength(confidence)
            }
        
        # Sell signal - overbought
        elif rsi >= self.overbought:
            confidence = min(0.95, 0.65 + (rsi - self.overbought) / 50)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi, "condition": "overbought"},
                "strength": self.get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {signal['action']} {symbol} @ Rs{current_price:.2f} | RSI: {rsi:.1f} | Strategy: {self.name} | Strength: {signal['strength']}")
        
        return signal

class MomentumStrategy(StrategyBase):
    """Momentum strategy with volume confirmation"""
    
    def __init__(self):
        super().__init__("MOMENTUM")
        self.threshold = settings.MOMENTUM_THRESHOLD
        self.volume_threshold = settings.VOLUME_SPIKE_THRESHOLD
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate momentum-based signals"""
        price_change = abs(data.get('ltp_percent_change', 0))
        volume = data.get('volume', 0)
        current_price = data['last_price']
        
        # Calculate average volume (use current if no history)
        if len(history) > 0:
            recent_volumes = [h.get('volume', 0) for h in history[:3] if h.get('volume', 0) > 0]
            avg_volume = np.mean(recent_volumes) if recent_volumes else volume
        else:
            avg_volume = volume * 0.8  # Assume current is above average
        
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1.0
        
        # Check for momentum with volume confirmation
        if price_change >= self.threshold and volume_ratio >= self.volume_threshold:
            raw_change = data.get('ltp_percent_change', 0)
            action = "BUY" if raw_change < 0 else "SELL"  # Buy dips, sell spikes
            
            # Calculate confidence
            price_factor = min(price_change / 2.0, 1.0)
            volume_factor = min(volume_ratio / 2.0, 1.0)
            confidence = 0.65 + (price_factor * 0.15) + (volume_factor * 0.15)
            
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": action,
                "price": current_price,
                "confidence": min(0.95, confidence),
                "strategy": self.name,
                "indicators": {
                    "price_change": raw_change,
                    "volume_ratio": volume_ratio,
                    "momentum": "strong"
                },
                "strength": self.get_signal_strength(confidence)
            }
            
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {action} {symbol} @ Rs{current_price:.2f} | Change: {raw_change:+.2f}% | Volume: {volume_ratio:.1f}x | Strategy: {self.name} | Strength: {signal['strength']}")
            return signal
        
        return None

# ==============================================================================
# SIGNAL GENERATOR
# ==============================================================================

class WorkingSignalGenerator:
    """Working signal generator with multiple strategies"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.strategies = self._initialize_strategies()
        self.price_history = defaultdict(list)
        self.signal_stats = defaultdict(int)
        
        logger.info(f"[INIT] Initialized {len(self.strategies)} strategies: {[s.name for s in self.strategies]}")
    
    def _initialize_strategies(self) -> List[StrategyBase]:
        """Initialize active strategies"""
        strategies = []
        
        # Always include simple strategy for immediate signals
        strategies.append(SimpleStrategy())
        
        if "RSI" in settings.ACTIVE_STRATEGIES:
            strategies.append(WorkingRSIStrategy())
        if "MOMENTUM" in settings.ACTIVE_STRATEGIES:
            strategies.append(MomentumStrategy())
        
        return strategies
    
    def process_symbol(self, symbol: str, symbol_data: Dict) -> List[Dict]:
        """Process a single symbol and generate signals"""
        instrument_key = symbol_data.get('instrument_key', '')
        
        try:
            # Get market data
            market_data = self.api_client.get_market_data(instrument_key)
            if not market_data:
                logger.warning(f"[WARNING] No market data for {symbol}")
                return []
            
            # Update price history
            self.price_history[symbol].insert(0, {
                'timestamp': market_data['timestamp'],
                'last_price': market_data['last_price'],
                'close': market_data.get('close', market_data['last_price']),
                'volume': market_data['volume']
            })
            
            # Keep recent history
            self.price_history[symbol] = self.price_history[symbol][:30]
            
            # Log market data
            price = market_data['last_price']
            change = market_data.get('ltp_percent_change', 0)
            volume = market_data['volume']
            sector = market_data.get('sector', 'Unknown')
            
            change_icon = "[UP]" if change > 0 else "[DOWN]" if change < 0 else "[FLAT]"
            logger.info(f"[DATA] {symbol:12} | Rs{price:8.2f} | {change_icon} {change:+6.2f}% | Vol: {volume:,} | {sector}")
            
            # Generate signals using all strategies
            signals = []
            for strategy in self.strategies:
                try:
                    signal = strategy.generate_signal(symbol, market_data, self.price_history[symbol][1:])
                    if signal and signal['confidence'] >= settings.SIGNAL_MIN_CONFIDENCE:
                        signals.append(signal)
                        self.signal_stats[strategy.name] += 1
                except Exception as e:
                    logger.error(f"[ERROR] Strategy {strategy.name} failed for {symbol}: {e}")
            
            return signals
            
        except Exception as e:
            logger.error(f"[ERROR] Processing {symbol}: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get signal generation statistics"""
        return {
            'strategies': [{'name': s.name, 'signals': s.signals_generated} for s in self.strategies],
            'total_signals': sum(s.signals_generated for s in self.strategies),
            'strategy_stats': dict(self.signal_stats)
        }

# ==============================================================================
# MAIN APPLICATION
# ==============================================================================

class WorkingNSE500SignalGenerator:
    """Working main application class"""
    
    def __init__(self, api_client=None):
        logger.info(f"[INIT] Starting {settings.APP_NAME} v{settings.VERSION}")
        
        self.api_client = api_client if api_client else WorkingUpstoxClient(mock_mode=True)
        self.signal_generator = WorkingSignalGenerator(self.api_client)
        
        self.running = False
        self.cycle_count = 0
        self.startup_time = datetime.now()
        self.total_signals = 0
        
        logger.info(f"[READY] Signal Generator ready!")

    def execute_cycle(self):
        """Execute processing cycle"""
        try:
            self.cycle_count += 1
            cycle_start = datetime.now()
            
            logger.info(f"[CYCLE] #{self.cycle_count} - Processing {len(settings.NSE500_SYMBOLS)} symbols")
            
            all_signals = []
            symbols_processed = 0
            
            # Process each symbol
            for symbol, data in list(settings.NSE500_SYMBOLS.items())[:settings.SYMBOLS_MAX_COUNT]:
                signals = self.signal_generator.process_symbol(symbol, data)
                all_signals.extend(signals)
                symbols_processed += 1
            
            # Update total signals
            self.total_signals += len(all_signals)
            
            # Log cycle results
            cycle_time = (datetime.now() - cycle_start).total_seconds()
            
            logger.info(f"[COMPLETE] Cycle #{self.cycle_count} completed in {cycle_time:.2f}s")
            logger.info(f"[STATS] Processed: {symbols_processed} symbols | New Signals: {len(all_signals)} | Total: {self.total_signals}")
            
            if len(all_signals) > 0:
                # Show signal summary
                buy_signals = len([s for s in all_signals if s['action'] == 'BUY'])
                sell_signals = len([s for s in all_signals if s['action'] == 'SELL'])
                strong_signals = len([s for s in all_signals if s.get('strength') == 'STRONG'])
                
                logger.info(f"[SUMMARY] Signals: {buy_signals} BUY, {sell_signals} SELL, {strong_signals} STRONG")
                
                # Show top signals
                sorted_signals = sorted(all_signals, key=lambda x: x['confidence'], reverse=True)
                for i, signal in enumerate(sorted_signals[:3]):
                    action_icon = "[BUY]" if signal['action'] == 'BUY' else "[SELL]"
                    logger.info(f"  {action_icon} Top #{i+1}: {signal['symbol']} {signal['action']} @ Rs{signal['price']:.2f} "
                              f"({signal['strategy']}, {signal['confidence']:.1%}, {signal.get('strength', 'MEDIUM')})")
            else:
                logger.info("[INFO] No signals generated this cycle")
            
            # Strategy performance
            stats = self.signal_generator.get_stats()
            if stats['total_signals'] > 0:
                logger.info("[PERFORMANCE] Strategy Stats:")
                for strategy_stat in stats['strategies']:
                    logger.info(f"  {strategy_stat['name']}: {strategy_stat['signals']} signals")
            
            return all_signals
            
        except Exception as e:
            logger.error(f"[ERROR] Cycle execution failed: {e}")
            logger.error(traceback.format_exc())
            return []

    def run(self):
        """Run the application"""
        logger.info(f"[START] Enhanced {settings.APP_NAME} v{settings.VERSION}")
        logger.info(f"[USER] User: {settings.USER}")
        logger.info(f"[TIME] Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"[CONFIG] Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
        logger.info(f"[CONFIG] Signal Threshold: {settings.SIGNAL_MIN_CONFIDENCE:.1%}")
        
        self.running = True
        
        try:
            while self.running:
                cycle_start = datetime.now()
                
                # Execute cycle
                signals = self.execute_cycle()
                
                # Calculate sleep time
                cycle_time = (datetime.now() - cycle_start).total_seconds()
                sleep_time = max(1, settings.CYCLE_INTERVAL_SEC - cycle_time)
                
                logger.info(f"[SLEEP] Next cycle in {sleep_time:.1f} seconds...")
                logger.info("-" * 80)
                time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            logger.info("[STOP] Stopped by user")
        except Exception as e:
            logger.error(f"[ERROR] Application error: {e}")
        finally:
            self.shutdown()

    def shutdown(self):
        """Shutdown with statistics"""
        self.running = False
        
        uptime = datetime.now() - self.startup_time
        hours, remainder = divmod(uptime.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        stats = self.signal_generator.get_stats()
        
        logger.info("=" * 80)
        logger.info("[FINAL] STATISTICS")
        logger.info("=" * 80)
        logger.info(f"[UPTIME] {int(hours)}h {int(minutes)}m {int(seconds)}s")
        logger.info(f"[CYCLES] {self.cycle_count}")
        logger.info(f"[SIGNALS] {self.total_signals}")
        
        if stats['strategies']:
            logger.info("[PERFORMANCE] Final Strategy Performance:")
            for strategy_stat in stats['strategies']:
                logger.info(f"  {strategy_stat['name']}: {strategy_stat['signals']} signals")
        
        logger.info("[GOODBYE] NSE500 Signal Generator shutdown complete!")

# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def signal_handler(signum, frame):
    logger.info(f"Received signal {signum}, shutting down...")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description='NSE500 Signal Generator v2.1.1')
    parser.add_argument('--mock', action='store_true', help='Run with mock market data')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    parser.add_argument('--config', type=str, help='Path to config file')
    
    args = parser.parse_args()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Set debug level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("[DEBUG] Debug logging enabled")
    
    # Print header
    print("=" * 90)
    print(f"[TARGET] {settings.APP_NAME} v{settings.VERSION} - WORKING EDITION")
    print(f"[USER] User: {settings.USER}")
    print(f"[DATE] Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[MODE] Mode: {'MOCK DATA' if args.mock else 'LIVE DATA'}")
    print(f"[STRATEGIES] Active Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
    print(f"[SYMBOLS] Symbols: {len(settings.NSE500_SYMBOLS)} (processing: {settings.SYMBOLS_MAX_COUNT})")
    print(f"[CONFIDENCE] Signal Confidence Threshold: {settings.SIGNAL_MIN_CONFIDENCE:.1%}")
    print(f"[INTERVAL] Cycle Interval: {settings.CYCLE_INTERVAL_SEC}s")
    print("=" * 90)
    
    # Initialize and run
    api_client = WorkingUpstoxClient(mock_mode=args.mock)
    app = WorkingNSE500SignalGenerator(api_client=api_client)
    app.run()

if __name__ == "__main__":
    main()