#!/usr/bin/env python3
"""
NSE 500 STOCK SIGNAL GENERATOR WITH PAPER TRADING
Author: SOUROYAL123
Date: 2025-08-26 06:24:36 UTC
Version: 3.0.0

Complete working system with integrated paper trading functionality.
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
    """Configuration settings"""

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
        self.VERSION = "3.0.0"
        self.USER = os.getenv("USER_NAME", "SOUROYAL123")

        # Performance settings
        self.MAX_THREADS = int(os.getenv("MAX_THREADS", "4"))
        self.BATCH_SIZE = int(os.getenv("BATCH_SIZE", "10"))
        self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "90"))  # 90 seconds (optimized)
        self.SYMBOLS_MAX_COUNT = int(os.getenv("SYMBOLS_MAX_COUNT", "10"))

        # Strategy settings
        self.ACTIVE_STRATEGIES = self._parse_list(
            os.getenv("ACTIVE_STRATEGIES", "SIMPLE,RSI,MOMENTUM"))
        self.SIGNAL_MIN_CONFIDENCE = float(os.getenv("SIGNAL_MIN_CONFIDENCE", "0.65"))

        # RSI settings
        self.RSI_PERIOD = int(os.getenv("RSI_PERIOD", "7"))
        self.RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "40"))
        self.RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", "60"))

        # Momentum settings
        self.MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", "0.5"))
        self.VOLUME_SPIKE_THRESHOLD = float(os.getenv("VOLUME_SPIKE_THRESHOLD", "1.2"))

        # Initialize symbols
        self._initialize_nse500_symbols()

    def _parse_list(self, value: str) -> List[str]:
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    def _initialize_nse500_symbols(self):
        """Initialize NSE500 symbols"""
        self.NSE500_SYMBOLS_FILE = self.SYMBOLS_DIR / "nse500_symbols.json"
        
        if self.NSE500_SYMBOLS_FILE.exists():
            try:
                with open(self.NSE500_SYMBOLS_FILE, "r") as f:
                    self.NSE500_SYMBOLS = json.load(f)
                    return
            except Exception as e:
                print(f"Error loading symbols: {e}")

        # Enhanced sample symbols for trading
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
    """Set up logging system"""
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s | %(levelname)8s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    logger = logging.getLogger()
    
    # File handler
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    file_handler = RotatingFileHandler(
        settings.LOG_DIR / f"trading_{datetime.now().strftime('%Y%m%d')}.log",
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

class TradingUpstoxClient:
    """Enhanced Upstox client for trading"""

    def __init__(self, mock_mode=False):
        self.mock_mode = mock_mode
        self.price_history = {}
        logger.info(f"[CLIENT] Initialized in {'MOCK' if mock_mode else 'LIVE'} mode")

    def get_market_data(self, instrument_key: str) -> Optional[Dict[str, Any]]:
        """Get enhanced market data for trading"""
        symbol = instrument_key.split('|')[-1] if '|' in instrument_key else instrument_key
        
        # Get symbol info
        symbol_info = settings.NSE500_SYMBOLS.get(symbol, {})
        volatility = symbol_info.get('volatility', 'medium')
        sector = symbol_info.get('sector', 'Unknown')
        
        # Base prices
        base_prices = {
            "RELIANCE": 2580, "TCS": 3480, "HDFCBANK": 1690, "INFY": 1440,
            "ICICIBANK": 990, "BHARTIARTL": 905, "ITC": 450, "SBIN": 655,
            "ADANIPORTS": 780, "ASIANPAINT": 3200
        }
        
        base_price = base_prices.get(symbol, 1000 + random.randint(-500, 500))
        
        # Enhanced volatility for trading signals
        vol_multipliers = {'low': 1.2, 'medium': 2.2, 'high': 4.0}  # Higher volatility
        vol_mult = vol_multipliers.get(volatility, 2.0)
        
        # Create realistic price movements
        variation = random.gauss(0, 0.015 * vol_mult)  # Base volatility
        
        # Market hours effect
        now = datetime.now()
        hour = now.hour
        
        if 9 <= hour <= 15:  # Market hours
            variation *= 1.5
        
        # Add trend patterns for better signals
        if random.random() < 0.35:  # 35% chance of strong movement
            trend_bias = random.choice([-1, 1]) * random.uniform(0.01, 0.025)  # 1-2.5% movement
            variation += trend_bias
        
        current_price = base_price * (1 + variation)
        
        # OHLC calculation
        day_range = base_price * 0.03 * vol_mult
        open_price = base_price + random.uniform(-day_range/3, day_range/3)
        high = max(current_price, open_price) * (1 + random.uniform(0, 0.012))
        low = min(current_price, open_price) * (1 - random.uniform(0, 0.012))
        
        # Volume patterns
        base_volume = random.randint(300000, 2500000)
        if abs(variation) > 0.018:  # Volume spike on big moves
            base_volume *= random.uniform(1.8, 3.5)
        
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
# PAPER TRADING ENGINE
# ==============================================================================

class PaperTradingEngine:
    """Complete Paper Trading Engine"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.current_cash = initial_capital
        self.positions = {}  # symbol -> position details
        self.trade_history = []
        
        # Risk Management Settings
        self.max_position_size = 0.18  # Max 18% of capital per position (optimized)
        self.max_positions = 5  # Maximum 5 concurrent positions (optimized)
        self.min_confidence = 0.78  # Minimum 78% confidence to trade (optimized)
        self.transaction_cost = 0.001   # 0.1% transaction cost (optimized)
        # Trading Cooldown (prevent rapid buying/selling same stock)
        self.last_trade_time = {}  # symbol -> timestamp
        self.cooldown_minutes = 5  # 5-minute cooldown between trades on same symbol
        self.stop_loss_percent = 0.06  # 6% stop loss (tighter risk control)
        
        # Trading Statistics
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0.0
        
        logger.info(f"[PAPER TRADING] Initialized with Rs{initial_capital:,.0f}")
        logger.info(f"[RISK MGMT] Max Position: {self.max_position_size:.0%}, "
                   f"Stop Loss: {self.stop_loss_percent:.0%}, Min Confidence: {self.min_confidence:.0%}")
    

    
    def is_symbol_in_cooldown(self, symbol: str) -> bool:
        """Check if symbol is in trading cooldown period"""
        if symbol not in self.last_trade_time:
            return False
        
        last_trade = datetime.fromisoformat(self.last_trade_time[symbol])
        time_since_last = (datetime.now() - last_trade).total_seconds() / 60  # minutes
        
        return time_since_last < self.cooldown_minutes
    
    def update_last_trade_time(self, symbol: str):
        """Update last trade time for symbol"""
        self.last_trade_time[symbol] = datetime.now().isoformat()
    def can_place_trade(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Check if trade can be placed"""
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        confidence = signal['confidence']
        
        # Check confidence threshold
        if confidence < self.min_confidence:
            return {"allowed": False, "reason": f"Confidence {confidence:.0%} < {self.min_confidence:.0%}"}
        

        # Check cooldown period
        if self.is_symbol_in_cooldown(symbol):
            return {"allowed": False, "reason": f"Symbol {symbol} in cooldown period"}
        
        
        if action == "BUY":
            # Check maximum positions
            if len(self.positions) >= self.max_positions:
                return {"allowed": False, "reason": f"Max positions ({self.max_positions}) reached"}
            
            # Check if already holding
            if symbol in self.positions:
                return {"allowed": False, "reason": f"Already holding {symbol}"}
            
            # Calculate investment
            max_investment = self.current_cash * self.max_position_size
            confidence_factor = min(confidence / 0.85, 1.0)
            investment_amount = max_investment * confidence_factor
            
            if investment_amount < 1000:
                return {"allowed": False, "reason": "Investment < Rs 1000"}
            
            total_cost = investment_amount * (1 + self.transaction_cost)
            if total_cost > self.current_cash:
                return {"allowed": False, "reason": "Insufficient cash"}
            
            quantity = int(investment_amount / price)
            if quantity == 0:
                return {"allowed": False, "reason": "Cannot afford 1 share"}
            
            return {
                "allowed": True,
                "investment_amount": investment_amount,
                "quantity": quantity,
                "total_cost": total_cost
            }
        
        elif action == "SELL":
            if symbol not in self.positions:
                return {"allowed": False, "reason": f"No position in {symbol}"}
            return {"allowed": True, "position": self.positions[symbol]}
        
        return {"allowed": False, "reason": "Invalid action"}
    
    def execute_trade(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a paper trade"""
        trade_check = self.can_place_trade(signal)
        
        if not trade_check["allowed"]:
            return {
                "status": "REJECTED",
                "reason": trade_check["reason"],
                "symbol": signal['symbol'],
                "action": signal['action']
            }
        
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        timestamp = datetime.now()
        
        if action == "BUY":
            return self._execute_buy(symbol, price, signal, trade_check, timestamp)
        elif action == "SELL":
            return self._execute_sell(symbol, price, signal, trade_check, timestamp)
    
    def _execute_buy(self, symbol: str, price: float, signal: Dict, trade_check: Dict, timestamp: datetime) -> Dict:
        """Execute BUY order"""
        quantity = trade_check["quantity"]
        total_cost = trade_check["total_cost"]
        
        # Update cash
        self.current_cash -= total_cost
        
        # Create position
        investment = quantity * price
        self.positions[symbol] = {
            'quantity': quantity,
            'avg_price': price,
            'invested': investment,
            'buy_time': timestamp.isoformat(),
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'stop_loss_price': price * (1 - self.stop_loss_percent)
        }
        
        # Record trade
        self.update_last_trade_time(symbol)
        self.trade_history.append({
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'BUY',
            'quantity': quantity,
            'price': price,
            'total_cost': total_cost,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'cash_after': self.current_cash
        })
        self.total_trades += 1
        
        logger.info(f"[PAPER BUY] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{total_cost:,.0f} "
                   f"| Strategy: {signal.get('strategy')} | Cash: Rs{self.current_cash:,.0f}")
        
        return {
            "status": "EXECUTED",
            "action": "BUY",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "total_cost": total_cost,
            "remaining_cash": self.current_cash,
            "stop_loss": self.positions[symbol]['stop_loss_price']
        }
    
    def _execute_sell(self, symbol: str, price: float, signal: Dict, trade_check: Dict, timestamp: datetime) -> Dict:
        """Execute SELL order"""
        position = trade_check["position"]
        quantity = position['quantity']
        buy_price = position['avg_price']
        
        # Calculate proceeds
        gross_proceeds = quantity * price
        net_proceeds = gross_proceeds * (1 - self.transaction_cost)
        
        # Calculate P&L
        total_cost = position['invested'] * (1 + self.transaction_cost)
        pnl = net_proceeds - total_cost
        pnl_percent = (pnl / total_cost) * 100
        
        # Update cash and remove position
        self.current_cash += net_proceeds
        hold_duration = (timestamp - datetime.fromisoformat(position['buy_time'])).total_seconds() / 3600
        del self.positions[symbol]
        
        # Update statistics
        self.total_pnl += pnl
        if pnl > 0:
            self.winning_trades += 1
        else:
            self.losing_trades += 1
        
        # Record trade
        self.update_last_trade_time(symbol)
        self.trade_history.append({
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'SELL',
            'quantity': quantity,
            'price': price,
            'buy_price': buy_price,
            'net_proceeds': net_proceeds,
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'hold_duration_hours': hold_duration,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'cash_after': self.current_cash
        })
        self.total_trades += 1
        
        pnl_icon = "[PROFIT]" if pnl > 0 else "[LOSS]"
        logger.info(f"[PAPER SELL] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{net_proceeds:,.0f} "
                   f"{pnl_icon} Rs{pnl:,.0f} ({pnl_percent:+.1f}%) | Hold: {hold_duration:.1f}h")
        
        return {
            "status": "EXECUTED",
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "pnl": pnl,
            "pnl_percent": pnl_percent,
            "remaining_cash": self.current_cash
        }
    
    def check_stop_losses(self, current_prices: Dict[str, float]) -> List[Dict]:
        """Check and execute stop losses"""
        stop_loss_trades = []
        
        for symbol, position in list(self.positions.items()):
            current_price = current_prices.get(symbol)
            if current_price and current_price <= position['stop_loss_price']:
                # Create stop loss signal
                stop_loss_signal = {
                    'symbol': symbol,
                    'action': 'SELL',
                    'price': current_price,
                    'strategy': 'STOP_LOSS',
                    'confidence': 1.0
                }
                
                # Execute stop loss
                result = self.execute_trade(stop_loss_signal)
                if result['status'] == 'EXECUTED':
                    stop_loss_trades.append(result)
                    logger.warning(f"[STOP LOSS] {symbol} sold at Rs{current_price:.2f}")
        
        return stop_loss_trades
    
    def get_portfolio_summary(self) -> Dict:
        """Get portfolio summary"""
        total_invested = sum(pos['invested'] for pos in self.positions.values())
        total_portfolio_value = self.current_cash + total_invested
        total_return = total_portfolio_value - self.initial_capital
        return_percent = (total_return / self.initial_capital) * 100
        
        win_rate = (self.winning_trades / max(self.total_trades, 1)) * 100
        
        return {
            "initial_capital": self.initial_capital,
            "current_cash": self.current_cash,
            "invested_amount": total_invested,
            "total_portfolio_value": total_portfolio_value,
            "total_return": total_return,
            "return_percent": return_percent,
            "active_positions": len(self.positions),
            "total_trades": self.total_trades,
            "winning_trades": self.winning_trades,
            "losing_trades": self.losing_trades,
            "win_rate": win_rate
        }
    

    
    def check_portfolio_protection(self) -> bool:
        """Check if portfolio protection should trigger"""
        summary = self.get_portfolio_summary()
        
        # Emergency stop if losses exceed 25%
        if summary['return_percent'] <= -25.0:
            logger.warning(f"[PORTFOLIO PROTECTION] Emergency stop triggered at {summary['return_percent']:.1f}% loss")
            return True
        
        # Pause trading if too many consecutive losses
        if self.losing_trades >= 8 and self.winning_trades == 0:
            logger.warning(f"[PORTFOLIO PROTECTION] Too many consecutive losses: {self.losing_trades}")
            return True
        
        return False
    def save_trading_report(self):
        """Save trading report"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "user": "SOUROYAL123",
            "summary": self.get_portfolio_summary(),
            "active_positions": self.positions,
            "trade_history": self.trade_history[-50:],  # Last 50 trades
            "settings": {
                "initial_capital": self.initial_capital,
                "max_position_size": self.max_position_size,
                "stop_loss_percent": self.stop_loss_percent
            }
        }
        
        filename = f"paper_trading_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        logger.info(f"[REPORT] Trading report saved: {filename}")
        return filename

# ==============================================================================
# TRADING STRATEGIES
# ==============================================================================

class StrategyBase:
    """Base class for trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.signals_generated = 0
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError
    
    def get_signal_strength(self, confidence: float) -> str:
        if confidence >= 0.8:
            return "STRONG"
        elif confidence >= 0.7:
            return "MEDIUM"
        else:
            return "WEAK"

class SimpleStrategy(StrategyBase):
    """Simple price movement strategy"""
    
    def __init__(self):
        super().__init__("SIMPLE")
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        price_change = data.get('ltp_percent_change', 0)
        current_price = data['last_price']
        
        signal = None
        
        # Buy on dips
        if price_change <= -1.2:  # 1.2% drop (more conservative)
            confidence = min(0.92, 0.72 + abs(price_change) * 0.06)  # More conservative confidence
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change},
                "strength": self.get_signal_strength(confidence)
            }
        
        # Sell on spikes
        elif price_change >= 1.2:  # 1.2% rise (more conservative)
            confidence = min(0.92, 0.72 + abs(price_change) * 0.06)  # More conservative confidence
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change},
                "strength": self.get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {signal['action']} {symbol} @ Rs{current_price:.2f} | "
                       f"Change: {price_change:+.2f}% | Strategy: {self.name} | Strength: {signal['strength']}")
        
        return signal

