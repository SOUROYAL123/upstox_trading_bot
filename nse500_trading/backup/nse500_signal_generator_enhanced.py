#!/usr/bin/env python3
"""
NSE 500 STOCK SIGNAL GENERATOR - ENHANCED VERSION
Author: SOUROYAL123
Date: 2025-08-26
Version: 2.1.0

Enhanced production-ready system that generates buy/sell signals for NSE stocks
with improved signal detection, detailed logging, and multiple strategies.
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
import pandas as pd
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
# ENHANCED CONFIGURATION
# ==============================================================================

class Settings:
    """Enhanced configuration settings"""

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
        self.VERSION = "2.1.0"
        self.USER = os.getenv("USER_NAME", "SOUROYAL123")

        # Performance settings
        self.MAX_THREADS = int(os.getenv("MAX_THREADS", "4"))
        self.BATCH_SIZE = int(os.getenv("BATCH_SIZE", "10"))
        self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "30"))  # Faster for demo
        self.SYMBOLS_MAX_COUNT = int(os.getenv("SYMBOLS_MAX_COUNT", "10"))

        # Enhanced Strategy settings
        self.ACTIVE_STRATEGIES = self._parse_list(
            os.getenv("ACTIVE_STRATEGIES", "RSI,MA_CROSSOVER,PRICE_MOMENTUM"))
        self.SIGNAL_MIN_CONFIDENCE = float(os.getenv("SIGNAL_MIN_CONFIDENCE", "0.6"))  # Lower threshold

        # RSI Strategy settings
        self.RSI_PERIOD = int(os.getenv("RSI_PERIOD", "14"))
        self.RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "35"))  # Less restrictive
        self.RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", "65"))  # Less restrictive

        # Moving Average settings
        self.MA_SHORT_PERIOD = int(os.getenv("MA_SHORT_PERIOD", "5"))   # Shorter for quicker signals
        self.MA_LONG_PERIOD = int(os.getenv("MA_LONG_PERIOD", "20"))    # Shorter for quicker signals

        # Price Momentum settings
        self.MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", "0.5"))  # 0.5% threshold
        self.VOLUME_SPIKE_THRESHOLD = float(os.getenv("VOLUME_SPIKE_THRESHOLD", "1.2"))  # 20% above average

        # Signal strength levels
        self.SIGNAL_STRONG_THRESHOLD = 0.8
        self.SIGNAL_MEDIUM_THRESHOLD = 0.7
        self.SIGNAL_WEAK_THRESHOLD = 0.6

        # Initialize symbols
        self._initialize_nse500_symbols()

    def _parse_list(self, value: str) -> List[str]:
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    def _initialize_nse500_symbols(self):
        """Initialize with enhanced sample symbols"""
        self.NSE500_SYMBOLS_FILE = self.SYMBOLS_DIR / "nse500_symbols.json"
        
        if self.NSE500_SYMBOLS_FILE.exists():
            try:
                with open(self.NSE500_SYMBOLS_FILE, "r") as f:
                    self.NSE500_SYMBOLS = json.load(f)
                    return
            except Exception as e:
                print(f"Error loading symbols: {e}")

        # Enhanced sample with more variety
        sample_symbols = {
            "RELIANCE": {"instrument_key": "NSE_EQ|INE002A01018", "sector": "Energy", "volatility": "medium"},
            "TCS": {"instrument_key": "NSE_EQ|INE467B01029", "sector": "IT", "volatility": "low"},
            "HDFCBANK": {"instrument_key": "NSE_EQ|INE040A01034", "sector": "Banking", "volatility": "medium"},
            "INFY": {"instrument_key": "NSE_EQ|INE009A01021", "sector": "IT", "volatility": "low"},
            "ICICIBANK": {"instrument_key": "NSE_EQ|INE090A01021", "sector": "Banking", "volatility": "high"},
            "BHARTIARTL": {"instrument_key": "NSE_EQ|INE397D01024", "sector": "Telecom", "volatility": "high"},
            "ITC": {"instrument_key": "NSE_EQ|INE154A01025", "sector": "FMCG", "volatility": "low"},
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
# ENHANCED LOGGING
# ==============================================================================

def setup_enhanced_logging(level=logging.INFO):
    """Enhanced logging with multiple handlers"""
    # Clear existing loggers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s | %(levelname)8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    logger = logging.getLogger()
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)8s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    file_handler = RotatingFileHandler(
        settings.LOG_DIR / f"signals_{datetime.now().strftime('%Y%m%d')}.log",
        maxBytes=10*1024*1024, backupCount=5
    )
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)8s | %(name)s | %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger

logger = setup_enhanced_logging()

# ==============================================================================
# ENHANCED MARKET DATA CLIENT
# ==============================================================================

class EnhancedUpstoxClient:
    """Enhanced Upstox client with better mock data"""

    def __init__(self, mock_mode=False):
        self.mock_mode = mock_mode
        self.price_history = {}  # Store price history for technical analysis
        logger.info(f"🔧 Client initialized in {'MOCK' if mock_mode else 'LIVE'} mode")

    def get_market_data(self, instrument_key: str) -> Optional[Dict[str, Any]]:
        """Get enhanced market data"""
        if self.mock_mode:
            return self._get_enhanced_mock_data(instrument_key)
        else:
            # Real API implementation would go here
            logger.warning("Live mode not implemented, using mock data")
            return self._get_enhanced_mock_data(instrument_key)

    def _get_enhanced_mock_data(self, instrument_key: str) -> Dict[str, Any]:
        """Generate enhanced mock data with trends and patterns"""
        try:
            from mock_data_enhanced import get_enhanced_mock_data
            return get_enhanced_mock_data(instrument_key, self.price_history)
        except ImportError:
            return self._fallback_mock_data(instrument_key)

    def _fallback_mock_data(self, instrument_key: str) -> Dict[str, Any]:
        """Fallback mock data generator"""
        symbol = instrument_key.split('|')[-1] if '|' in instrument_key else instrument_key
        
        # Get symbol volatility
        symbol_info = settings.NSE500_SYMBOLS.get(symbol, {})
        volatility = symbol_info.get('volatility', 'medium')
        
        # Volatility multipliers
        vol_multipliers = {'low': 0.5, 'medium': 1.0, 'high': 1.8}
        vol_mult = vol_multipliers.get(volatility, 1.0)
        
        # Base prices
        base_prices = {
            "RELIANCE": 2580, "TCS": 3480, "HDFCBANK": 1690, "INFY": 1440,
            "ICICIBANK": 990, "BHARTIARTL": 905, "ITC": 450, "SBIN": 655,
            "ADANIPORTS": 780, "ASIANPAINT": 3200
        }
        
        base_price = base_prices.get(symbol, 1000 + random.randint(-500, 500))
        
        # Enhanced price variation with trend
        now = datetime.now()
        time_factor = (now.hour * 60 + now.minute) / (24 * 60)  # 0 to 1
        
        # Simulate intraday trend
        trend_factor = np.sin(2 * np.pi * time_factor) * 0.01  # ±1% trend
        
        # Random variation
        random_variation = random.gauss(0, 0.015 * vol_mult)  # Gaussian distribution
        
        # Combine factors
        total_variation = trend_factor + random_variation
        current_price = base_price * (1 + total_variation)
        
        # OHLC calculation
        day_range = base_price * 0.02 * vol_mult  # 2% range adjusted by volatility
        open_price = base_price + random.uniform(-day_range/2, day_range/2)
        high = max(current_price, open_price) + random.uniform(0, day_range/4)
        low = min(current_price, open_price) - random.uniform(0, day_range/4)
        
        # Volume with patterns
        base_volume = random.randint(100000, 1000000)
        if volatility == 'high':
            base_volume *= 2
        
        # Volume spikes (20% chance)
        if random.random() < 0.2:
            base_volume *= random.uniform(1.5, 3.0)
        
        return {
            'instrument_key': instrument_key,
            'symbol': symbol,
            'last_price': round(current_price, 2),
            'volume': int(base_volume),
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(base_price, 2),  # Previous close
            'ltp_percent_change': round(total_variation * 100, 2),
            'timestamp': now.isoformat(),
            'volatility': volatility,
            'sector': symbol_info.get('sector', 'Unknown')
        }

# ==============================================================================
# ENHANCED TRADING STRATEGIES
# ==============================================================================

class StrategyBase:
    """Base class for trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.signals_generated = 0
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

