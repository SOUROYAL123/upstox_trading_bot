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

print("Loading pandas (this may take a moment)...")
try:
    import pandas as pd
    print("✓ Pandas loaded successfully")
except ImportError as e:
    print(f"✗ Pandas import failed: {e}")
    print("Installing pandas...")
    os.system("pip install pandas")
    import pandas as pd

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

try:
    import talib
    print("✓ TA-Lib loaded for advanced technical analysis")
except ImportError:
    print("⚠️ TA-Lib not available, using custom indicators")
    talib = None

print("All imports completed successfully!")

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

class MarketRegime(Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"
    VOLATILE = "volatile"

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
    rsi: float = 0.0
    sma_20: float = 0.0
    sma_50: float = 0.0
    sma_200: float = 0.0
    ema_12: float = 0.0
    ema_26: float = 0.0
    macd: float = 0.0
    macd_signal: float = 0.0
    macd_histogram: float = 0.0
    bollinger_upper: float = 0.0
    bollinger_middle: float = 0.0
    bollinger_lower: float = 0.0
    atr: float = 0.0  # Average True Range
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
    
    @property
    def risk_amount(self) -> float:
        if self.action == SignalAction.BUY and self.stop_loss > 0:
            return (self.entry_price - self.stop_loss) * self.quantity
        elif self.action == SignalAction.SELL and self.stop_loss > 0:
            return (self.stop_loss - self.entry_price) * self.quantity
        return 0.0

@dataclass
class Position:
    id: str
    symbol: str
    quantity: int
    average_price: float
    last_price: float
    side: str
    entry_time: datetime
    initial_stop: float
    current_stop: float
    take_profit: float
    sector: str
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0
    max_profit: float = 0.0
    max_loss: float = 0.0
    
    @property
    def current_value(self) -> float:
        return self.last_price * self.quantity
    
    @property
    def position_pnl(self) -> float:
        if self.side == "BUY":
            return (self.last_price - self.average_price) * self.quantity
        else:
            return (self.average_price - self.last_price) * self.quantity
    
    @property
    def pnl_percentage(self) -> float:
        if self.average_price == 0:
            return 0.0
        return (self.position_pnl / (self.average_price * self.quantity)) * 100

@dataclass
class Trade:
    id: int
    symbol: str
    side: str
    quantity: int
    entry_price: float
    exit_price: float = None
    pnl: float = None
    opened_at: datetime = None
    closed_at: datetime = None
    exit_reason: str = ""
    duration_minutes: int = 0
    max_profit: float = 0.0
    max_loss: float = 0.0

@dataclass
class PortfolioMetrics:
    """Portfolio performance metrics"""
    total_value: float
    cash_balance: float
    invested_amount: float
    day_pnl: float
    total_pnl: float
    day_pnl_percent: float
    total_pnl_percent: float
    number_of_positions: int
    largest_position_percent: float
    risk_exposure: float
    sharpe_ratio: float = 0.0
    max_drawdown: float = 0.0
    win_rate: float = 0.0
    avg_trade_duration: float = 0.0

# =============================================================================
# ENHANCED CONFIGURATION CLASS
# =============================================================================

class Config:
    def __init__(self):
        # API Configuration
        self.user_id = ""
        self.api_key = ""
        self.api_secret = ""
        self.redirect_uri = ""
        self.trading_mode = TradingMode.PAPER
        
        # Trading Parameters
        self.target_symbols = []
        self.max_positions = 10
        self.position_size_percent = 5.0
        self.cycle_interval_sec = 30
        
        # Risk Management
        self.max_portfolio_risk = 2.0  # Max 2% portfolio risk per trade
        self.max_position_size = 10.0  # Max 10% per position
        self.default_stop_loss_percent = 5.0  # 5% stop loss
        self.default_take_profit_percent = 15.0  # 15% take profit
        self.max_daily_loss_percent = 10.0  # Max 10% daily loss
        
        # Technical Analysis - MODIFIED FOR FASTER TESTING
        self.rsi_oversold = 30
        self.rsi_overbought = 70
        self.min_confidence = 0.3  # Changed from 0.6 to 0.3 for more signals
        self.enable_trailing_stop = True
        self.trailing_stop_percent = 2.0
        
        # Features
        self.enable_sentiment = False
        self.enable_global_analysis = False
        self.enable_sector_analysis = True
        self.enable_volume_analysis = True
        self.enable_momentum_signals = True
        
        # Database and Logging
        self.log_level = "INFO"
        self.save_detailed_logs = True

    @classmethod
    def from_env(cls) -> 'Config':
        """Load configuration from environment variables"""
        print("Loading configuration from environment...")
        load_dotenv()
        
        config = cls()
        
        # Load symbols
        symbols_str = os.getenv("TARGET_SYMBOLS", "")
        if symbols_str:
            config.target_symbols = [s.strip() for s in symbols_str.split(",") if s.strip()]
        else:
            config.target_symbols = [
                'RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN',
                'BHARTIARTL', 'ITC', 'KOTAKBANK', 'LT', 'HINDUNILVR', 'AXISBANK',
                'WIPRO', 'SUNPHARMA', 'MARUTI', 'TITAN', 'ONGC', 'NTPC', 'ASIANPAINT',
                'BAJFINANCE', 'HCLTECH', 'ULTRACEMCO', 'ADANIPORTS', 'POWERGRID',
                'NESTLEIND', 'COALINDIA', 'TATAMOTORS', 'JSWSTEEL', 'GRASIM', 'DRREDDY'
            ]
            print(f"Using enhanced symbol list: {len(config.target_symbols)} symbols")
        
        config.trading_mode = TradingMode.PAPER
        print(f"Trading mode: {config.trading_mode.value}")
        
        # Load configuration from environment
        config.user_id = os.getenv("UPSTOX_USER_ID", "")
        config.api_key = os.getenv("UPSTOX_API_KEY", "")
        config.api_secret = os.getenv("UPSTOX_API_SECRET", "")
        config.redirect_uri = os.getenv("UPSTOX_REDIRECT_URI", "")
        
        # Trading parameters
        config.cycle_interval_sec = int(os.getenv("CYCLE_INTERVAL_SEC", "30"))
        config.max_positions = int(os.getenv("MAX_POSITIONS", "10"))
        config.position_size_percent = float(os.getenv("POSITION_SIZE_PERCENT", "5.0"))
        
        # Risk management parameters
        config.max_portfolio_risk = float(os.getenv("MAX_PORTFOLIO_RISK", "2.0"))
        config.max_position_size = float(os.getenv("MAX_POSITION_SIZE", "10.0"))
        config.default_stop_loss_percent = float(os.getenv("STOP_LOSS_PERCENT", "5.0"))
        config.default_take_profit_percent = float(os.getenv("TAKE_PROFIT_PERCENT", "15.0"))
        
        # Technical analysis parameters
        config.rsi_oversold = int(os.getenv("RSI_OVERSOLD", "30"))
        config.rsi_overbought = int(os.getenv("RSI_OVERBOUGHT", "70"))
        config.min_confidence = float(os.getenv("MIN_CONFIDENCE", "0.6"))
        
        return config

# =============================================================================
# ADVANCED TECHNICAL ANALYSIS STRATEGY
# =============================================================================

class AdvancedTechnicalStrategy:
    def __init__(self, config: Config):
        self.config = config
        self.price_history = {}
        self.volume_history = {}
        self.indicators_cache = {}
        # Change this line from 50 to 5 for faster testing
        self.min_history = 5  # Reduced from 50 for faster signal generation
        self.data_lock = Lock()
        
        # Initialize logging
        logging.basicConfig(
            level=getattr(logging, config.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)

    def update_price_history(self, market_data: Dict[str, MarketData]):
        """Thread-safe update of price history"""
        with self.data_lock:
            for symbol, data in market_data.items():
                if symbol not in self.price_history:
                    self.price_history[symbol] = []
                    self.volume_history[symbol] = []
                
                self.price_history[symbol].append({
                    'price': data.last_price,
                    'high': data.high,
                    'low': data.low,
                    'open': data.open,
                    'timestamp': data.timestamp
                })
                
                self.volume_history[symbol].append({
                    'volume': data.volume,
                    'timestamp': data.timestamp
                })
                
                # Keep only last 200 data points
                if len(self.price_history[symbol]) > 200:
                    self.price_history[symbol] = self.price_history[symbol][-200:]
                    self.volume_history[symbol] = self.volume_history[symbol][-200:]

    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """Calculate Relative Strength Index"""
        if len(prices) < period + 1:
            return 50.0
            
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_sma(self, prices: List[float], period: int) -> float:
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return prices[-1] if prices else 0
        return np.mean(prices[-period:])

    def calculate_ema(self, prices: List[float], period: int) -> float:
        """Calculate Exponential Moving Average"""
        if len(prices) < 2:
            return prices[-1] if prices else 0
            
        multiplier = 2.0 / (period + 1)
        ema = prices[0]
        
        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
            
        return ema

    def calculate_macd(self, prices: List[float], fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> Tuple[float, float, float]:
        """Calculate MACD indicator"""
        if len(prices) < slow_period:
            return 0.0, 0.0, 0.0
        
        ema_fast = self.calculate_ema(prices, fast_period)
        ema_slow = self.calculate_ema(prices, slow_period)
        macd_line = ema_fast - ema_slow
        
        # For signal line, we need MACD history (simplified here)
        signal_line = macd_line * 0.9  # Simplified
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram

    def calculate_bollinger_bands(self, prices: List[float], period: int = 20, std_dev: int = 2) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        if len(prices) < period:
            current_price = prices[-1] if prices else 0
            return current_price, current_price, current_price
        
        sma = self.calculate_sma(prices, period)
        recent_prices = prices[-period:]
        std = np.std(recent_prices)
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return upper_band, sma, lower_band

    def calculate_atr(self, price_history: List[Dict], period: int = 14) -> float:
        """Calculate Average True Range"""
        if len(price_history) < period + 1:
            return 0.0
        
        true_ranges = []
        for i in range(1, len(price_history)):
            current = price_history[i]
            previous = price_history[i-1]
            
            tr1 = current['high'] - current['low']
            tr2 = abs(current['high'] - previous['price'])
            tr3 = abs(current['low'] - previous['price'])
            
            true_ranges.append(max(tr1, tr2, tr3))
        
        return np.mean(true_ranges[-period:]) if true_ranges else 0.0

    def calculate_support_resistance(self, price_history: List[Dict], lookback: int = 20) -> Tuple[float, float]:
        """Calculate support and resistance levels"""
        if len(price_history) < lookback:
            current_price = price_history[-1]['price'] if price_history else 0
            return current_price * 0.95, current_price * 1.05
        
        recent_highs = [p['high'] for p in price_history[-lookback:]]
        recent_lows = [p['low'] for p in price_history[-lookback:]]
        
        resistance = np.percentile(recent_highs, 80)
        support = np.percentile(recent_lows, 20)
        
        return support, resistance

    def calculate_trend_strength(self, prices: List[float], period: int = 20) -> float:
        """Calculate trend strength using linear regression"""
        if len(prices) < period:
            return 0.0
        
        recent_prices = prices[-period:]
        x = np.arange(len(recent_prices))
        
        # Calculate linear regression slope
        slope, _ = np.polyfit(x, recent_prices, 1)
        
        # Normalize slope to trend strength (0-1)
        trend_strength = min(abs(slope) / (recent_prices[-1] * 0.01), 1.0)
        
        return trend_strength if slope > 0 else -trend_strength

    def calculate_price_momentum(self, prices: List[float], period: int = 10) -> float:
        """Calculate price momentum"""
        if len(prices) < period + 1:
            return 0.0
        
        current_price = prices[-1]
        past_price = prices[-(period + 1)]
        
        return ((current_price - past_price) / past_price) * 100

    def calculate_indicators(self, symbol: str, market_data: MarketData) -> TechnicalIndicators:
        """Calculate all technical indicators for a symbol"""
        if symbol not in self.price_history or len(self.price_history[symbol]) < self.min_history:
            return TechnicalIndicators(symbol=symbol)
        
        price_data = self.price_history[symbol]
        prices = [p['price'] for p in price_data]
        volumes = [v['volume'] for v in self.volume_history[symbol]]
        
        indicators = TechnicalIndicators(symbol=symbol)
        
        try:
            # Calculate all indicators
            indicators.rsi = self.calculate_rsi(prices)
            indicators.sma_20 = self.calculate_sma(prices, 20)
            indicators.sma_50 = self.calculate_sma(prices, 50)
            indicators.sma_200 = self.calculate_sma(prices, 200)
            indicators.ema_12 = self.calculate_ema(prices, 12)
            indicators.ema_26 = self.calculate_ema(prices, 26)
            
            indicators.macd, indicators.macd_signal, indicators.macd_histogram = self.calculate_macd(prices)
            indicators.bollinger_upper, indicators.bollinger_middle, indicators.bollinger_lower = self.calculate_bollinger_bands(prices)
            indicators.atr = self.calculate_atr(price_data)
            indicators.volume_sma = self.calculate_sma(volumes, 20)
            indicators.price_momentum = self.calculate_price_momentum(prices)
            indicators.trend_strength = self.calculate_trend_strength(prices)
            indicators.support_level, indicators.resistance_level = self.calculate_support_resistance(price_data)
            
            self.indicators_cache[symbol] = indicators
            
        except Exception as e:
            self.logger.error(f"Error calculating indicators for {symbol}: {e}")
        
        return indicators

    def generate_buy_signal(self, symbol: str, market_data: MarketData, indicators: TechnicalIndicators) -> Optional[Signal]:
        """Generate buy signal based on technical analysis"""
        current_price = market_data.last_price
        
        # Multiple condition analysis
        conditions = {
            'rsi_oversold': indicators.rsi < self.config.rsi_oversold,
            'price_above_sma20': current_price > indicators.sma_20,
            'sma20_above_sma50': indicators.sma_20 > indicators.sma_50,
            'macd_bullish': indicators.macd > indicators.macd_signal,
            'price_near_support': abs(current_price - indicators.support_level) / current_price < 0.02,
            'volume_above_average': market_data.volume > indicators.volume_sma,
            'positive_momentum': indicators.price_momentum > 0,
            'strong_trend': indicators.trend_strength > 0.3,
            'not_overbought': indicators.rsi < 80,
            'price_in_lower_bb': current_price < indicators.bollinger_lower
        }
        
        # Weight different conditions
        weights = {
            'rsi_oversold': 0.15,
            'price_above_sma20': 0.12,
            'sma20_above_sma50': 0.10,
            'macd_bullish': 0.12,
            'price_near_support': 0.08,
            'volume_above_average': 0.08,
            'positive_momentum': 0.10,
            'strong_trend': 0.10,
            'not_overbought': 0.05,
            'price_in_lower_bb': 0.10
        }
        
        # Calculate confidence score
        confidence = sum(weights[condition] for condition, met in conditions.items() if met)
        
        if confidence >= self.config.min_confidence:
            # Calculate position sizing
            volatility_factor = min(indicators.atr / current_price, 0.05)  # Cap at 5%
            base_quantity = int((self.config.position_size_percent / 100) * 100000 / current_price)
            adjusted_quantity = max(1, int(base_quantity * (1 - volatility_factor)))
            
            # Calculate stop loss and take profit
            stop_loss = max(
                indicators.support_level * 0.98,
                current_price * (1 - self.config.default_stop_loss_percent / 100)
            )
            take_profit = min(
                indicators.resistance_level * 1.02,
                current_price * (1 + self.config.default_take_profit_percent / 100)
            )
            
            # Determine risk level
            risk_amount = (current_price - stop_loss) * adjusted_quantity
            risk_percent = (risk_amount / 100000) * 100
            
            if risk_percent > 3:
                risk_level = RiskLevel.HIGH
            elif risk_percent > 1.5:
                risk_level = RiskLevel.MEDIUM
            else:
                risk_level = RiskLevel.LOW
            
            return Signal(
                symbol=symbol,
                action=SignalAction.BUY,
                confidence=confidence,
                entry_price=current_price,
                quantity=adjusted_quantity,
                execution_strategy="technical_buy",
                stop_loss=stop_loss,
                take_profit=take_profit,
                risk_level=risk_level,
                indicators=indicators
            )
        
        return None

    def generate_sell_signal(self, symbol: str, market_data: MarketData, indicators: TechnicalIndicators) -> Optional[Signal]:
        """Generate sell signal based on technical analysis"""
        current_price = market_data.last_price
        
        # Multiple condition analysis for sell
        conditions = {
            'rsi_overbought': indicators.rsi > self.config.rsi_overbought,
            'price_below_sma20': current_price < indicators.sma_20,
            'sma20_below_sma50': indicators.sma_20 < indicators.sma_50,
            'macd_bearish': indicators.macd < indicators.macd_signal,
            'price_near_resistance': abs(current_price - indicators.resistance_level) / current_price < 0.02,
            'volume_above_average': market_data.volume > indicators.volume_sma,
            'negative_momentum': indicators.price_momentum < 0,
            'weak_trend': indicators.trend_strength < -0.3,
            'not_oversold': indicators.rsi > 20,
            'price_in_upper_bb': current_price > indicators.bollinger_upper
        }
        
        # Weight different conditions
        weights = {
            'rsi_overbought': 0.15,
            'price_below_sma20': 0.12,
            'sma20_below_sma50': 0.10,
            'macd_bearish': 0.12,
            'price_near_resistance': 0.08,
            'volume_above_average': 0.08,
            'negative_momentum': 0.10,
            'weak_trend': 0.10,
            'not_oversold': 0.05,
            'price_in_upper_bb': 0.10
        }
        
        confidence = sum(weights[condition] for condition, met in conditions.items() if met)
        
        if confidence >= self.config.min_confidence:
            volatility_factor = min(indicators.atr / current_price, 0.05)
            base_quantity = int((self.config.position_size_percent / 100) * 100000 / current_price)
            adjusted_quantity = max(1, int(base_quantity * (1 - volatility_factor)))
            
            stop_loss = min(
                indicators.resistance_level * 1.02,
                current_price * (1 + self.config.default_stop_loss_percent / 100)
            )
            take_profit = max(
                indicators.support_level * 0.98,
                current_price * (1 - self.config.default_take_profit_percent / 100)
            )
            
            risk_amount = (stop_loss - current_price) * adjusted_quantity
            risk_percent = (risk_amount / 100000) * 100
            
            if risk_percent > 3:
                risk_level = RiskLevel.HIGH
            elif risk_percent > 1.5:
                risk_level = RiskLevel.MEDIUM
            else:
                risk_level = RiskLevel.LOW
            
            return Signal(
                symbol=symbol,
                action=SignalAction.SELL,
                confidence=confidence,
                entry_price=current_price,
                quantity=adjusted_quantity,
                execution_strategy="technical_sell",
                stop_loss=stop_loss,
                take_profit=take_profit,
                risk_level=risk_level,
                indicators=indicators
            )
        
        return None

    def generate_signals(self, market_data: Dict[str, MarketData]) -> List[Signal]:
        """Generate trading signals with parallel processing"""
        self.update_price_history(market_data)
        signals = []
        
        def process_symbol(symbol_data):
            symbol, data = symbol_data
            try:
                indicators = self.calculate_indicators(symbol, data)
                
                # Try to generate buy signal first
                buy_signal = self.generate_buy_signal(symbol, data, indicators)
                if buy_signal:
                    return buy_signal
                
                # Try to generate sell signal
                sell_signal = self.generate_sell_signal(symbol, data, indicators)
                if sell_signal:
                    return sell_signal
                
            except Exception as e:
                self.logger.error(f"Error processing signals for {symbol}: {e}")
            
            return None
        
        # Process symbols in parallel for better performance
        with ThreadPoolExecutor(max_workers=min(10, len(market_data))) as executor:
            results = list(executor.map(process_symbol, market_data.items()))
        
        signals = [signal for signal in results if signal is not None]
        
        # Sort by confidence score (highest first)
        signals.sort(key=lambda s: s.confidence, reverse=True)
        
        return signals

    def debug_signal_analysis(self, symbol: str, market_data: MarketData, indicators: TechnicalIndicators) -> Dict:
        """Detailed analysis of why signals are/aren't generated"""
        current_price = market_data.last_price
        
        # Buy signal conditions analysis
        buy_conditions = {
            'rsi_oversold': (indicators.rsi < self.config.rsi_oversold, f"RSI: {indicators.rsi:.1f} < {self.config.rsi_oversold}"),
            'price_above_sma20': (current_price > indicators.sma_20, f"Price: ₹{current_price:.2f} > SMA20: ₹{indicators.sma_20:.2f}"),
            'sma20_above_sma50': (indicators.sma_20 > indicators.sma_50, f"SMA20: ₹{indicators.sma_20:.2f} > SMA50: ₹{indicators.sma_50:.2f}"),
            'macd_bullish': (indicators.macd > indicators.macd_signal, f"MACD: {indicators.macd:.2f} > Signal: {indicators.macd_signal:.2f}"),
            'positive_momentum': (indicators.price_momentum > 0, f"Momentum: {indicators.price_momentum:.2f}%"),
            'volume_above_average': (market_data.volume > indicators.volume_sma, f"Volume: {market_data.volume:,} > Avg: {indicators.volume_sma:,.0f}"),
        }
        
        # Sell signal conditions analysis
        sell_conditions = {
            'rsi_overbought': (indicators.rsi > self.config.rsi_overbought, f"RSI: {indicators.rsi:.1f} > {self.config.rsi_overbought}"),
            'price_below_sma20': (current_price < indicators.sma_20, f"Price: ₹{current_price:.2f} < SMA20: ₹{indicators.sma_20:.2f}"),
            'macd_bearish': (indicators.macd < indicators.macd_signal, f"MACD: {indicators.macd:.2f} < Signal: {indicators.macd_signal:.2f}"),
            'negative_momentum': (indicators.price_momentum < 0, f"Momentum: {indicators.price_momentum:.2f}%"),
        }
        
        # Calculate scores
        buy_score = sum(0.15 if cond[0] else 0 for cond in buy_conditions.values())
        sell_score = sum(0.15 if cond[0] else 0 for cond in sell_conditions.values())
        
        return {
            'symbol': symbol,
            'current_price': current_price,
            'indicators': {
                'rsi': indicators.rsi,
                'sma_20': indicators.sma_20,
                'sma_50': indicators.sma_50,
                'macd': indicators.macd,
                'momentum': indicators.price_momentum
            },
            'buy_analysis': {
                'score': buy_score,
                'conditions': buy_conditions,
                'threshold': self.config.min_confidence,
                'would_signal': buy_score >= self.config.min_confidence
            },
            'sell_analysis': {
                'score': sell_score,
                'conditions': sell_conditions,
                'threshold': self.config.min_confidence,
                'would_signal': sell_score >= self.config.min_confidence
            }
        }