class WorkingRSIStrategy(StrategyBase):
    """RSI Strategy for trading"""
    
    def __init__(self):
        super().__init__("RSI")
        self.period = settings.RSI_PERIOD
        self.oversold = settings.RSI_OVERSOLD
        self.overbought = settings.RSI_OVERBOUGHT
    
    def calculate_rsi(self, prices: List[float]) -> float:
        """Calculate RSI"""
        if len(prices) < 2:
            return 50.0
        
        period = min(self.period, len(prices) - 1, 10)
        
        if period < 2:
            change = (prices[0] - prices[1]) / prices[1]
            if change > 0.02:
                return 25.0  # Oversold
            elif change < -0.02:
                return 75.0  # Overbought
            else:
                return 50.0
        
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
        prices = [data['last_price']] + [h.get('close', h.get('last_price', 0)) for h in history[:15]]
        prices = [p for p in prices if p > 0]
        
        if len(prices) < 2:
            return None
        
        rsi = self.calculate_rsi(prices)
        current_price = data['last_price']
        
        signal = None
        
        # Buy signal
        if rsi <= self.oversold:
            confidence = min(0.95, 0.65 + (self.oversold - rsi) / 50)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi},
                "strength": self.get_signal_strength(confidence)
            }
        
        # Sell signal
        elif rsi >= self.overbought:
            confidence = min(0.95, 0.65 + (rsi - self.overbought) / 50)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"rsi": rsi},
                "strength": self.get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {signal['action']} {symbol} @ Rs{current_price:.2f} | "
                       f"RSI: {rsi:.1f} | Strategy: {self.name} | Strength: {signal['strength']}")
        
        return signal

