#!/usr/bin/env python3
"""
🏆 PRODUCTION-GRADE TRADING ENGINE
Version: 3.0 - Enterprise Ready
Features: Error Recovery, DB Persistence, Health Monitoring, Alert System
"""

import os
import sys
import time
import json
import logging
import sqlite3
import requests
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from dotenv import load_dotenv
import csv
from threading import Thread, Lock
import hashlib

# ============================================================================
# ENUMS & DATA CLASSES
# ============================================================================

class OrderStatus(Enum):
    PENDING = "pending"
    OPEN = "open"
    FILLED = "filled"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class TradingMode(Enum):
    LIVE = "live"
    SIMULATION = "simulation"

@dataclass
class Position:
    id: str
    symbol: str
    quantity: int
    side: str  # BUY or SELL
    entry_price: float
    current_price: float
    entry_time: str
    stop_loss: float
    take_profit: float
    unrealized_pnl: float = 0.0
    status: str = "OPEN"
    order_id: str = ""

@dataclass
class Trade:
    id: str
    symbol: str
    side: str
    quantity: int
    price: float
    timestamp: str
    pnl: float = 0.0
    status: str = "COMPLETED"

# ============================================================================
# DATABASE MANAGER
# ============================================================================

class DatabaseManager:
    def __init__(self, db_path: str = "trading_bot.db"):
        self.db_path = db_path
        self.lock = Lock()
        self.init_database()
        
    def init_database(self):
        """Initialize database schema"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Positions table
            c.execute('''CREATE TABLE IF NOT EXISTS positions (
                id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                side TEXT NOT NULL,
                entry_price REAL NOT NULL,
                current_price REAL NOT NULL,
                entry_time TEXT NOT NULL,
                stop_loss REAL NOT NULL,
                take_profit REAL NOT NULL,
                unrealized_pnl REAL DEFAULT 0,
                status TEXT DEFAULT 'OPEN',
                order_id TEXT,
                updated_at TEXT
            )''')
            
            # Trades table
            c.execute('''CREATE TABLE IF NOT EXISTS trades (
                id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                timestamp TEXT NOT NULL,
                pnl REAL DEFAULT 0,
                status TEXT DEFAULT 'COMPLETED'
            )''')
            
            # System state table
            c.execute('''CREATE TABLE IF NOT EXISTS system_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )''')
            
            # Health logs table
            c.execute('''CREATE TABLE IF NOT EXISTS health_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT,
                details TEXT
            )''')
            
            conn.commit()
            conn.close()
            logging.info("✅ Database initialized")
    
    def save_position(self, position: Position):
        """Save or update position"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''INSERT OR REPLACE INTO positions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                     (position.id, position.symbol, position.quantity, position.side,
                      position.entry_price, position.current_price, position.entry_time,
                      position.stop_loss, position.take_profit, position.unrealized_pnl,
                      position.status, position.order_id, datetime.now().isoformat()))
            conn.commit()
            conn.close()
    
    def get_open_positions(self) -> List[Position]:
        """Retrieve all open positions"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("SELECT * FROM positions WHERE status='OPEN'")
            rows = c.fetchall()
            conn.close()
            
            positions = []
            for row in rows:
                positions.append(Position(
                    id=row[0], symbol=row[1], quantity=row[2], side=row[3],
                    entry_price=row[4], current_price=row[5], entry_time=row[6],
                    stop_loss=row[7], take_profit=row[8], unrealized_pnl=row[9],
                    status=row[10], order_id=row[11]
                ))
            return positions
    
    def close_position(self, position_id: str):
        """Mark position as closed"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("UPDATE positions SET status='CLOSED', updated_at=? WHERE id=?",
                     (datetime.now().isoformat(), position_id))
            conn.commit()
            conn.close()
    
    def save_trade(self, trade: Trade):
        """Save completed trade"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''INSERT INTO trades VALUES (?,?,?,?,?,?,?,?)''',
                     (trade.id, trade.symbol, trade.side, trade.quantity,
                      trade.price, trade.timestamp, trade.pnl, trade.status))
            conn.commit()
            conn.close()
    
    def get_daily_pnl(self) -> float:
        """Calculate today's P&L"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            today = datetime.now().date().isoformat()
            c.execute("SELECT SUM(pnl) FROM trades WHERE DATE(timestamp)=?", (today,))
            result = c.fetchone()[0]
            conn.close()
            return result if result else 0.0
    
    def save_state(self, key: str, value: str):
        """Save system state"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO system_state VALUES (?,?,?)",
                     (key, value, datetime.now().isoformat()))
            conn.commit()
            conn.close()
    
    def get_state(self, key: str) -> Optional[str]:
        """Get system state"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("SELECT value FROM system_state WHERE key=?", (key,))
            result = c.fetchone()
            conn.close()
            return result[0] if result else None
    
    def log_health(self, status: str, message: str, details: str = ""):
        """Log health status"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("INSERT INTO health_logs (timestamp, status, message, details) VALUES (?,?,?,?)",
                     (datetime.now().isoformat(), status, message, details))
            conn.commit()
            conn.close()

# ============================================================================
# CONFIGURATION
# ============================================================================

class ProductionConfig:
    def __init__(self):
        load_dotenv()
        
        # API Configuration
        self.api_key = os.getenv("UPSTOX_API_KEY", "")
        self.api_secret = os.getenv("UPSTOX_API_SECRET", "")
        self.access_token = os.getenv("UPSTOX_ACCESS_TOKEN", "")
        
        # Trading Mode
        mode = os.getenv("TRADING_MODE", "simulation").lower()
        self.trading_mode = TradingMode.LIVE if mode == "live" else TradingMode.SIMULATION
        
        # Capital Management
        self.initial_capital = float(os.getenv("CAPITAL_AMOUNT", "5000"))
        self.max_position_size = 1500.0
        self.max_positions = 3
        self.max_capital_per_trade = 0.30  # 30% max per trade
        
        # Risk Management
        self.stop_loss_percent = 1.5
        self.take_profit_percent = 3.0
        self.max_daily_loss = 200.0
        self.max_daily_profit = 500.0
        self.trailing_stop_percent = 1.0
        
        # Timing
        self.market_start = "09:15"
        self.market_end = "15:30"
        self.auto_square_off_time = "15:05"
        self.stop_trading_time = "15:00"
        self.cycle_interval = 60
        
        # Strategy
        self.min_confidence = 0.65
        self.symbols = os.getenv("WATCHLIST", "RELIANCE,INFY,HDFCBANK,TCS,ICICIBANK").split(",")
        
        # Retry Configuration
        self.max_retries = 3
        self.retry_delay = 2
        self.api_timeout = 10
        
        # Telegram Alerts (optional)
        self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
        
        logging.info(f"✅ Config: {self.trading_mode.value.upper()} | Capital: ₹{self.initial_capital:,.0f}")

# ============================================================================
# INSTRUMENT MANAGER
# ============================================================================

class InstrumentManager:
    def __init__(self):
        self.instruments = {}
        self.load_instruments()
    
    def load_instruments(self):
        """Load instruments from CSV"""
        csv_path = "instruments.csv"
        if not os.path.exists(csv_path):
            logging.error(f"❌ {csv_path} not found")
            return
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    symbol = row.get('trading_symbol', '').strip().upper()
                    key = row.get('instrument_key', '').strip()
                    if symbol and key:
                        self.instruments[symbol] = key
            logging.info(f"✅ Loaded {len(self.instruments)} instruments")
        except Exception as e:
            logging.error(f"❌ Error loading instruments: {e}")
    
    def get_token(self, symbol: str) -> Optional[str]:
        """Get instrument token for symbol"""
        return self.instruments.get(symbol.upper())

# ============================================================================
# API CLIENT WITH RETRY LOGIC
# ============================================================================

class RobustAPIClient:
    def __init__(self, config: ProductionConfig):
        self.config = config
        self.base_url = "https://api.upstox.com/v2"
        self.session = requests.Session()
        self.instruments = InstrumentManager()
        self.token_last_refreshed = datetime.now()
        
        if config.trading_mode == TradingMode.LIVE:
            self.session.headers.update({
                'Authorization': f'Bearer {config.access_token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
            logging.info("🔐 Live API configured")
        else:
            self.paper_balance = config.initial_capital
            logging.info("📄 Simulation mode active")
    
    def _retry_request(self, func, *args, **kwargs):
        """Execute request with retry logic"""
        for attempt in range(self.config.max_retries):
            try:
                return func(*args, **kwargs)
            except requests.exceptions.RequestException as e:
                logging.warning(f"⚠️ API request failed (attempt {attempt+1}/{self.config.max_retries}): {e}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay * (attempt + 1))
                else:
                    raise
        return None
    
    def verify_connection(self) -> Tuple[bool, str]:
        """Verify API connection"""
        if self.config.trading_mode == TradingMode.SIMULATION:
            return True, "✅ Simulation mode"
        
        try:
            def _check():
                r = self.session.get(f"{self.base_url}/user/profile", timeout=self.config.api_timeout)
                if r.status_code == 200:
                    name = r.json().get('data', {}).get('user_name', 'Unknown')
                    return True, f"✅ Connected as {name}"
                return False, f"❌ API error: {r.status_code}"
            
            return self._retry_request(_check)
        except Exception as e:
            return False, f"❌ Connection failed: {str(e)}"
    
    def get_live_price(self, symbol: str) -> Optional[float]:
        """Get current market price with retry"""
        if self.config.trading_mode == TradingMode.SIMULATION:
            base_prices = {
                'RELIANCE': 2850, 'TCS': 4100, 'INFY': 1750,
                'HDFCBANK': 1720, 'ICICIBANK': 1200
            }
            base = base_prices.get(symbol, 1000)
            return base * (1 + np.random.uniform(-0.02, 0.02))
        
        try:
            token = self.instruments.get_token(symbol)
            if not token:
                logging.warning(f"⚠️ No token for {symbol}")
                return None
            
            def _fetch():
                url = f"{self.base_url}/market-quote/ltp?symbol={token}"
                r = self.session.get(url, timeout=self.config.api_timeout)
                if r.status_code == 200:
                    data = r.json().get('data', {})
                    for key, value in data.items():
                        if symbol.upper() in key and 'last_price' in value:
                            return float(value['last_price'])
                logging.warning(f"⚠️ No price data for {symbol}")
                return None
            
            return self._retry_request(_fetch)
        except Exception as e:
            logging.error(f"❌ Price fetch error {symbol}: {e}")
            return None
    
    def place_order(self, symbol: str, side: str, quantity: int, price: float) -> Tuple[bool, str, str]:
        """Place order with verification - returns (success, order_id, message)"""
        token = self.instruments.get_token(symbol)
        if not token:
            return False, "", f"No token for {symbol}"
        
        if price <= 0:
            return False, "", f"Invalid price for {symbol}"
        
        if self.config.trading_mode == TradingMode.SIMULATION:
            order_id = f"SIM_{int(time.time())}_{symbol}"
            logging.info(f"📝 SIMULATED {side} {quantity} {symbol} @ ₹{price:.2f}")
            return True, order_id, "Simulated order"
        
        try:
            def _place():
                payload = {
                    "instrument_token": token,
                    "quantity": quantity,
                    "product": "I",
                    "validity": "DAY",
                    "price": 0,
                    "tag": "prod_bot_v3",
                    "order_type": "MARKET",
                    "transaction_type": side,
                    "disclosed_quantity": 0,
                    "trigger_price": 0,
                    "is_amo": False
                }
                
                r = self.session.post(
                    f"{self.base_url}/order/place",
                    json=payload,
                    timeout=self.config.api_timeout
                )
                
                if r.status_code == 200:
                    result = r.json()
                    if result.get('status') == 'success':
                        order_id = result.get('data', {}).get('order_id', 'UNKNOWN')
                        # Verify order status
                        time.sleep(1)
                        if self.verify_order_status(order_id):
                            return True, order_id, "Order placed successfully"
                        return False, order_id, "Order placed but verification failed"
                
                return False, "", f"Order failed: {r.text[:200]}"
            
            return self._retry_request(_place)
        except Exception as e:
            logging.error(f"❌ Order exception {symbol}: {e}")
            return False, "", f"Exception: {str(e)}"
    
    def verify_order_status(self, order_id: str) -> bool:
        """Verify if order was filled"""
        if self.config.trading_mode == TradingMode.SIMULATION:
            return True
        
        try:
            r = self.session.get(
                f"{self.base_url}/order/history?order_id={order_id}",
                timeout=self.config.api_timeout
            )
            if r.status_code == 200:
                data = r.json().get('data', [])
                if data:
                    status = data[-1].get('status', '').upper()
                    return status in ['COMPLETE', 'FILLED']
        except Exception as e:
            logging.error(f"❌ Order verification failed: {e}")
        return False
    
    def get_balance(self) -> float:
        """Get available balance"""
        if self.config.trading_mode == TradingMode.SIMULATION:
            return self.paper_balance
        
        try:
            def _fetch():
                r = self.session.get(
                    f"{self.base_url}/user/get-funds-and-margin",
                    timeout=self.config.api_timeout
                )
                if r.status_code == 200:
                    return float(r.json()['data']['equity']['available_margin'])
                return 0.0
            
            return self._retry_request(_fetch)
        except:
            return 0.0
    
    def check_token_expiry(self):
        """Check if token needs refresh (tokens expire after 24 hours)"""
        if datetime.now() - self.token_last_refreshed > timedelta(hours=23):
            logging.warning("⚠️ Token expiring soon - needs refresh")
            return False
        return True

# ============================================================================
# ALERT SYSTEM
# ============================================================================

class AlertSystem:
    def __init__(self, config: ProductionConfig):
        self.config = config
        self.enabled = bool(config.telegram_bot_token and config.telegram_chat_id)
        if self.enabled:
            logging.info("✅ Telegram alerts enabled")
    
    def send_alert(self, message: str, level: str = "INFO"):
        """Send alert via Telegram"""
        if not self.enabled:
            return
        
        emoji = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "❌", "SUCCESS": "✅"}
        formatted = f"{emoji.get(level, 'ℹ️')} {message}"
        
        try:
            url = f"https://api.telegram.org/bot{self.config.telegram_bot_token}/sendMessage"
            requests.post(url, json={
                "chat_id": self.config.telegram_chat_id,
                "text": formatted,
                "parse_mode": "HTML"
            }, timeout=5)
        except Exception as e:
            logging.error(f"Failed to send alert: {e}")

# ============================================================================
# STRATEGY ENGINE
# ============================================================================

class StrategyEngine:
    def __init__(self, config: ProductionConfig):
        self.config = config
        self.price_history = {}
    
    def generate_signals(self, market_data: Dict[str, float]) -> List[dict]:
        """Generate trading signals"""
        signals = []
        
        for symbol, price in market_data.items():
            if symbol not in self.price_history:
                self.price_history[symbol] = []
            
            self.price_history[symbol].append(price)
            if len(self.price_history[symbol]) > 20:
                self.price_history[symbol] = self.price_history[symbol][-20:]
            
            if len(self.price_history[symbol]) < 5:
                continue
            
            prices = np.array(self.price_history[symbol])
            sma_5 = np.mean(prices[-5:])
            sma_10 = np.mean(prices[-10:]) if len(prices) >= 10 else sma_5
            
            change_pct = ((price - prices[-2]) / prices[-2]) * 100 if len(prices) > 1 else 0
            
            confidence, action = 0.0, "HOLD"
            
            # BUY signal: price above SMA5, positive momentum
            if price > sma_5 * 1.005 and sma_5 > sma_10 and change_pct > 0.3:
                confidence = min(0.85, 0.65 + (change_pct / 10))
                action = "BUY"
            
            # SELL signal: price below SMA5, negative momentum
            elif price < sma_5 * 0.995 and sma_5 < sma_10 and change_pct < -0.3:
                confidence = min(0.85, 0.65 + (abs(change_pct) / 10))
                action = "SELL"
            
            if confidence >= self.config.min_confidence and action != "HOLD":
                signals.append({
                    'symbol': symbol,
                    'action': action,
                    'confidence': confidence,
                    'price': price
                })
        
        return sorted(signals, key=lambda x: x['confidence'], reverse=True)

# ============================================================================
# RISK MANAGER
# ============================================================================

class RiskManager:
    def __init__(self, config: ProductionConfig, db: DatabaseManager):
        self.config = config
        self.db = db
    
    def can_trade(self, balance: float, position_count: int) -> Tuple[bool, str]:
        """Check if trading is allowed"""
        daily_pnl = self.db.get_daily_pnl()
        
        if daily_pnl <= -self.config.max_daily_loss:
            return False, f"Daily loss limit hit ₹{abs(daily_pnl):.2f}"
        
        if daily_pnl >= self.config.max_daily_profit:
            return False, f"Daily profit target reached ₹{daily_pnl:.2f}"
        
        if position_count >= self.config.max_positions:
            return False, f"Max positions: {position_count}/{self.config.max_positions}"
        
        if balance < 500:
            return False, f"Low balance ₹{balance:.2f}"
        
        return True, "OK"
    
    def calculate_position_size(self, price: float, balance: float) -> int:
        """Calculate safe position size"""
        max_value = min(
            self.config.max_position_size,
            balance * self.config.max_capital_per_trade
        )
        quantity = int(max_value / price)
        return max(1, quantity)
    
    def calculate_stops(self, entry_price: float, side: str) -> Tuple[float, float]:
        """Calculate stop loss and take profit"""
        if side == "BUY":
            stop_loss = entry_price * (1 - self.config.stop_loss_percent / 100)
            take_profit = entry_price * (1 + self.config.take_profit_percent / 100)
        else:  # SELL
            stop_loss = entry_price * (1 + self.config.stop_loss_percent / 100)
            take_profit = entry_price * (1 - self.config.take_profit_percent / 100)
        
        return round(stop_loss, 2), round(take_profit, 2)

# ============================================================================
# MAIN TRADING BOT
# ============================================================================

class ProductionTradingBot:
    def __init__(self):
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('production_bot.log'),
                logging.StreamHandler()
            ]
        )
        
        print("=" * 70)
        print("🚀 PRODUCTION TRADING BOT v3.0")
        print("=" * 70)
        
        self.config = ProductionConfig()
        self.db = DatabaseManager()
        self.api = RobustAPIClient(self.config)
        self.strategy = StrategyEngine(self.config)
        self.risk = RiskManager(self.config, self.db)
        self.alerts = AlertSystem(self.config)
        
        self.running = False
        self.cycle_count = 0
        self.health_status = "STARTING"
        
        # Start health monitor thread
        self.health_thread = Thread(target=self.health_monitor, daemon=True)
    
    def start(self):
        """Start the trading bot"""
        if not self.pre_flight_checks():
            logging.error("❌ Pre-flight checks failed")
            return
        
        self.alerts.send_alert("🚀 Trading bot started", "SUCCESS")
        self.health_thread.start()
        
        logging.info("\n✅ All systems ready. Starting trading...\n")
        self.running = True
        
        try:
            while self.running:
                self.trading_cycle()
                time.sleep(self.config.cycle_interval)
        except KeyboardInterrupt:
            logging.info("\n🛑 Manual stop")
        except Exception as e:
            logging.error(f"❌ Critical error: {e}")
            self.alerts.send_alert(f"Critical error: {e}", "ERROR")
        finally:
            self.shutdown()
    
    def pre_flight_checks(self) -> bool:
        """Comprehensive pre-flight checks"""
        logging.info("\n🔍 Pre-flight checks...")
        
        # Check API connection
        ok, msg = self.api.verify_connection()
        logging.info(msg)
        if not ok and self.config.trading_mode == TradingMode.LIVE:
            return False
        
        # Check balance
        balance = self.api.get_balance()
        logging.info(f"💰 Balance: ₹{balance:.2f}")
        if balance < 500:
            logging.error("❌ Insufficient balance")
            return False
        
        # Check token expiry
        if not self.api.check_token_expiry():
            logging.warning("⚠️ Token expiring soon - refresh recommended")
        
        # Check market hours
        now = datetime.now().time()
        market_start = datetime.strptime(self.config.market_start, "%H:%M").time()
        market_end = datetime.strptime(self.config.market_end, "%H:%M").time()
        
        if now < market_start or now > market_end:
            logging.warning(f"⚠️ Outside market hours ({self.config.market_start} - {self.config.market_end})")
        
        # Check instruments loaded
        if not self.api.instruments.instruments:
            logging.error("❌ No instruments loaded")
            return False
        
        # Recover any orphaned positions
        self.recover_positions()
        
        logging.info("✅ All checks passed\n")
        self.db.log_health("OK", "Pre-flight checks completed")
        return True
    
    def recover_positions(self):
        """Recover positions from database on restart"""
        positions = self.db.get_open_positions()
        if positions:
            logging.info(f"🔄 Recovering {len(positions)} positions from database")
            for pos in positions:
                logging.info(f"   {pos.symbol}: {pos.quantity} @ ₹{pos.entry_price}")
    
    def trading_cycle(self):
        """Execute one trading cycle"""
        self.cycle_count += 1
        timestamp = datetime.now().strftime('%H:%M:%S')
        logging.info(f"\n📊 Cycle {self.cycle_count} @ {timestamp}")
        
        self.health_status = "RUNNING"
        
        # Check if we should square off
        if self.should_square_off():
            self.execute_square_off()
            self.running = False
            return
        
        # Get market data
        market_data = self.get_market_data()
        if not market_data:
            logging.warning("⚠️ No market data available")
            self.db.log_health("WARNING", "No market data")
            return
        
        # Monitor existing positions
        self.monitor_positions(market_data)
        
        # Check if we can trade
        balance = self.api.get_balance()
        open_positions = self.db.get_open_positions()
        can_trade, reason = self.risk.can_trade(balance, len(open_positions))
        
        if not can_trade:
            logging.info(f"🛑 {reason}")
            return
        
        # Generate and execute signals
        signals = self.strategy.generate_signals(market_data)
        if signals:
            logging.info(f"📡 {len(signals)} signals generated")
            for signal in signals[:self.config.max_positions - len(open_positions)]:
                self.execute_trade(signal, balance, market_data)
        
        # Show status
        self.show_status(balance, open_positions)
        self.db.log_health("OK", f"Cycle {self.cycle_count} completed")
    
    def get_market_data(self) -> Dict[str, float]:
        """Fetch current market prices"""
        data = {}
        for symbol in self.config.symbols:
            price = self.api.get_live_price(symbol)
            if price:
                data[symbol] = price
        return data
    
    def execute_trade(self, signal: dict, balance: float, market_data: Dict[str, float]):
        """Execute a trade with full verification"""
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        
        # Check if position already exists
        open_positions = self.db.get_open_positions()
        if any(p.symbol == symbol for p in open_positions):
            logging.info(f"⏭️ Skipping {symbol} - already have position")
            return
        
        # Calculate position size
        quantity = self.risk.calculate_position_size(price, balance)
        order_value = quantity * price
        
        logging.info(f"\n💼 {action} {quantity} {symbol} @ ₹{price:.2f} (Conf: {signal['confidence']:.1%})")
        logging.info(f"   Order value: ₹{order_value:.2f}")
        
        # Place order
        success, order_id, message = self.api.place_order(symbol, action, quantity, price)
        
        if success:
            logging.info(f"✅ Order filled: {order_id}")
            
            # Calculate stops
            stop_loss, take_profit = self.risk.calculate_stops(price, action)
            
            # Create position
            position = Position(
                id=f"{symbol}_{int(time.time())}",
                symbol=symbol,
                quantity=quantity if action == "BUY" else -quantity,
                side=action,
                entry_price=price,
                current_price=price,
                entry_time=datetime.now().isoformat(),
                stop_loss=stop_loss,
                take_profit=take_profit,
                order_id=order_id
            )
            
            # Save to database
            self.db.save_position(position)
            
            # Send alert
            self.alerts.send_alert(
                f"Opened {action} {symbol}\n"
                f"Qty: {quantity} @ ₹{price:.2f}\n"
                f"SL: ₹{stop_loss:.2f} | TP: ₹{take_profit:.2f}",
                "SUCCESS"
            )
            
            logging.info(f"   SL: ₹{stop_loss:.2f} | TP: ₹{take_profit:.2f}")
        else:
            logging.error(f"❌ Order failed: {message}")
            self.db.log_health("ERROR", f"Order failed for {symbol}", message)
    
    def monitor_positions(self, market_data: Dict[str, float]):
        """Monitor and manage open positions"""
        positions = self.db.get_open_positions()
        if not positions:
            return
        
        logging.info(f"\n📈 Monitoring {len(positions)} positions...")
        
        for pos in positions:
            if pos.symbol not in market_data:
                logging.warning(f"⚠️ No price data for {pos.symbol}")
                continue
            
            current_price = market_data[pos.symbol]
            pos.current_price = current_price
            
            # Calculate P&L
            if pos.side == "BUY":
                pnl_pct = ((current_price - pos.entry_price) / pos.entry_price) * 100
            else:  # SELL
                pnl_pct = ((pos.entry_price - current_price) / pos.entry_price) * 100
            
            pos.unrealized_pnl = (pnl_pct / 100) * abs(pos.quantity) * pos.entry_price
            
            # Update in database
            self.db.save_position(pos)
            
            logging.info(f"   {pos.symbol}: ₹{current_price:.2f} | {pnl_pct:+.2f}% (₹{pos.unrealized_pnl:+.2f})")
            
            # Check exit conditions
            should_exit = False
            exit_reason = ""
            
            if pos.side == "BUY":
                if current_price >= pos.take_profit:
                    should_exit = True
                    exit_reason = "Take Profit"
                elif current_price <= pos.stop_loss:
                    should_exit = True
                    exit_reason = "Stop Loss"
            else:  # SELL
                if current_price <= pos.take_profit:
                    should_exit = True
                    exit_reason = "Take Profit"
                elif current_price >= pos.stop_loss:
                    should_exit = True
                    exit_reason = "Stop Loss"
            
            if should_exit:
                logging.info(f"   🎯 {exit_reason} triggered for {pos.symbol}")
                self.close_position(pos, current_price, exit_reason)
    
    def close_position(self, position: Position, current_price: float, reason: str):
        """Close a position with verification"""
        exit_side = "SELL" if position.side == "BUY" else "BUY"
        
        logging.info(f"\n🔄 Closing {position.symbol} - {reason}")
        
        success, order_id, message = self.api.place_order(
            position.symbol,
            exit_side,
            abs(position.quantity),
            current_price
        )
        
        if success:
            # Calculate final P&L
            if position.side == "BUY":
                pnl = (current_price - position.entry_price) * abs(position.quantity)
            else:
                pnl = (position.entry_price - current_price) * abs(position.quantity)
            
            logging.info(f"✅ Closed {position.symbol} | P&L: ₹{pnl:+.2f} | Reason: {reason}")
            
            # Mark position as closed
            self.db.close_position(position.id)
            
            # Save trade
            trade = Trade(
                id=f"T_{int(time.time())}",
                symbol=position.symbol,
                side=position.side,
                quantity=abs(position.quantity),
                price=current_price,
                timestamp=datetime.now().isoformat(),
                pnl=pnl
            )
            self.db.save_trade(trade)
            
            # Send alert
            self.alerts.send_alert(
                f"Closed {position.symbol}\n"
                f"Entry: ₹{position.entry_price:.2f} → Exit: ₹{current_price:.2f}\n"
                f"P&L: ₹{pnl:+.2f} ({reason})",
                "SUCCESS" if pnl > 0 else "WARNING"
            )
        else:
            logging.error(f"❌ Failed to close {position.symbol}: {message}")
            self.alerts.send_alert(f"Failed to close {position.symbol}: {message}", "ERROR")
    
    def should_square_off(self) -> bool:
        """Check if auto square-off time reached"""
        now = datetime.now().time()
        cutoff = datetime.strptime(self.config.auto_square_off_time, "%H:%M").time()
        return now >= cutoff
    
    def execute_square_off(self):
        """Square off all positions at end of day"""
        logging.info("\n🚨 Auto Square-Off Triggered")
        self.alerts.send_alert("Auto square-off started", "WARNING")
        
        positions = self.db.get_open_positions()
        market_data = self.get_market_data()
        
        for pos in positions:
            if pos.symbol in market_data:
                self.close_position(pos, market_data[pos.symbol], "Auto Square-Off")
            time.sleep(1)
        
        logging.info("✅ Square-off complete")
        self.show_daily_summary()
    
    def show_status(self, balance: float, positions: List[Position]):
        """Display current status"""
        total_pnl = sum(p.unrealized_pnl for p in positions)
        daily_pnl = self.db.get_daily_pnl()
        
        logging.info(
            f"\n💰 Balance: ₹{balance:.2f} | "
            f"Open: {len(positions)} | "
            f"Unrealized: ₹{total_pnl:+.2f} | "
            f"Today: ₹{daily_pnl:+.2f}"
        )
    
    def show_daily_summary(self):
        """Show end-of-day summary"""
        daily_pnl = self.db.get_daily_pnl()
        
        logging.info("\n" + "=" * 70)
        logging.info("📊 DAILY SUMMARY")
        logging.info("=" * 70)
        logging.info(f"Total Cycles: {self.cycle_count}")
        logging.info(f"Daily P&L: ₹{daily_pnl:+.2f}")
        
        return_pct = (daily_pnl / self.config.initial_capital) * 100
        logging.info(f"Return: {return_pct:+.2f}%")
        logging.info("=" * 70)
        
        # Send summary alert
        self.alerts.send_alert(
            f"<b>Daily Summary</b>\n"
            f"Cycles: {self.cycle_count}\n"
            f"P&L: ₹{daily_pnl:+.2f} ({return_pct:+.2f}%)",
            "SUCCESS" if daily_pnl > 0 else "WARNING"
        )
    
    def health_monitor(self):
        """Background health monitoring"""
        while self.running:
            try:
                # Log heartbeat
                self.db.save_state("last_heartbeat", datetime.now().isoformat())
                self.db.save_state("health_status", self.health_status)
                
                # Check API health
                if self.config.trading_mode == TradingMode.LIVE:
                    if not self.api.check_token_expiry():
                        self.alerts.send_alert("⚠️ Token expiring - refresh needed", "WARNING")
                
                time.sleep(60)  # Check every minute
            except Exception as e:
                logging.error(f"Health monitor error: {e}")
    
    def shutdown(self):
        """Graceful shutdown"""
        logging.info("\n🛑 Shutting down...")
        self.running = False
        
        # Close all positions
        positions = self.db.get_open_positions()
        if positions:
            logging.info("Closing all positions...")
            market_data = self.get_market_data()
            for pos in positions:
                if pos.symbol in market_data:
                    self.close_position(pos, market_data[pos.symbol], "Shutdown")
                    time.sleep(1)
        
        self.show_daily_summary()
        self.db.save_state("status", "STOPPED")
        self.alerts.send_alert("Bot stopped", "WARNING")
        logging.info("✅ Shutdown complete")

# ============================================================================
# ENTRY POINT
# ============================================================================

def main():
    bot = ProductionTradingBot()
    bot.start()

if __name__ == "__main__":
    main()