class RSIStrategy(StrategyBase):
    """RSI-based strategy with enhanced detection"""
    
    def __init__(self):
        super().__init__("RSI")
        self.period = settings.RSI_PERIOD
        self.oversold = settings.RSI_OVERSOLD
        self.overbought = settings.RSI_OVERBOUGHT
    
    def calculate_rsi(self, prices: List[float]) -> float:
        """Calculate RSI from price list"""
        if len(prices) < self.period + 1:
            return 50.0  # Neutral RSI for insufficient data
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-self.period:])
        avg_loss = np.mean(losses[-self.period:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate RSI-based signal"""
        # Create price history
        prices = [data['close']] + [h.get('close', h.get('last_price', 0)) for h in history[:20]]
        prices = [p for p in prices if p > 0]  # Remove zero prices
        
        if len(prices) < 5:
            logger.debug(f"{symbol}: Insufficient price history for RSI")
            return None
        
        rsi = self.calculate_rsi(prices)
        current_price = data['last_price']
        
        logger.debug(f"{symbol}: RSI={rsi:.1f}, Price=₹{current_price:.2f}")
        
        signal = None
        
        # Buy signal - oversold condition
        if rsi <= self.oversold:
            confidence = min(0.95, 0.6 + (self.oversold - rsi) / 50)  # Higher confidence for more oversold
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi, "condition": "oversold"},
                "strength": self._get_signal_strength(confidence)
            }
        
        # Sell signal - overbought condition
        elif rsi >= self.overbought:
            confidence = min(0.95, 0.6 + (rsi - self.overbought) / 50)  # Higher confidence for more overbought
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi, "condition": "overbought"},
                "strength": self._get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"🎯 RSI Signal: {signal['action']} {symbol} @ ₹{current_price:.2f} (RSI: {rsi:.1f}, Strength: {signal['strength']})")
        
        return signal
    
    def _get_signal_strength(self, confidence: float) -> str:
        """Determine signal strength"""
        if confidence >= settings.SIGNAL_STRONG_THRESHOLD:
            return "STRONG"
        elif confidence >= settings.SIGNAL_MEDIUM_THRESHOLD:
            return "MEDIUM"
        else:
            return "WEAK"

class MACrossoverStrategy(StrategyBase):
    """Moving Average Crossover Strategy"""
    
    def __init__(self):
        super().__init__("MA_CROSSOVER")
        self.short_period = settings.MA_SHORT_PERIOD
        self.long_period = settings.MA_LONG_PERIOD
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate MA crossover signal"""
        # Create price history
        prices = [data['last_price']] + [h.get('close', h.get('last_price', 0)) for h in history[:self.long_period + 5]]
        prices = [p for p in prices if p > 0]
        
        if len(prices) < self.long_period + 2:
            logger.debug(f"{symbol}: Insufficient data for MA crossover")
            return None
        
        # Calculate moving averages
        short_ma = np.mean(prices[:self.short_period])
        long_ma = np.mean(prices[:self.long_period])
        
        # Previous MAs for crossover detection
        prev_short_ma = np.mean(prices[1:self.short_period + 1])
        prev_long_ma = np.mean(prices[1:self.long_period + 1])
        
        current_price = data['last_price']
        
        logger.debug(f"{symbol}: Short MA={short_ma:.2f}, Long MA={long_ma:.2f}")
        
        signal = None
        
        # Golden Cross - short MA crosses above long MA
        if prev_short_ma <= prev_long_ma and short_ma > long_ma:
            price_above_ma = (current_price - long_ma) / long_ma
            confidence = min(0.9, 0.65 + abs(price_above_ma) * 2)
            
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"short_ma": short_ma, "long_ma": long_ma, "crossover": "golden"},
                "strength": self._get_signal_strength(confidence)
            }
        
        # Death Cross - short MA crosses below long MA
        elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
            price_below_ma = (long_ma - current_price) / long_ma
            confidence = min(0.9, 0.65 + abs(price_below_ma) * 2)
            
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"short_ma": short_ma, "long_ma": long_ma, "crossover": "death"},
                "strength": self._get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"📊 MA Signal: {signal['action']} {symbol} @ ₹{current_price:.2f} ({signal['indicators']['crossover']} cross, Strength: {signal['strength']})")
        
        return signal
    
    def _get_signal_strength(self, confidence: float) -> str:
        if confidence >= settings.SIGNAL_STRONG_THRESHOLD:
            return "STRONG"
        elif confidence >= settings.SIGNAL_MEDIUM_THRESHOLD:
            return "MEDIUM"
        else:
            return "WEAK"