class MomentumStrategy(StrategyBase):
    """Momentum strategy with volume"""
    
    def __init__(self):
        super().__init__("MOMENTUM")
        self.threshold = settings.MOMENTUM_THRESHOLD
        self.volume_threshold = settings.VOLUME_SPIKE_THRESHOLD
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        price_change = abs(data.get('ltp_percent_change', 0))
        volume = data.get('volume', 0)
        current_price = data['last_price']
        
        # Volume analysis
        if len(history) > 0:
            recent_volumes = [h.get('volume', 0) for h in history[:3] if h.get('volume', 0) > 0]
            avg_volume = np.mean(recent_volumes) if recent_volumes else volume
        else:
            avg_volume = volume * 0.8
        
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1.0
        
        if price_change >= self.threshold and volume_ratio >= self.volume_threshold:
            raw_change = data.get('ltp_percent_change', 0)
            action = "BUY" if raw_change < 0 else "SELL"
            
            price_factor = min(price_change / 2.0, 1.0)
            volume_factor = min(volume_ratio / 2.0, 1.0)
            confidence = 0.67 + (price_factor * 0.15) + (volume_factor * 0.15)
            
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": action,
                "price": current_price,
                "confidence": min(0.95, confidence),
                "strategy": self.name,
                "indicators": {"price_change": raw_change, "volume_ratio": volume_ratio},
                "strength": self.get_signal_strength(confidence)
            }
            
            self.signals_generated += 1
            logger.info(f"[SIGNAL] {action} {symbol} @ Rs{current_price:.2f} | "
                       f"Change: {raw_change:+.2f}% | Volume: {volume_ratio:.1f}x | Strategy: {self.name}")
            return signal
        
        return None

