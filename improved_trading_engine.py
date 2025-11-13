#!/usr/bin/env python3
"""
🚀 IMPROVED UNIFIED TRADING ENGINE
Complete rewrite consolidating all features:
- Configuration management
- Secure token handling
- Advanced error handling
- Technical indicators
- Risk management
- Monitoring and alerts
"""

import os
import sys
import time
import json
import logging
import sqlite3
import requests
import signal
from pathlib import Path
from datetime import datetime, time as dt_time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from threading import Thread, Lock, Event
from enum import Enum

# Import improved modules
from config_manager import config, PROJECT_ROOT, LOG_DIR, DATA_DIR
from token_manager import token_manager
from error_handler import (
    retry_with_backoff, CircuitBreaker, CircuitBreakerConfig,
    rate_limiter, error_tracker, CircuitBreakerOpen, RateLimitException
)
from technical_indicators import TechnicalIndicators, EnsembleSignalGenerator, OHLCV

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

def setup_logging():
    """Configure logging with file and console output"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    log_file = LOG_DIR / f"trading_bot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(log_format))
    root_logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format))
    root_logger.addHandler(console_handler)

    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized. Log file: {log_file}")
    return logger

logger = setup_logging()

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class Position:
    """Trade position"""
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

@dataclass
class Trade:
    """Completed trade"""
    id: str
    symbol: str
    side: str
    quantity: int
    entry_price: float
    exit_price: float
    entry_time: str
    exit_time: str
    pnl: float
    pnl_percent: float

# ============================================================================
# DATABASE MANAGER WITH IMPROVEMENTS
# ============================================================================

class ImprovedDatabaseManager:
    """Enhanced database with connection pooling and indexing"""

    def __init__(self, db_path: str = None):
        """Initialize database manager"""
        self.db_path = db_path or config.database.path
        self.lock = Lock()
        self.connections: Dict[int, sqlite3.Connection] = {}
        self.init_database()
        logger.info(f"Database initialized: {self.db_path}")

    def init_database(self):
        """Initialize database schema with indexes"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()

            try:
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
                    updated_at TEXT
                )''')

                # Trades table
                c.execute('''CREATE TABLE IF NOT EXISTS trades (
                    id TEXT PRIMARY KEY,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    entry_price REAL NOT NULL,
                    exit_price REAL NOT NULL,
                    entry_time TEXT NOT NULL,
                    exit_time TEXT NOT NULL,
                    pnl REAL NOT NULL,
                    pnl_percent REAL NOT NULL,
                    created_at TEXT
                )''')

                # Market data table
                c.execute('''CREATE TABLE IF NOT EXISTS market_data (
                    symbol TEXT,
                    timestamp REAL,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume INTEGER,
                    PRIMARY KEY (symbol, timestamp)
                )''')

                # Signals table
                c.execute('''CREATE TABLE IF NOT EXISTS signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    signal TEXT NOT NULL,
                    confidence REAL,
                    timestamp TEXT,
                    indicators JSON
                )''')

                # Health logs
                c.execute('''CREATE TABLE IF NOT EXISTS health_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    status TEXT,
                    message TEXT,
                    error_code INTEGER
                )''')

                # Create indexes
                if config.database.enable_indexing:
                    c.execute('CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol)')
                    c.execute('CREATE INDEX IF NOT EXISTS idx_positions_status ON positions(status)')
                    c.execute('CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol)')
                    c.execute('CREATE INDEX IF NOT EXISTS idx_trades_date ON trades(entry_time)')
                    c.execute('CREATE INDEX IF NOT EXISTS idx_signals_symbol ON signals(symbol)')
                    c.execute('CREATE INDEX IF NOT EXISTS idx_signals_timestamp ON signals(timestamp)')
                    logger.info("Database indexes created")

                conn.commit()

            except Exception as e:
                logger.error(f"Error initializing database: {e}")
                raise
            finally:
                conn.close()

    def get_connection(self) -> sqlite3.Connection:
        """Get thread-safe database connection"""
        thread_id = Thread().ident
        if thread_id not in self.connections:
            self.connections[thread_id] = sqlite3.connect(self.db_path, timeout=30)
        return self.connections[thread_id]

    def execute(self, query: str, params: tuple = (), fetch_one: bool = False):
        """Execute query safely"""
        with self.lock:
            conn = self.get_connection()
            c = conn.cursor()
            try:
                c.execute(query, params)
                if fetch_one:
                    result = c.fetchone()
                else:
                    result = c.fetchall()
                conn.commit()
                return result
            except Exception as e:
                logger.error(f"Database error: {e}")
                conn.rollback()
                raise

    def save_position(self, position: Position):
        """Save position to database"""
        query = '''INSERT OR REPLACE INTO positions
                   (id, symbol, quantity, side, entry_price, current_price,
                    entry_time, stop_loss, take_profit, unrealized_pnl, status, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
        params = (
            position.id, position.symbol, position.quantity, position.side,
            position.entry_price, position.current_price, position.entry_time,
            position.stop_loss, position.take_profit, position.unrealized_pnl,
            position.status, datetime.now().isoformat()
        )
        self.execute(query, params)
        logger.debug(f"Position saved: {position.symbol}")

    def save_trade(self, trade: Trade):
        """Save completed trade to database"""
        query = '''INSERT INTO trades
                   (id, symbol, side, quantity, entry_price, exit_price,
                    entry_time, exit_time, pnl, pnl_percent, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
        params = (
            trade.id, trade.symbol, trade.side, trade.quantity,
            trade.entry_price, trade.exit_price, trade.entry_time,
            trade.exit_time, trade.pnl, trade.pnl_percent,
            datetime.now().isoformat()
        )
        self.execute(query, params)
        logger.info(f"Trade completed: {trade.symbol} P&L: ₹{trade.pnl:.2f}")

    def get_open_positions(self) -> List[Position]:
        """Get all open positions"""
        query = "SELECT * FROM positions WHERE status = 'OPEN'"
        results = self.execute(query)
        positions = []
        for row in results:
            pos = Position(*row[:11])  # Match Position dataclass
            positions.append(pos)
        return positions

    def get_daily_pnl(self) -> Tuple[float, float]:
        """Get today's P&L"""
        today = datetime.now().date()
        query = f'''SELECT SUM(CASE WHEN pnl > 0 THEN pnl ELSE 0 END),
                           SUM(CASE WHEN pnl < 0 THEN pnl ELSE 0 END)
                    FROM trades WHERE DATE(exit_time) = '{today}' '''
        result = self.execute(query, fetch_one=True)
        profit = result[0] if result[0] else 0
        loss = result[1] if result[1] else 0
        return profit, loss

# ============================================================================
# API CLIENT WITH RETRY AND CIRCUIT BREAKER
# ============================================================================

class ImprovedAPIClient:
    """API client with retry, rate limiting, and circuit breaker"""

    def __init__(self):
        """Initialize API client"""
        self.base_url = config.api.base_url
        self.circuit_breaker = CircuitBreaker("API", CircuitBreakerConfig(
            failure_threshold=5,
            timeout_seconds=120
        ))
        logger.info("API client initialized")

    @retry_with_backoff(
        max_retries=3,
        initial_delay=1.0,
        backoff_factor=2.0,
        exceptions=(requests.RequestException, RateLimitException)
    )
    def get_market_data(self, symbol: str) -> Optional[Dict]:
        """Fetch market data with retry logic"""
        try:
            # Rate limiting
            if not rate_limiter.acquire():
                wait_time = rate_limiter.get_wait_time()
                logger.warning(f"Rate limit reached, waiting {wait_time:.1f}s")
                time.sleep(wait_time)

            # Circuit breaker
            def fetch():
                headers = token_manager.get_headers()
                url = f"{self.base_url}/market-quote/?mode=LTP&instruments=NSE_EQ%7C{symbol}"
                response = requests.get(url, headers=headers, timeout=config.api.timeout)
                response.raise_for_status()
                return response.json()

            return self.circuit_breaker.call(fetch)

        except CircuitBreakerOpen as e:
            logger.error(f"Circuit breaker open: {e}")
            error_tracker.record_error(e, "CircuitBreakerOpen")
            return None
        except Exception as e:
            logger.error(f"Failed to fetch market data for {symbol}: {e}")
            error_tracker.record_error(e, "APIError")
            return None

    @retry_with_backoff(max_retries=2, exceptions=(requests.RequestException,))
    def place_order(self, symbol: str, side: str, quantity: int) -> Optional[Dict]:
        """Place order with retry logic"""
        try:
            headers = token_manager.get_headers()
            url = f"{self.base_url}/order/place"

            payload = {
                "instrument_token": symbol,
                "quantity": quantity,
                "product": "I",
                "validity": "DAY",
                "price": 0,
                "tag": "trading_bot",
                "order_type": "MARKET",
                "transaction_type": side,
                "disclosed_quantity": 0,
                "trigger_price": 0,
                "is_amo": False
            }

            response = requests.post(url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()

            if result.get("status") == "success":
                logger.info(f"✅ Order placed: {side} {quantity}x {symbol}")
                return result
            else:
                raise Exception(f"Order failed: {result}")

        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            error_tracker.record_error(e, "OrderError")
            return None

# ============================================================================
# MAIN TRADING ENGINE
# ============================================================================

class ImprovedTradingEngine:
    """Main trading engine with all improvements"""

    def __init__(self):
        """Initialize trading engine"""
        self.config = config
        self.db = ImprovedDatabaseManager()
        self.api = ImprovedAPIClient()
        self.ensemble = EnsembleSignalGenerator(
            confidence_threshold=config.trading.min_confidence
        )

        # State management
        self.running = False
        self.positions: List[Position] = []
        self.daily_profit = 0.0
        self.daily_loss = 0.0

        logger.info("Trading engine initialized")
        logger.info(f"Mode: {config.trading.mode}")
        logger.info(f"Capital: ₹{config.trading.capital_amount}")
        logger.info(f"Max daily loss: ₹{config.trading.max_daily_loss}")
        logger.info(f"Max daily profit: ₹{config.trading.max_daily_profit}")

    def is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        now = datetime.now().time()
        start = dt_time(
            config.trading.trading_start_hour,
            config.trading.trading_start_minute
        )
        end = dt_time(
            config.trading.trading_end_hour,
            config.trading.trading_end_minute
        )
        return start <= now <= end

    def is_auto_squareoff_time(self) -> bool:
        """Check if it's time for auto square-off"""
        now = datetime.now().time()
        squareoff = dt_time(
            config.trading.auto_squareoff_hour,
            config.trading.auto_squareoff_minute
        )
        return now >= squareoff

    def check_position_stops(self):
        """Check and handle stop-loss and take-profit"""
        for position in self.positions[:]:  # Copy to allow modification
            if position.status != "OPEN":
                continue

            # Check take-profit
            if position.side == "BUY" and position.current_price >= position.take_profit:
                self.close_position(position, "take_profit")
            # Check stop-loss
            elif position.side == "BUY" and position.current_price <= position.stop_loss:
                self.close_position(position, "stop_loss")

    def close_position(self, position: Position, reason: str = "manual"):
        """Close an open position"""
        position.status = "CLOSED"
        pnl = (position.current_price - position.entry_price) * position.quantity
        pnl_percent = (pnl / (position.entry_price * position.quantity)) * 100

        trade = Trade(
            id=position.id,
            symbol=position.symbol,
            side=position.side,
            quantity=position.quantity,
            entry_price=position.entry_price,
            exit_price=position.current_price,
            entry_time=position.entry_time,
            exit_time=datetime.now().isoformat(),
            pnl=pnl,
            pnl_percent=pnl_percent
        )

        self.db.save_trade(trade)
        logger.info(
            f"Position closed ({reason}): {position.symbol} "
            f"P&L: ₹{pnl:.2f} ({pnl_percent:.2f}%)"
        )

        # Remove from positions list
        self.positions = [p for p in self.positions if p.id != position.id]

    def auto_squareoff(self):
        """Close all positions"""
        logger.warning("🛑 Auto square-off triggered")
        for position in self.positions[:]:
            self.close_position(position, "auto_squareoff")
        logger.info("✅ All positions closed")

    def generate_trade_signal(self, symbol: str, price_data: List[float]) -> Tuple[str, float]:
        """Generate trading signal"""
        if len(price_data) < 30:
            return "HOLD", 0.5

        signal, confidence = self.ensemble.generate_signal(price_data)

        logger.debug(
            f"Signal for {symbol}: {signal} (confidence: {confidence:.2f})"
        )

        return signal, confidence

    def execute_trade(self, symbol: str, signal: str, confidence: float, price: float):
        """Execute trade based on signal"""
        if config.trading.mode == "simulation":
            logger.info(f"🧾 [SIMULATION] {signal} {symbol} @ ₹{price:.2f}")
            return

        # Check risk conditions
        if self.daily_loss <= -config.trading.max_daily_loss:
            logger.warning(f"Daily loss limit reached: ₹{self.daily_loss:.2f}")
            return

        if self.daily_profit >= config.trading.max_daily_profit:
            logger.info(f"Daily profit target reached: ₹{self.daily_profit:.2f}")
            return

        if len(self.positions) >= config.trading.max_positions:
            logger.warning("Maximum positions reached")
            return

        # Execute order
        if signal == "BUY":
            self.api.place_order(symbol, "BUY", 1)
        elif signal == "SELL":
            self.api.place_order(symbol, "SELL", 1)

    def main_loop(self):
        """Main trading loop"""
        logger.info("Starting trading loop...")
        self.running = True

        try:
            while self.running:
                current_time = datetime.now()
                logger.info(f"Cycle: {current_time.strftime('%H:%M:%S')}")

                # Check if trading hours
                if not self.is_trading_hours():
                    logger.debug("Outside trading hours")
                    time.sleep(60)
                    continue

                # Check auto square-off
                if self.is_auto_squareoff_time():
                    self.auto_squareoff()
                    self.running = False
                    break

                # Check position stops
                self.check_position_stops()

                # Process symbols
                symbols = ["RELIANCE", "INFY", "HDFCBANK", "TCS", "HINDUNILVR"]
                for symbol in symbols:
                    market_data = self.api.get_market_data(symbol)
                    if not market_data:
                        continue

                    price = market_data.get("price", 0)
                    signal, confidence = self.generate_trade_signal(symbol, [price])

                    self.execute_trade(symbol, signal, confidence, price)

                # Sleep before next cycle
                logger.info(f"Next cycle in {config.trading.cycle_interval_sec}s...")
                time.sleep(config.trading.cycle_interval_sec)

        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Critical error: {e}")
            error_tracker.record_error(e)
        finally:
            self.cleanup()

    def cleanup(self):
        """Cleanup before shutdown"""
        logger.info("Cleaning up...")
        if self.positions:
            logger.warning("Closing open positions...")
            self.auto_squareoff()
        logger.info("✅ Shutdown complete")

    def run(self):
        """Start the trading engine"""
        logger.info("=" * 80)
        logger.info("🚀 IMPROVED TRADING ENGINE STARTED")
        logger.info("=" * 80)

        self.main_loop()


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Validate configuration
    is_valid, errors = config.validate()
    if not is_valid:
        logger.error("Configuration validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        sys.exit(1)

    # Create and run engine
    try:
        engine = ImprovedTradingEngine()
        engine.run()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