class PriceMomentumStrategy(StrategyBase):
    """Price momentum strategy with volume confirmation"""
    
    def __init__(self):
        super().__init__("PRICE_MOMENTUM")
        self.threshold = settings.MOMENTUM_THRESHOLD
        self.volume_threshold = settings.VOLUME_SPIKE_THRESHOLD
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate momentum-based signal"""
        price_change = abs(data.get('ltp_percent_change', 0))
        volume = data.get('volume', 0)
        current_price = data['last_price']
        
        # Calculate average volume from history
        recent_volumes = [h.get('volume', 0) for h in history[:5] if h.get('volume', 0) > 0]
        avg_volume = np.mean(recent_volumes) if recent_volumes else volume
        
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1.0
        
        logger.debug(f"{symbol}: Price change={price_change:.2f}%, Volume ratio={volume_ratio:.2f}")
        
        # Check for momentum with volume confirmation
        if price_change >= self.threshold and volume_ratio >= self.volume_threshold:
            # Determine direction
            raw_change = data.get('ltp_percent_change', 0)
            action = "BUY" if raw_change < 0 else "SELL"  # Buy on dips, Sell on spikes
            
            # Calculate confidence based on magnitude and volume
            price_factor = min(price_change / 3.0, 1.0)  # Max at 3% change
            volume_factor = min(volume_ratio / 2.0, 1.0)  # Max at 2x volume
            confidence = 0.6 + (price_factor * 0.2) + (volume_factor * 0.2)
            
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
                "strength": self._get_signal_strength(confidence)
            }
            
            self.signals_generated += 1
            logger.info(f"⚡ Momentum Signal: {action} {symbol} @ ₹{current_price:.2f} (Change: {raw_change:+.2f}%, Vol: {volume_ratio:.1f}x, Strength: {signal['strength']})")
            return signal
        
        return None
    
    def _get_signal_strength(self, confidence: float) -> str:
        if confidence >= settings.SIGNAL_STRONG_THRESHOLD:
            return "STRONG"
        elif confidence >= settings.SIGNAL_MEDIUM_THRESHOLD:
            return "MEDIUM"
        else:
            return "WEAK"

# ==============================================================================
# ENHANCED SIGNAL GENERATOR
# ==============================================================================

class EnhancedSignalGenerator:
    """Enhanced signal generator with multiple strategies"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.strategies = self._initialize_strategies()
        self.price_history = defaultdict(list)
        self.signal_stats = defaultdict(int)
        
        logger.info(f"📈 Initialized {len(self.strategies)} strategies: {[s.name for s in self.strategies]}")
    
    def _initialize_strategies(self) -> List[StrategyBase]:
        """Initialize active strategies"""
        strategies = []
        
        if "RSI" in settings.ACTIVE_STRATEGIES:
            strategies.append(RSIStrategy())
        if "MA_CROSSOVER" in settings.ACTIVE_STRATEGIES:
            strategies.append(MACrossoverStrategy())
        if "PRICE_MOMENTUM" in settings.ACTIVE_STRATEGIES:
            strategies.append(PriceMomentumStrategy())
        
        return strategies
    
    def process_symbol(self, symbol: str, symbol_data: Dict) -> List[Dict]:
        """Process a single symbol and generate signals"""
        instrument_key = symbol_data.get('instrument_key', '')
        
        try:
            # Get market data
            market_data = self.api_client.get_market_data(instrument_key)
            if not market_data:
                logger.warning(f"❌ No market data for {symbol}")
                return []
            
            # Update price history
            self.price_history[symbol].insert(0, {
                'timestamp': market_data['timestamp'],
                'last_price': market_data['last_price'],
                'close': market_data.get('close', market_data['last_price']),
                'volume': market_data['volume']
            })
            
            # Keep only recent history (last 50 data points)
            self.price_history[symbol] = self.price_history[symbol][:50]
            
            # Log market data
            price = market_data['last_price']
            change = market_data.get('ltp_percent_change', 0)
            volume = market_data['volume']
            sector = market_data.get('sector', 'Unknown')
            
            change_icon = "📈" if change > 0 else "📉" if change < 0 else "➡️"
            logger.info(f"📊 {symbol:12} | ₹{price:8.2f} | {change_icon} {change:+6.2f}% | Vol: {volume:,} | {sector}")
            
            # Generate signals using all strategies
            signals = []
            for strategy in self.strategies:
                try:
                    signal = strategy.generate_signal(symbol, market_data, self.price_history[symbol][1:])
                    if signal and signal['confidence'] >= settings.SIGNAL_MIN_CONFIDENCE:
                        signals.append(signal)
                        self.signal_stats[strategy.name] += 1
                except Exception as e:
                    logger.error(f"Strategy {strategy.name} failed for {symbol}: {e}")
            
            return signals
            
        except Exception as e:
            logger.error(f"Error processing {symbol}: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get signal generation statistics"""
        return {
            'strategies': [{'name': s.name, 'signals': s.signals_generated} for s in self.strategies],
            'total_signals': sum(s.signals_generated for s in self.strategies),
            'strategy_stats': dict(self.signal_stats)
        }

# ==============================================================================
# ENHANCED MAIN APPLICATION
# ==============================================================================

class EnhancedNSE500SignalGenerator:
    """Enhanced main application"""
    
    def __init__(self, api_client=None):
        logger.info(f"🚀 Initializing {settings.APP_NAME} v{settings.VERSION}")
        
        self.api_client = api_client if api_client else EnhancedUpstoxClient(mock_mode=True)
        self.signal_generator = EnhancedSignalGenerator(self.api_client)
        
        self.running = False
        self.cycle_count = 0
        self.startup_time = datetime.now()
        self.total_signals = 0
        
        logger.info(f"✅ Enhanced Signal Generator ready!")

    def execute_cycle(self):
        """Execute enhanced processing cycle"""
        try:
            self.cycle_count += 1
            cycle_start = datetime.now()
            
            logger.info(f"🔄 Cycle #{self.cycle_count} - Processing {len(settings.NSE500_SYMBOLS)} symbols")
            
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
            
            # Get strategy stats
            stats = self.signal_generator.get_stats()
            
            logger.info(f"✅ Cycle #{self.cycle_count} completed in {cycle_time:.2f}s")
            logger.info(f"📊 Processed: {symbols_processed} symbols | Signals: {len(all_signals)} | Total: {self.total_signals}")
            
            if len(all_signals) > 0:
                # Show signal summary
                buy_signals = len([s for s in all_signals if s['action'] == 'BUY'])
                sell_signals = len([s for s in all_signals if s['action'] == 'SELL'])
                strong_signals = len([s for s in all_signals if s.get('strength') == 'STRONG'])
                
                logger.info(f"🎯 Signal Summary: {buy_signals} BUY, {sell_signals} SELL, {strong_signals} STRONG")
                
                # Show top signals
                sorted_signals = sorted(all_signals, key=lambda x: x['confidence'], reverse=True)
                for i, signal in enumerate(sorted_signals[:3]):  # Top 3 signals
                    action_icon = "🟢" if signal['action'] == 'BUY' else "🔴"
                    logger.info(f"   {action_icon} #{i+1}: {signal['symbol']} {signal['action']} @ ₹{signal['price']:.2f} "
                              f"({signal['strategy']}, {signal['confidence']:.1%}, {signal.get('strength', 'MEDIUM')})")
            else:
                logger.info("ℹ️  No signals generated this cycle")
            
            # Strategy performance
            if stats['total_signals'] > 0:
                logger.info("📈 Strategy Performance:")
                for strategy_stat in stats['strategies']:
                    logger.info(f"   {strategy_stat['name']}: {strategy_stat['signals']} signals")
            
            return all_signals
            
        except Exception as e:
            logger.error(f"Cycle execution failed: {e}")
            logger.error(traceback.format_exc())
            return []

    def run(self):
        """Run the enhanced application"""
        logger.info(f"🚀 Starting Enhanced {settings.APP_NAME} v{settings.VERSION}")
        logger.info(f"👤 User: {settings.USER}")
        logger.info(f"📅 Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"⚙️  Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
        logger.info(f"🎯 Signal Threshold: {settings.SIGNAL_MIN_CONFIDENCE:.1%}")
        
        self.running = True
        
        try:
            while self.running:
                cycle_start = datetime.now()
                
                # Execute cycle
                signals = self.execute_cycle()
                
                # Calculate sleep time
                cycle_time = (datetime.now() - cycle_start).total_seconds()
                sleep_time = max(1, settings.CYCLE_INTERVAL_SEC - cycle_time)
                
                logger.info(f"😴 Next cycle in {sleep_time:.1f} seconds...")
                logger.info("-" * 80)
                time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            logger.info("🛑 Stopped by user")
        except Exception as e:
            logger.error(f"Application error: {e}")
        finally:
            self.shutdown()

    def shutdown(self):
        """Enhanced shutdown with statistics"""
        self.running = False
        
        uptime = datetime.now() - self.startup_time
        hours, remainder = divmod(uptime.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        stats = self.signal_generator.get_stats()
        
        logger.info("=" * 80)
        logger.info("🏁 FINAL STATISTICS")
        logger.info("=" * 80)
        logger.info(f"⏱️  Uptime: {int(hours)}h {int(minutes)}m {int(seconds)}s")
        logger.info(f"🔄 Cycles: {self.cycle_count}")
        logger.info(f"🎯 Total Signals: {self.total_signals}")
        
        if stats['strategies']:
            logger.info("📈 Strategy Performance:")
            for strategy_stat in stats['strategies']:
                logger.info(f"   {strategy_stat['name']}: {strategy_stat['signals']} signals")
        
        logger.info("👋 Enhanced NSE500 Signal Generator shutdown complete!")

# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def signal_handler(signum, frame):
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description='Enhanced NSE500 Signal Generator v2.1.0')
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
        logger.info("🐛 Debug logging enabled")
    
    # Print enhanced header
    print("=" * 90)
    print(f"🎯 {settings.APP_NAME} v{settings.VERSION} - ENHANCED EDITION")
    print(f"👤 User: {settings.USER}")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔧 Mode: {'MOCK DATA' if args.mock else 'LIVE DATA'}")
    print(f"📈 Active Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
    print(f"📊 Symbols: {len(settings.NSE500_SYMBOLS)} (processing: {settings.SYMBOLS_MAX_COUNT})")
    print(f"🎯 Signal Confidence Threshold: {settings.SIGNAL_MIN_CONFIDENCE:.1%}")
    print(f"⏱️  Cycle Interval: {settings.CYCLE_INTERVAL_SEC}s")
    print("=" * 90)
    
    # Initialize and run
    api_client = EnhancedUpstoxClient(mock_mode=args.mock)
    app = EnhancedNSE500SignalGenerator(api_client=api_client)
    app.run()

if __name__ == "__main__":
    main()