# ==============================================================================
# SIGNAL GENERATOR
# ==============================================================================

class TradingSignalGenerator:
    """Signal generator with trading integration"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.strategies = self._initialize_strategies()
        self.price_history = defaultdict(list)
        
        logger.info(f"[STRATEGIES] Initialized: {[s.name for s in self.strategies]}")
    
    def _initialize_strategies(self) -> List[StrategyBase]:
        strategies = []
        
        strategies.append(SimpleStrategy())
        
        if "RSI" in settings.ACTIVE_STRATEGIES:
            strategies.append(WorkingRSIStrategy())
        if "MOMENTUM" in settings.ACTIVE_STRATEGIES:
            strategies.append(MomentumStrategy())
        
        return strategies
    
    def process_symbol(self, symbol: str, symbol_data: Dict) -> List[Dict]:
        """Process symbol and generate signals"""
        instrument_key = symbol_data.get('instrument_key', '')
        
        try:
            market_data = self.api_client.get_market_data(instrument_key)
            if not market_data:
                return []
            
            # Update history
            self.price_history[symbol].insert(0, {
                'timestamp': market_data['timestamp'],
                'last_price': market_data['last_price'],
                'close': market_data.get('close', market_data['last_price']),
                'volume': market_data['volume']
            })
            
            self.price_history[symbol] = self.price_history[symbol][:25]
            
            # Log market data
            price = market_data['last_price']
            change = market_data.get('ltp_percent_change', 0)
            volume = market_data['volume']
            sector = market_data.get('sector', 'Unknown')
            
            change_icon = "[UP]" if change > 0 else "[DOWN]" if change < 0 else "[FLAT]"
            logger.info(f"[DATA] {symbol:12} | Rs{price:8.2f} | {change_icon} {change:+6.2f}% | "
                       f"Vol: {volume:,} | {sector}")
            
            # Generate signals
            signals = []
            for strategy in self.strategies:
                try:
                    signal = strategy.generate_signal(symbol, market_data, self.price_history[symbol][1:])
                    if signal and signal['confidence'] >= settings.SIGNAL_MIN_CONFIDENCE:
                        signals.append(signal)
                except Exception as e:
                    logger.error(f"[ERROR] Strategy {strategy.name} failed: {e}")
            
            return signals
            
        except Exception as e:
            logger.error(f"[ERROR] Processing {symbol}: {e}")
            return []

# ==============================================================================
# MAIN TRADING APPLICATION
# ==============================================================================

class NSE500TradingBot:
    """Main NSE500 Trading Bot with Paper Trading"""
    
    def __init__(self, api_client=None):
        logger.info(f"[INIT] Starting {settings.APP_NAME} v{settings.VERSION}")
        
        self.api_client = api_client if api_client else TradingUpstoxClient(mock_mode=True)
        self.signal_generator = TradingSignalGenerator(self.api_client)
        
        # Initialize Paper Trading
        self.paper_trader = PaperTradingEngine(initial_capital=100000)
        
        self.running = False
        self.cycle_count = 0
        self.startup_time = datetime.now()
        self.total_signals = 0
        
        logger.info(f"[READY] Trading Bot ready with paper trading!")

    def execute_cycle(self):
        """Execute trading cycle"""
        try:
            self.cycle_count += 1
            cycle_start = datetime.now()
            
            logger.info(f"[CYCLE] #{self.cycle_count} - Processing {settings.SYMBOLS_MAX_COUNT} symbols")
            
            all_signals = []
            current_prices = {}
            
            # Process symbols
            for symbol, data in list(settings.NSE500_SYMBOLS.items())[:settings.SYMBOLS_MAX_COUNT]:
                signals = self.signal_generator.process_symbol(symbol, data)
                all_signals.extend(signals)
                
                # Store current prices for stop loss checks
                market_data = self.api_client.get_market_data(data.get('instrument_key', ''))
                if market_data:
                    current_prices[symbol] = market_data['last_price']
            
            self.total_signals += len(all_signals)
            
            # Execute Paper Trades
            if all_signals:
                self._execute_paper_trades(all_signals, current_prices)
            
            # Log cycle results
            cycle_time = (datetime.now() - cycle_start).total_seconds()
            logger.info(f"[COMPLETE] Cycle #{self.cycle_count} in {cycle_time:.2f}s | "
                       f"Signals: {len(all_signals)} | Total: {self.total_signals}")
            
            # Portfolio status
            if self.cycle_count % 3 == 0:
                self._log_portfolio_status()
            
            # Save report periodically
            if self.cycle_count % 15 == 0:
                self.paper_trader.save_trading_report()
            
            return all_signals
            
        except Exception as e:
            logger.error(f"[ERROR] Cycle failed: {e}")
            return []

    def _execute_paper_trades(self, signals: List[Dict], current_prices: Dict[str, float]):
        """Execute paper trades"""
        try:
            
            # Check portfolio protection before trading
            if self.paper_trader.check_portfolio_protection():
                logger.warning("[PORTFOLIO PROTECTION] Trading paused due to risk limits")
                return
            
            # Check stop losses first
            stop_losses = self.paper_trader.check_stop_losses(current_prices)
            if stop_losses:
                logger.info(f"[STOP LOSS] Executed {len(stop_losses)} stop loss orders")
            
            # Filter tradeable signals
            tradeable_signals = [s for s in signals if s['confidence'] >= self.paper_trader.min_confidence]
            
            if tradeable_signals:
                logger.info(f"[TRADING] Processing {len(tradeable_signals)} tradeable signals")
                
                executed = 0
                rejected = 0
                
                for signal in tradeable_signals:
                    result = self.paper_trader.execute_trade(signal)
                    
                    if result['status'] == 'EXECUTED':
                        executed += 1
                    else:
                        rejected += 1
                
                if executed > 0:
                    logger.info(f"[TRADING SUMMARY] Executed: {executed}, Rejected: {rejected}")
                    
        except Exception as e:
            logger.error(f"[TRADING ERROR] {e}")

    def _log_portfolio_status(self):
        """Log portfolio status"""
        try:
            summary = self.paper_trader.get_portfolio_summary()
            
            logger.info("[PORTFOLIO STATUS]")
            logger.info(f"  Cash: Rs{summary['current_cash']:,.0f} | "
                       f"Invested: Rs{summary['invested_amount']:,.0f} | "
                       f"Total: Rs{summary['total_portfolio_value']:,.0f}")
            logger.info(f"  Return: Rs{summary['total_return']:,.0f} ({summary['return_percent']:+.2f}%) | "
                       f"Positions: {summary['active_positions']} | Trades: {summary['total_trades']}")
            
            if summary['total_trades'] > 0:
                logger.info(f"  Win Rate: {summary['win_rate']:.1f}% | "
                           f"Winners: {summary['winning_trades']} | Losers: {summary['losing_trades']}")
                    
        except Exception as e:
            logger.error(f"[PORTFOLIO ERROR] {e}")

    def run(self):
        """Run the trading bot"""
        logger.info(f"[START] NSE500 Trading Bot v{settings.VERSION}")
        logger.info(f"[USER] User: {settings.USER}")
        logger.info(f"[TIME] {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        logger.info(f"[CONFIG] Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
        logger.info(f"[CONFIG] Paper Trading: ENABLED with Rs 1,00,000")
        
        self.running = True
        
        try:
            while self.running:
                cycle_start = datetime.now()
                
                signals = self.execute_cycle()
                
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
        """Shutdown with final report"""
        self.running = False
        
        uptime = datetime.now() - self.startup_time
        hours, remainder = divmod(uptime.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        summary = self.paper_trader.get_portfolio_summary()
        
        logger.info("=" * 80)
        logger.info("[FINAL REPORT] NSE500 TRADING BOT")
        logger.info("=" * 80)
        logger.info(f"[UPTIME] {int(hours)}h {int(minutes)}m {int(seconds)}s")
        logger.info(f"[CYCLES] {self.cycle_count}")
        logger.info(f"[SIGNALS] {self.total_signals}")
        logger.info(f"[TRADES] {summary['total_trades']}")
        logger.info(f"[FINAL RETURN] Rs{summary['total_return']:,.0f} ({summary['return_percent']:+.2f}%)")
        
        # Save final report
        report_file = self.paper_trader.save_trading_report()
        logger.info(f"[SAVED] Final report: {report_file}")
        
        logger.info("[GOODBYE] Trading Bot shutdown complete!")

# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def signal_handler(signum, frame):
    logger.info(f"Received signal {signum}, shutting down...")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description='NSE500 Trading Bot v3.0.0')
    parser.add_argument('--mock', action='store_true', help='Run with mock market data')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    
    args = parser.parse_args()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("[DEBUG] Debug logging enabled")
    
    # Print header
    print("=" * 90)
    print(f"[TARGET] {settings.APP_NAME} v{settings.VERSION} - TRADING EDITION")
    print(f"[USER] User: {settings.USER}")
    print(f"[DATE] Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"[MODE] Mode: {'MOCK DATA' if args.mock else 'LIVE DATA'}")
    print(f"[TRADING] Paper Trading: ENABLED with Rs 1,00,000 capital")
    print(f"[STRATEGIES] Active: {', '.join(settings.ACTIVE_STRATEGIES)}")
    print(f"[SYMBOLS] Processing: {settings.SYMBOLS_MAX_COUNT} symbols")
    print("=" * 90)
    
    # Initialize and run
    api_client = TradingUpstoxClient(mock_mode=args.mock)
    app = NSE500TradingBot(api_client=api_client)
    app.run()

if __name__ == "__main__":
    main()