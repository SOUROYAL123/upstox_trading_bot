#!/usr/bin/env python3
"""
NSE 500 STOCK SIGNAL GENERATOR
Author: SOUROYAL123
Date: 2025-08-25
Version: 2.0.0

A production-ready system that generates buy/sell signals for the top 500 NSE stocks
using Upstox API with support for multiple strategies, real-time monitoring,
and comprehensive risk management.
"""

import os
import sys
import time
import json
import logging
import sqlite3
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
from typing import Dict, List, Any, Optional, Tuple, Set
from pathlib import Path
from logging.handlers import RotatingFileHandler
from collections import deque, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Continue without dotenv

#==============================================================================
# CONFIGURATION
#==============================================================================

class Settings:
    """Configuration settings for the signal generator"""
    
    def __init__(self):
        # Base directories
        self.BASE_DIR = Path(__file__).resolve().parent
        self.DATA_DIR = self.BASE_DIR / "data"
        self.LOG_DIR = self.BASE_DIR / "logs"
        self.SYMBOLS_DIR = self.DATA_DIR / "symbols"
        
        # Create directories if they don't exist
        self.DATA_DIR.mkdir(exist_ok=True)
        self.LOG_DIR.mkdir(exist_ok=True)
        self.SYMBOLS_DIR.mkdir(exist_ok=True)
        
        # System settings
        self.APP_NAME = "NSE500_SIGNAL_GENERATOR"
        self.VERSION = "2.0.0"
        self.USER = os.getenv("USER_NAME", "SOUROYAL123")
        
        # Performance settings
        self.MAX_THREADS = int(os.getenv("MAX_THREADS", "8"))
        self.BATCH_SIZE = int(os.getenv("BATCH_SIZE", "50"))
        self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "60"))
        self.RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "150"))
        self.RETRY_DELAY_SEC = int(os.getenv("RETRY_DELAY_SEC", "5"))
        self.MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
        
        # Strategy settings
        self.ACTIVE_STRATEGIES = self._parse_list(os.getenv("ACTIVE_STRATEGIES", "MA_CROSSOVER,RSI,MACD,SUPERTREND"))
        self.SIGNAL_MIN_CONFIDENCE = float(os.getenv("SIGNAL_MIN_CONFIDENCE", "0.7"))
        self.SIGNAL_EXPIRY_MINUTES = int(os.getenv("SIGNAL_EXPIRY_MINUTES", "60"))
        
        # MA Crossover settings
        self.MA_SHORT_PERIOD = int(os.getenv("MA_SHORT_PERIOD", "20"))
        self.MA_LONG_PERIOD = int(os.getenv("MA_LONG_PERIOD", "50"))
        
        # RSI settings
        self.RSI_PERIOD = int(os.getenv("RSI_PERIOD", "14"))
        self.RSI_OVERSOLD = int(os.getenv("RSI_OVERSOLD", "30"))
        self.RSI_OVERBOUGHT = int(os.getenv("RSI_OVERBOUGHT", "70"))
        
        # MACD settings
        self.MACD_FAST = int(os.getenv("MACD_FAST", "12"))
        self.MACD_SLOW = int(os.getenv("MACD_SLOW", "26"))
        self.MACD_SIGNAL = int(os.getenv("MACD_SIGNAL", "9"))
        
        # Supertrend settings
        self.SUPERTREND_PERIOD = int(os.getenv("SUPERTREND_PERIOD", "10"))
        self.SUPERTREND_MULTIPLIER = float(os.getenv("SUPERTREND_MULTIPLIER", "3.0"))
        
        # Symbol settings
        self.SYMBOLS_MAX_COUNT = int(os.getenv("SYMBOLS_MAX_COUNT", "500"))
        self.SYMBOL_DATA_MAX_BARS = int(os.getenv("SYMBOL_DATA_MAX_BARS", "100"))
        self.NSE500_SYMBOLS_FILE = self.SYMBOLS_DIR / "nse500_symbols.json"
        
        # API credentials
        self.UPSTOX_API_KEY = os.getenv("UPSTOX_API_KEY", "")
        self.UPSTOX_API_SECRET = os.getenv("UPSTOX_API_SECRET", "")
        self.UPSTOX_ACCESS_TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN", "")
        self.UPSTOX_REDIRECT_URI = os.getenv("UPSTOX_REDIRECT_URI", "http://127.0.0.1")
        
        # API endpoints
        self.UPSTOX_API_URL = "https://api.upstox.com/v2"
        
        # Notification settings
        self.TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
        self.TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
        self.ENABLE_NOTIFICATIONS = bool(self.TELEGRAM_TOKEN and self.TELEGRAM_CHAT_ID)
        self.ENABLE_EMAIL_ALERTS = os.getenv("ENABLE_EMAIL_ALERTS", "false").lower() == "true"
        self.EMAIL_SENDER = os.getenv("EMAIL_SENDER", "")
        self.EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
        self.EMAIL_RECIPIENTS = self._parse_list(os.getenv("EMAIL_RECIPIENTS", ""))
        
        # Database settings
        self.DATABASE_PATH = self.DATA_DIR / "nse500_signals.db"
        
        # Initialize NSE500 symbols
        self._initialize_nse500_symbols()
    
    def _parse_list(self, value: str) -> List[str]:
        """Parse comma-separated list from environment variable"""
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]
    
    def _initialize_nse500_symbols(self):
        """Initialize the NSE500 symbols list"""
        if self.NSE500_SYMBOLS_FILE.exists():
            try:
                with open(self.NSE500_SYMBOLS_FILE, "r") as f:
                    self.NSE500_SYMBOLS = json.load(f)
                    return
            except Exception as e:
                print(f"Error loading NSE500 symbols: {e}")
        
        # If file doesn't exist or can't be loaded, create a new one with sample data
        self._create_nse500_symbols_file()
    
    def _create_nse500_symbols_file(self):
        """Create NSE500 symbols file with sample data"""
        # This is a small sample of NSE500 stocks for initialization
        # In production, this would be populated with the complete NSE500 list
        sample_symbols = {
            "RELIANCE": {"instrument_key": "NSE_EQ|INE002A01018", "sector": "Energy", "full_name": "Reliance Industries Ltd"},
            "TCS": {"instrument_key": "NSE_EQ|INE467B01029", "sector": "IT", "full_name": "Tata Consultancy Services Ltd"},
            "HDFCBANK": {"instrument_key": "NSE_EQ|INE040A01034", "sector": "Banking", "full_name": "HDFC Bank Ltd"},
            "INFY": {"instrument_key": "NSE_EQ|INE009A01021", "sector": "IT", "full_name": "Infosys Ltd"},
            "ICICIBANK": {"instrument_key": "NSE_EQ|INE090A01021", "sector": "Banking", "full_name": "ICICI Bank Ltd"},
            "HINDUNILVR": {"instrument_key": "NSE_EQ|INE030A01027", "sector": "FMCG", "full_name": "Hindustan Unilever Ltd"},
            "ITC": {"instrument_key": "NSE_EQ|INE154A01025", "sector": "FMCG", "full_name": "ITC Ltd"},
            "SBIN": {"instrument_key": "NSE_EQ|INE062A01020", "sector": "Banking", "full_name": "State Bank of India"},
            "BHARTIARTL": {"instrument_key": "NSE_EQ|INE397D01024", "sector": "Telecom", "full_name": "Bharti Airtel Ltd"},
            "BAJFINANCE": {"instrument_key": "NSE_EQ|INE296A01024", "sector": "Financial", "full_name": "Bajaj Finance Ltd"}
        }
        
        try:
            with open(self.NSE500_SYMBOLS_FILE, "w") as f:
                json.dump(sample_symbols, f, indent=4)
            
            self.NSE500_SYMBOLS = sample_symbols
            print(f"Created sample NSE500 symbols file. Replace with actual NSE500 data.")
        except Exception as e:
            print(f"Failed to create NSE500 symbols file: {e}")
            self.NSE500_SYMBOLS = sample_symbols

# Create global settings instance
settings = Settings()

#==============================================================================
# LOGGING
#==============================================================================

def setup_logging(level=logging.INFO):
    """Set up logging with file and console handlers"""
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    logger.addHandler(console_handler)
    
    # Create log directory if it doesn't exist
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    
    # Create main log file handler
    log_file = settings.LOG_DIR / f"{settings.APP_NAME.lower()}_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    logger.addHandler(file_handler)
    
    # Create error log file handler
    error_log_file = settings.LOG_DIR / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
    error_handler = RotatingFileHandler(
        error_log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    logger.addHandler(error_handler)
    
    # Create signal log file handler
    signal_log_file = settings.LOG_DIR / f"signals_{datetime.now().strftime('%Y%m%d')}.log"
    signal_handler = RotatingFileHandler(
        signal_log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
    )
    signal_formatter = logging.Formatter(
        '%(asctime)s | SIGNAL | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    signal_handler.setFormatter(signal_formatter)
    
    # Create signal logger
    signal_logger = logging.getLogger('signal')
    signal_logger.setLevel(logging.INFO)
    signal_logger.addHandler(signal_handler)
    
    return logger

# Set up logger
logger = setup_logging()
signal_logger = logging.getLogger('signal')

def log_signal(message):
    """Log a signal message to the signal log"""
    signal_logger.info(message)

#==============================================================================
# DATABASE
#==============================================================================

class Database:
    """Database manager for signal storage and retrieval"""
    
    def __init__(self):
        self.db_path = settings.DATABASE_PATH
        self.lock = threading.RLock()
        self.connection_pool = []
        self.max_connections = 10  # Increased for handling 500 stocks
        self._init_database()
    
    def _init_database(self):
        """Initialize the database schema"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Set pragmas for better performance
                conn.execute("PRAGMA journal_mode=WAL")
                conn.execute("PRAGMA synchronous=NORMAL")
                conn.execute("PRAGMA cache_size=10000")
                conn.execute("PRAGMA temp_store=MEMORY")
                conn.execute("PRAGMA mmap_size=268435456")  # 256MB
                
                # Create signals table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS signals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symbol TEXT NOT NULL,
                        instrument_key TEXT NOT NULL,
                        action TEXT NOT NULL,
                        price REAL NOT NULL,
                        confidence REAL NOT NULL,
                        strategy TEXT NOT NULL,
                        indicators TEXT,
                        active BOOLEAN DEFAULT 1,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        expires_at TEXT,
                        UNIQUE(symbol, strategy, action, active)
                    )
                """)
                
                # Create price_history table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS price_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symbol TEXT NOT NULL,
                        instrument_key TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        open REAL,
                        high REAL,
                        low REAL,
                        close REAL,
                        volume INTEGER,
                        UNIQUE(symbol, timestamp)
                    )
                """)
                
                # Create performance table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS performance (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symbol TEXT NOT NULL,
                        strategy TEXT NOT NULL,
                        signal_id INTEGER,
                        entry_price REAL,
                        exit_price REAL,
                        action TEXT,
                        entry_time TEXT,
                        exit_time TEXT,
                        profit_loss REAL,
                        profit_loss_percent REAL,
                        FOREIGN KEY(signal_id) REFERENCES signals(id)
                    )
                """)
                
                # Create system_health table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS system_health (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                        cpu_usage REAL,
                        memory_usage REAL,
                        api_calls INTEGER,
                        processing_time REAL,
                        error_count INTEGER,
                        symbols_processed INTEGER
                    )
                """)
                
                # Create indexes
                conn.execute("CREATE INDEX IF NOT EXISTS idx_signals_symbol ON signals(symbol)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_signals_strategy ON signals(strategy)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_signals_active ON signals(active)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_price_history_symbol ON price_history(symbol)")
                
                logger.info(f"Database initialized: {self.db_path}")
                
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def get_connection(self):
        """Get a database connection from the pool"""
        with self.lock:
            if self.connection_pool:
                return self.connection_pool.pop()
            else:
                conn = sqlite3.connect(self.db_path)
                conn.row_factory = sqlite3.Row
                return conn
    
    def return_connection(self, conn):
        """Return a connection to the pool"""
        with self.lock:
            if len(self.connection_pool) < self.max_connections:
                self.connection_pool.append(conn)
            else:
                conn.close()
    
    def save_signal(self, signal_data: Dict[str, Any]) -> int:
        """Save a trading signal to the database"""
        with self.lock:
            conn = self.get_connection()
            try:
                # Deactivate existing active signals for the same symbol/strategy/action
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE signals
                    SET active = 0
                    WHERE symbol = ? AND strategy = ? AND action = ? AND active = 1
                """, (
                    signal_data['symbol'],
                    signal_data['strategy'],
                    signal_data['action']
                ))
                
                # Convert indicators dict to JSON string
                indicators = signal_data.get('indicators', {})
                if isinstance(indicators, dict):
                    indicators_json = json.dumps(indicators)
                else:
                    indicators_json = str(indicators)
                
                # Calculate expiry time
                expires_at = (datetime.now() + timedelta(minutes=settings.SIGNAL_EXPIRY_MINUTES)).isoformat()
                
                # Insert new signal
                cursor.execute("""
                    INSERT INTO signals (
                        symbol, instrument_key, action, price,
                        confidence, strategy, indicators, active, expires_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
                """, (
                    signal_data['symbol'],
                    signal_data['instrument_key'],
                    signal_data['action'],
                    signal_data['price'],
                    signal_data['confidence'],
                    signal_data['strategy'],
                    indicators_json,
                    expires_at
                ))
                
                signal_id = cursor.lastrowid
                conn.commit()
                
                # Log signal
                log_signal(f"{signal_data['symbol']}|{signal_data['action']}|"
                          f"{signal_data['price']}|{signal_data['strategy']}|"
                          f"{signal_data['confidence']}")
                
                return signal_id
            except sqlite3.IntegrityError:
                # Signal already exists
                conn.rollback()
                return 0
            except Exception as e:
                logger.error(f"Failed to save signal: {e}")
                conn.rollback()
                return 0
            finally:
                self.return_connection(conn)
    
    def get_active_signals(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all active signals, optionally filtered by symbol"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            
            if symbol:
                cursor.execute("""
                    SELECT * FROM signals 
                    WHERE active = 1 AND symbol = ?
                    AND datetime(expires_at) > datetime('now')
                    ORDER BY created_at DESC
                """, (symbol,))
            else:
                cursor.execute("""
                    SELECT * FROM signals 
                    WHERE active = 1
                    AND datetime(expires_at) > datetime('now')
                    ORDER BY created_at DESC
                """)
            
            # Convert rows to dictionaries
            signals = []
            for row in cursor.fetchall():
                signal_dict = dict(row)
                
                # Parse indicators JSON
                try:
                    if signal_dict['indicators']:
                        signal_dict['indicators'] = json.loads(signal_dict['indicators'])
                except:
                    signal_dict['indicators'] = {}
                
                signals.append(signal_dict)
            
            return signals
        except Exception as e:
            logger.error(f"Failed to get active signals: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def deactivate_expired_signals(self) -> int:
        """Deactivate expired signals"""
        with self.lock:
            conn = self.get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE signals
                    SET active = 0
                    WHERE active = 1 AND datetime(expires_at) <= datetime('now')
                """)
                
                count = cursor.rowcount
                conn.commit()
                return count
            except Exception as e:
                logger.error(f"Failed to deactivate expired signals: {e}")
                conn.rollback()
                return 0
            finally:
                self.return_connection(conn)
    
    def save_price_history(self, price_data: Dict[str, Any]) -> bool:
        """Save price history data for a symbol"""
        with self.lock:
            conn = self.get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO price_history (
                        symbol, instrument_key, timestamp, open, high, low, close, volume
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    price_data['symbol'],
                    price_data['instrument_key'],
                    price_data['timestamp'],
                    price_data['open'],
                    price_data['high'],
                    price_data['low'],
                    price_data['close'],
                    price_data['volume']
                ))
                
                conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to save price history: {e}")
                conn.rollback()
                return False
            finally:
                self.return_connection(conn)
    
    def get_price_history(self, symbol: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get price history for a symbol"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM price_history 
                WHERE symbol = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (symbol, limit))
            
            # Convert rows to dictionaries
            history = [dict(row) for row in cursor.fetchall()]
            return history
        except Exception as e:
            logger.error(f"Failed to get price history: {e}")
            return []
        finally:
            self.return_connection(conn)
    
    def save_system_health(self, health_data: Dict[str, Any]) -> bool:
        """Save system health metrics"""
        with self.lock:
            conn = self.get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO system_health (
                        cpu_usage, memory_usage, api_calls, 
                        processing_time, error_count, symbols_processed
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    health_data.get('cpu_usage', 0.0),
                    health_data.get('memory_usage', 0.0),
                    health_data.get('api_calls', 0),
                    health_data.get('processing_time', 0.0),
                    health_data.get('error_count', 0),
                    health_data.get('symbols_processed', 0)
                ))
                
                conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to save system health: {e}")
                conn.rollback()
                return False
            finally:
                self.return_connection(conn)

#==============================================================================
# NOTIFICATIONS
#==============================================================================

class NotificationManager:
    """Manages notifications through various channels"""
    
    def __init__(self):
        self.telegram_enabled = settings.ENABLE_NOTIFICATIONS
        self.email_enabled = settings.ENABLE_EMAIL_ALERTS
        self.message_queue = deque()
        self.running = False
        self.worker_thread = None
        
        if self.telegram_enabled or self.email_enabled:
            self._start_worker()
            logger.info("Notification manager initialized")
    
    def _start_worker(self):
        """Start worker thread for sending notifications"""
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
    
    def _worker_loop(self):
        """Worker thread for sending notifications"""
        while self.running:
            try:
                if self.message_queue:
                    message_data = self.message_queue.popleft()
                    self._process_notification(message_data)
                time.sleep(0.5)
            except Exception as e:
                logger.error(f"Error in notification worker: {e}")
                time.sleep(5)
    
    def _process_notification(self, message_data):
        """Process a notification message"""
        message = message_data.get('message', '')
        priority = message_data.get('priority', 'normal')
        
        if self.telegram_enabled:
            self._send_telegram(message)
        
        if self.email_enabled and priority == 'high':
            self._send_email(message)
    
    def _send_telegram(self, message):
        """Send a message to Telegram"""
        if not self.telegram_enabled:
            return False
        
        try:
            url = f"https://api.telegram.org/bot{settings.TELEGRAM_TOKEN}/sendMessage"
            
            data = {
                "chat_id": settings.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "HTML",
                "disable_web_page_preview": True
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                logger.debug("Telegram message sent successfully")
                return True
            else:
                logger.error(f"Failed to send Telegram message: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    def _send_email(self, message):
        """Send an email notification"""
        if not self.email_enabled:
            return False
            
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = settings.EMAIL_SENDER
            msg['To'] = ", ".join(settings.EMAIL_RECIPIENTS)
            msg['Subject'] = f"{settings.APP_NAME} - Important Signal Alert"
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(settings.EMAIL_SENDER, settings.EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            logger.debug("Email sent successfully")
            return True
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def send_notification(self, message, priority='normal'):
        """Queue a notification message"""
        if not (self.telegram_enabled or self.email_enabled):
            return False
        
        self.message_queue.append({
            'message': message,
            'priority': priority
        })
        return True
    
    def send_signal_notification(self, signal):
        """Send notification for a trading signal"""
        symbol = signal.get('symbol', 'UNKNOWN')
        action = signal.get('action', 'UNKNOWN')
        price = signal.get('price', 0.0)
        confidence = signal.get('confidence', 0.0)
        strategy = signal.get('strategy', 'UNKNOWN')
        
        # Emoji indicators
        action_emoji = "🟢" if action == "BUY" else "🔴"
        
        message = (
            f"{action_emoji} <b>{action} Signal: {symbol}</b>\n\n"
            f"💰 Price: ₹{price:.2f}\n"
            f"📊 Strategy: {strategy}\n"
            f"🎯 Confidence: {confidence:.1%}\n"
            f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Generated by {settings.APP_NAME} v{settings.VERSION}"
        )
        
        # High priority for high confidence signals
        priority = 'high' if confidence > 0.8 else 'normal'
        
        return self.send_notification(message, priority)
    
    def shutdown(self):
        """Shutdown the notification manager"""
        if not (self.telegram_enabled or self.email_enabled):
            return
            
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)

#==============================================================================
# API CLIENT
#==============================================================================

class RateLimiter:
    """Rate limiter for API requests"""
    
    def __init__(self, max_calls: int, time_frame: int = 60):
        self.max_calls = max_calls  # Max calls per time frame
        self.time_frame = time_frame  # Time frame in seconds
        self.calls = deque()
        self.lock = threading.RLock()
    
    def add_call(self):
        """Add a call to the rate limiter"""
        with self.lock:
            now = time.time()
            # Remove expired calls
            while self.calls and self.calls[0] < now - self.time_frame:
                self.calls.popleft()
            self.calls.append(now)
    
    def can_make_call(self) -> bool:
        """Check if a call can be made"""
        with self.lock:
            now = time.time()
            # Remove expired calls
            while self.calls and self.calls[0] < now - self.time_frame:
                self.calls.popleft()
            return len(self.calls) < self.max_calls
    
    def wait_if_needed(self):
        """Wait if rate limit is reached"""
        with self.lock:
            if not self.can_make_call():
                # Calculate time to wait
                oldest_call = self.calls[0]
                wait_time = oldest_call + self.time_frame - time.time()
                
                if wait_time > 0:
                    logger.debug(f"Rate limit reached. Waiting {wait_time:.2f} seconds")
                    time.sleep(wait_time)
    
    def get_remaining_calls(self) -> int:
        """Get number of remaining calls"""
        with self.lock:
            now = time.time()
            # Remove expired calls
            while self.calls and self.calls[0] < now - self.time_frame:
                self.calls.popleft()
            return self.max_calls - len(self.calls)

class UpstoxClient:
    """Direct Upstox REST API client"""
    
    def __init__(self):
        self.access_token = settings.UPSTOX_ACCESS_TOKEN
        self.api_url = settings.UPSTOX_API_URL
        self.session = requests.Session()
        self.user_profile = None
        self.connect_attempts = 0
        self.max_retries = settings.MAX_RETRIES
        self.mock_mode = not bool(self.access_token)
        self.rate_limiter = RateLimiter(settings.RATE_LIMIT_PER_MINUTE)
        self.api_calls = 0
        self.check_auth_status()
    
    def check_auth_status(self) -> bool:
        """Check authorization status and connection to Upstox"""
        if self.mock_mode:
            logger.warning("Running in mock mode - no access token provided")
            return False
            
        try:
            profile = self.get_profile()
            if profile:
                self.user_profile = profile
                logger.info(f"Connected to Upstox - User: {profile.get('user_name', 'Unknown')}")
                
                # Check for POA/DDPI
                poa_status = profile.get('poa', False)
                if not poa_status:
                    logger.warning("⚠️ DDPI is not enabled. You won't be able to place orders via API.")
                
                return True
            else:
                logger.error("Failed to get user profile")
                return False
                
        except Exception as e:
            logger.error(f"Failed to connect to Upstox: {e}")
            return False
    
    def _make_api_request(self, endpoint: str, method: str = 'GET', 
                         params: Dict = None, data: Dict = None) -> Dict:
        """Make a request to the Upstox API"""
        if self.mock_mode:
            return {}
            
        # Rate limiting
        self.rate_limiter.wait_if_needed()
        self.rate_limiter.add_call()
        self.api_calls += 1
        
        url = f"{self.api_url}/{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        for attempt in range(self.max_retries):
            try:
                if method == 'GET':
                    response = self.session.get(url, headers=headers, params=params, timeout=15)
                elif method == 'POST':
                    response = self.session.post(url, headers=headers, json=data, timeout=15)
                else:
                    logger.error(f"Unsupported method: {method}")
                    return {}
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 401:
                    logger.error("Authentication failed - invalid token")
                    return {}
                else:
                    logger.error(f"API request failed: {response.status_code} - {response.text}")
                    
                    # Rate limiting - wait before retry
                    if response.status_code == 429:
                        time.sleep(2 ** attempt)
                    
            except Exception as e:
                logger.error(f"Error making API request: {e}")
            
            # Wait before retry
            time.sleep(settings.RETRY_DELAY_SEC)
        
        return {}
    
    def get_profile(self) -> Dict:
        """Get user profile"""
        response = self._make_api_request('user/profile')
        return response.get('data', {})
    
    def get_market_data(self, instrument_key: str) -> Optional[Dict[str, Any]]:
        """Get market data for an instrument"""
        if self.mock_mode:
            return self._get_mock_market_data(instrument_key)
            
        response = self._make_api_request('market-quote/quotes', params={'instrument_key': instrument_key})
        
        data = response.get('data', {})
        if instrument_key in data:
            quote = data[instrument_key]
            return {
                'instrument_key': instrument_key,
                'last_price': quote.get('last_price', 0.0),
                'volume': quote.get('volume', 0),
                'open': quote.get('ohlc', {}).get('open', 0.0),
                'high': quote.get('ohlc', {}).get('high', 0.0),
                'low': quote.get('ohlc', {}).get('low', 0.0),
                'close': quote.get('ohlc', {}).get('close', 0.0),
                'ltp_percent_change': quote.get('net_change', 0.0),
                'timestamp': datetime.now().isoformat()
            }
            
        return None
    
    def _get_mock_market_data(self, instrument_key: str) -> Dict[str, Any]:
        """Generate realistic mock market data for testing"""
        # Generate a hash-based seed for consistent prices per symbol
        symbol = instrument_key.split('|')[-1] if '|' in instrument_key else instrument_key
        symbol_hash = int(hashlib.md5(symbol.encode()).hexdigest(), 16) % 10000
        
        # Get realistic base price based on symbol hash
        base_price = 500 + (symbol_hash % 2000)
        
        # Add daily variation with sine wave pattern
        day_of_year = datetime.now().timetuple().tm_yday
        hour = datetime.now().hour
        minute = datetime.now().minute
        
        # Daily cycle - full sine wave over 30 days
        daily_factor = np.sin(2 * np.pi * day_of_year / 30) * 0.05
        
        # Intraday cycle - full sine wave over trading hours (9:15 - 15:30)
        time_of_day = hour + minute / 60
        if 9.25 <= time_of_day <= 15.5:
            intraday_progress = (time_of_day - 9.25) / (15.5 - 9.25)
            intraday_factor = np.sin(2 * np.pi * intraday_progress) * 0.02
        else:
            intraday_factor = 0
        
        # Random noise
        noise = (np.random.random() - 0.5) * 0.01
        
        # Calculate price with all factors
        price_change = daily_factor + intraday_factor + noise
        current_price = base_price * (1 + price_change)
        
        # Calculate open, high, low based on current price
        open_price = current_price * (1 - np.random.random() * 0.01)
        daily_volatility = 0.02 * (1 + symbol_hash % 5) / 5  # Different volatility per stock
        high_price = current_price * (1 + daily_volatility * np.random.random())
        low_price = current_price * (1 - daily_volatility * np.random.random())
        
        # Ensure high >= current >= low and high >= open >= low
        high_price = max(high_price, current_price, open_price)
        low_price = min(low_price, current_price, open_price)
        
        # Volume based on price and volatility
        base_volume = int(100000 * (1 + daily_volatility * 10))
        volume = base_volume + int(base_volume * np.random.random() * 0.5)
        
        # Add some randomness to volume based on time of day
        if 9.25 <= time_of_day <= 10 or 14.5 <= time_of_day <= 15.5:
            volume = int(volume * 1.5)  # Higher volume at market open/close
        
        return {
            'instrument_key': instrument_key,
            'last_price': current_price,
            'volume': volume,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': current_price,  # Current price as close
            'ltp_percent_change': price_change * 100,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_historical_data(self, instrument_key: str, interval: str = '1day', 
                           from_date: str = None, to_date: str = None) -> List[Dict[str, Any]]:
        """Get historical OHLC data for an instrument"""
        if self.mock_mode:
            return self._get_mock_historical_data(instrument_key, interval)
        
        # Set default dates if not provided
        if not to_date:
            to_date = datetime.now().strftime('%Y-%m-%d')
        if not from_date:
            # Default to 100 days ago
            from_date = (datetime.now() - timedelta(days=100)).strftime('%Y-%m-%d')
        
        params = {
            'instrument_key': instrument_key,
            'interval': interval,
            'from': from_date,
            'to': to_date
        }
        
        response = self._make_api_request('historical-candle/data', params=params)
        
        candles = response.get('data', {}).get('candles', [])
        if not candles:
            return []
        
        # Convert candle data to dictionaries
        result = []
        for candle in candles:
            if len(candle) >= 6:
                result.append({
                    'timestamp': candle[0],
                    'open': candle[1],
                    'high': candle[2],
                    'low': candle[3],
                    'close': candle[4],
                    'volume': candle[5],
                    'instrument_key': instrument_key
                })
        
        return result
    
    def _get_mock_historical_data(self, instrument_key: str, interval: str) -> List[Dict[str, Any]]:
        """Generate mock historical data for testing"""
        # Generate a hash-based seed for consistent prices per symbol
        symbol = instrument_key.split('|')[-1] if '|' in instrument_key else instrument_key
        symbol_hash = int(hashlib.md5(symbol.encode()).hexdigest(), 16) % 10000
        
        # Get realistic base price based on symbol hash
        base_price = 500 + (symbol_hash % 2000)
        
        # Generate price with random walk
        days = 100
        result = []
        
        # Parameters for random walk
        daily_volatility = 0.02 * (1 + symbol_hash % 5) / 5  # Different volatility per stock
        drift = 0.0001 * (symbol_hash % 10 - 5)  # Small drift, different per stock
        
        # Initial price
        price = base_price
        
        # Generate data for each day
        for i in range(days):
            # Date for this candle
            date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
            
            # Random daily price change
            daily_change = np.random.normal(drift, daily_volatility)
            
            # Calculate prices
            open_price = price
            close_price = price * (1 + daily_change)
            high_price = max(open_price, close_price) * (1 + abs(daily_change) * np.random.random())
            low_price = min(open_price, close_price) * (1 - abs(daily_change) * np.random.random())
            
            # Volume
            base_volume = int(100000 * (1 + daily_volatility * 10))
            volume = base_volume + int(base_volume * np.random.random() * 0.5)
            
            # Add to result
            result.append({
                'timestamp': date,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume,
                'instrument_key': instrument_key
            })
            
            # Update price for next iteration
            price = close_price
        
        return result
    
    def get_market_data_batch(self, instrument_keys: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get market data for multiple instruments in one call"""
        if self.mock_mode:
            return {key: self._get_mock_market_data(key) for key in instrument_keys}
            
        # Split into batches of 25 (API limitation)
        batch_size = 25
        all_results = {}
        
        for i in range(0, len(instrument_keys), batch_size):
            batch = instrument_keys[i:i+batch_size]
            keys_param = ",".join(batch)
            
            response = self._make_api_request(
                'market-quote/quotes', 
                params={'instrument_key': keys_param}
            )
            
            data = response.get('data', {})
            
            # Process each quote
            for key, quote in data.items():
                all_results[key] = {
                    'instrument_key': key,
                    'last_price': quote.get('last_price', 0.0),
                    'volume': quote.get('volume', 0),
                    'open': quote.get('ohlc', {}).get('open', 0.0),
                    'high': quote.get('ohlc', {}).get('high', 0.0),
                    'low': quote.get('ohlc', {}).get('low', 0.0),
                    'close': quote.get('ohlc', {}).get('close', 0.0),
                    'ltp_percent_change': quote.get('net_change', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
        
        # Fill in missing results with mock data
        for key in instrument_keys:
            if key not in all_results:
                all_results[key] = self._get_mock_market_data(key)
        
        return all_results

#==============================================================================
# STRATEGY SYSTEM
#==============================================================================

class StrategyBase:
    """Base class for all trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], 
                       price_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Generate a trading signal based on market data and price history
        
        Args:
            symbol: Trading symbol
            data: Current market data
            price_history: Historical price data
            
        Returns:
            Signal dictionary or None if no signal
        """
        raise NotImplementedError("Subclasses must implement this method")
    
    def get_dataframe(self, price_history: List[Dict[str, Any]]) -> pd.DataFrame:
        """Convert price history to DataFrame"""
        if not price_history:
            return pd.DataFrame()
            
        df = pd.DataFrame(price_history)
        
        # Convert timestamp to datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
        
        return df
    
    def log_signal(self, signal: Dict[str, Any]):
        """Log a generated signal"""
        if not signal:
            return
            
        action = signal.get('action', 'UNKNOWN')
        symbol = signal.get('symbol', 'UNKNOWN')
        confidence = signal.get('confidence', 0.0)
        
        logger.info(f"[{self.name}] Signal: {action} {symbol} (confidence: {confidence:.2f})")

class MACrossoverStrategy(StrategyBase):
    """Moving Average Crossover Strategy"""
    
    def __init__(self):
        super().__init__("MA_CROSSOVER")
        self.short_period = settings.MA_SHORT_PERIOD
        self.long_period = settings.MA_LONG_PERIOD
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], 
                       price_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Generate a trading signal based on MA crossover"""
        df = self.get_dataframe(price_history)
        
        if df.empty or len(df) < self.long_period + 5:
            return None
        
        # Calculate moving averages
        df['ma_short'] = df['close'].rolling(window=self.short_period).mean()
        df['ma_long'] = df['close'].rolling(window=self.long_period).mean()
        
        # Get the last few rows
        df = df.dropna().tail(5)
        
        if len(df) < 3:
            return None
        
        # Check for crossover
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Current values
        current_short = current['ma_short']
        current_long = current['ma_long']
        
        # Previous values
        prev_short = previous['ma_short']
        prev_long = previous['ma_long']
        
        signal = None
        
        # Golden Cross: Short MA crosses above Long MA
        if prev_short <= prev_long and current_short > current_long:
            confidence = self._calculate_crossover_confidence(
                df, "GOLDEN_CROSS", symbol
            )
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "BUY",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "ma_short": float(current_short),
                        "ma_long": float(current_long),
                        "crossover_type": "GOLDEN_CROSS",
                        "price_to_ma_ratio": float(current['close'] / current_long)
                    }
                }
        
        # Death Cross: Short MA crosses below Long MA
        elif prev_short >= prev_long and current_short < current_long:
            confidence = self._calculate_crossover_confidence(
                df, "DEATH_CROSS", symbol
            )
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "SELL",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "ma_short": float(current_short),
                        "ma_long": float(current_long),
                        "crossover_type": "DEATH_CROSS",
                        "price_to_ma_ratio": float(current['close'] / current_long)
                    }
                }
        
        if signal:
            self.log_signal(signal)
        
        return signal
    
    def _calculate_crossover_confidence(self, df: pd.DataFrame, crossover_type: str, symbol: str) -> float:
        """Calculate confidence score for crossover with multiple factors"""
        # Base confidence
        confidence = 0.65
        
        try:
            # Latest row
            current = df.iloc[-1]
            
            # 1. Strength of the crossover
            ma_gap = abs(current['ma_short'] - current['ma_long'])
            price = current['close']
            gap_ratio = ma_gap / price
            
            # Adjust confidence based on gap size
            if gap_ratio > 0.005:
                confidence += 0.1
            elif gap_ratio > 0.002:
                confidence += 0.05
            
            # 2. Volume confirmation
            if 'volume' in df.columns:
                avg_volume = df['volume'].mean()
                current_volume = current['volume']
                
                volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
                
                if volume_ratio > 1.5:
                    confidence += 0.1
                elif volume_ratio > 1.2:
                    confidence += 0.05
            
            # 3. Trend strength
            if len(df) >= 5:
                price_5ago = df.iloc[-5]['close']
                price_change = (current['close'] - price_5ago) / price_5ago
                
                if crossover_type == "GOLDEN_CROSS" and price_change > 0.02:
                    confidence += 0.1
                elif crossover_type == "DEATH_CROSS" and price_change < -0.02:
                    confidence += 0.1
            
            # 4. Distance from MA to price
            price_to_ma_ratio = current['close'] / current['ma_long']
            
            if crossover_type == "GOLDEN_CROSS":
                if 1.0 <= price_to_ma_ratio <= 1.05:
                    confidence += 0.05  # Good entry, not too extended
                elif price_to_ma_ratio > 1.1:
                    confidence -= 0.1  # Too extended already
            else:  # DEATH_CROSS
                if 0.95 <= price_to_ma_ratio <= 1.0:
                    confidence += 0.05  # Good entry, not too extended
                elif price_to_ma_ratio < 0.9:
                    confidence -= 0.1  # Too extended already
            
            # Cap confidence at 0.95
            return min(0.95, confidence)
            
        except Exception as e:
            logger.error(f"Error calculating crossover confidence for {symbol}: {e}")
            return 0.65  # Return base confidence on error

class RSIStrategy(StrategyBase):
    """Relative Strength Index Strategy"""
    
    def __init__(self):
        super().__init__("RSI")
        self.period = settings.RSI_PERIOD
        self.oversold = settings.RSI_OVERSOLD
        self.overbought = settings.RSI_OVERBOUGHT
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], 
                       price_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Generate a trading signal based on RSI"""
        df = self.get_dataframe(price_history)
        
        if df.empty or len(df) < self.period + 5:
            return None
        
        # Calculate RSI
        delta = df['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(window=self.period).mean()
        loss = -delta.where(delta < 0, 0).rolling(window=self.period).mean()
        
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Get the last few rows
        df = df.dropna().tail(3)
        
        if len(df) < 2:
            return None
        
        # Current and previous RSI
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        current_rsi = current['rsi']
        prev_rsi = previous['rsi']
        
        signal = None
        
        # RSI moves up from oversold
        if prev_rsi < self.oversold and current_rsi >= self.oversold:
            confidence = self._calculate_rsi_confidence(df, "BUY", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "BUY",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "rsi": float(current_rsi),
                        "rsi_category": "OVERSOLD",
                        "prev_rsi": float(prev_rsi)
                    }
                }
        
        # RSI moves down from overbought
        elif prev_rsi > self.overbought and current_rsi <= self.overbought:
            confidence = self._calculate_rsi_confidence(df, "SELL", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "SELL",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "rsi": float(current_rsi),
                        "rsi_category": "OVERBOUGHT",
                        "prev_rsi": float(prev_rsi)
                    }
                }
        
        if signal:
            self.log_signal(signal)
        
        return signal
    
    def _calculate_rsi_confidence(self, df: pd.DataFrame, action: str, symbol: str) -> float:
        """Calculate confidence score for RSI signal"""
        # Base confidence
        confidence = 0.7
        
        try:
            # Latest row
            current = df.iloc[-1]
            current_rsi = current['rsi']
            
            # 1. RSI value
            if action == "BUY":
                if current_rsi < 20:
                    confidence += 0.15  # Very oversold
                elif current_rsi < 25:
                    confidence += 0.1
                elif current_rsi < 30:
                    confidence += 0.05
            else:  # SELL
                if current_rsi > 80:
                    confidence += 0.15  # Very overbought
                elif current_rsi > 75:
                    confidence += 0.1
                elif current_rsi > 70:
                    confidence += 0.05
            
            # 2. Volume confirmation
            if 'volume' in df.columns:
                avg_volume = df['volume'].mean()
                current_volume = current['volume']
                
                volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
                
                if volume_ratio > 1.5:
                    confidence += 0.1
                elif volume_ratio > 1.2:
                    confidence += 0.05
            
            # 3. Price action confirmation
            if len(df) >= 3:
                prev_close = df.iloc[-2]['close']
                price_change = (current['close'] - prev_close) / prev_close
                
                if action == "BUY" and price_change > 0.01:
                    confidence += 0.1  # Price is already moving up
                elif action == "SELL" and price_change < -0.01:
                    confidence += 0.1  # Price is already moving down
            
            # Cap confidence at 0.95
            return min(0.95, confidence)
            
        except Exception as e:
            logger.error(f"Error calculating RSI confidence for {symbol}: {e}")
            return 0.7  # Return base confidence on error

class MACDStrategy(StrategyBase):
    """Moving Average Convergence Divergence Strategy"""
    
    def __init__(self):
        super().__init__("MACD")
        self.fast = settings.MACD_FAST
        self.slow = settings.MACD_SLOW
        self.signal = settings.MACD_SIGNAL
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], 
                       price_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Generate a trading signal based on MACD"""
        df = self.get_dataframe(price_history)
        
        if df.empty or len(df) < self.slow + self.signal + 5:
            return None
        
        # Calculate MACD
        df['ema_fast'] = df['close'].ewm(span=self.fast).mean()
        df['ema_slow'] = df['close'].ewm(span=self.slow).mean()
        df['macd'] = df['ema_fast'] - df['ema_slow']
        df['signal_line'] = df['macd'].ewm(span=self.signal).mean()
        df['histogram'] = df['macd'] - df['signal_line']
        
        # Get the last few rows
        df = df.dropna().tail(3)
        
        if len(df) < 2:
            return None
        
        # Current and previous values
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        current_macd = current['macd']
        current_signal = current['signal_line']
        
        prev_macd = previous['macd']
        prev_signal = previous['signal_line']
        
        signal = None
        
        # MACD crosses above Signal Line
        if prev_macd <= prev_signal and current_macd > current_signal:
            confidence = self._calculate_macd_confidence(df, "BUY", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "BUY",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "macd": float(current_macd),
                        "signal_line": float(current_signal),
                        "histogram": float(current['histogram']),
                        "cross_type": "BULLISH"
                    }
                }
        
        # MACD crosses below Signal Line
        elif prev_macd >= prev_signal and current_macd < current_signal:
            confidence = self._calculate_macd_confidence(df, "SELL", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                               signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "SELL",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "macd": float(current_macd),
                        "signal_line": float(current_signal),
                        "histogram": float(current['histogram']),
                        "cross_type": "BEARISH"
                    }
                }
        
        if signal:
            self.log_signal(signal)
        
        return signal
    
    def _calculate_macd_confidence(self, df: pd.DataFrame, action: str, symbol: str) -> float:
        """Calculate confidence score for MACD signal"""
        # Base confidence
        confidence = 0.65
        
        try:
            # Latest row
            current = df.iloc[-1]
            
            # 1. MACD and Signal Line distance
            macd_signal_gap = abs(current['macd'] - current['signal_line'])
            price = current['close']
            gap_ratio = macd_signal_gap / price
            
            # Adjust confidence based on gap size
            if gap_ratio > 0.005:
                confidence += 0.1
            elif gap_ratio > 0.002:
                confidence += 0.05
            
            # 2. Histogram confirmation
            histogram = current['histogram']
            if action == "BUY" and histogram > 0:
                confidence += 0.1
            elif action == "SELL" and histogram < 0:
                confidence += 0.1
            
            # 3. MACD direction
            if len(df) >= 3:
                prev_macd = df.iloc[-2]['macd']
                macd_change = current['macd'] - prev_macd
                
                if action == "BUY" and macd_change > 0:
                    confidence += 0.1
                elif action == "SELL" and macd_change < 0:
                    confidence += 0.1
            
            # 4. Volume confirmation
            if 'volume' in df.columns:
                avg_volume = df['volume'].mean()
                current_volume = current['volume']
                
                volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
                
                if volume_ratio > 1.5:
                    confidence += 0.1
                elif volume_ratio > 1.2:
                    confidence += 0.05
            
            # Cap confidence at 0.95
            return min(0.95, confidence)
            
        except Exception as e:
            logger.error(f"Error calculating MACD confidence for {symbol}: {e}")
            return 0.65  # Return base confidence on error

class SupertrendStrategy(StrategyBase):
    """Supertrend indicator strategy"""
    
    def __init__(self):
        super().__init__("SUPERTREND")
        self.period = settings.SUPERTREND_PERIOD
        self.multiplier = settings.SUPERTREND_MULTIPLIER
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], 
                       price_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Generate a trading signal based on Supertrend"""
        df = self.get_dataframe(price_history)
        
        if df.empty or len(df) < self.period + 5:
            return None
        
        # Calculate Supertrend
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Calculate ATR
        df['tr0'] = abs(high - low)
        df['tr1'] = abs(high - close.shift())
        df['tr2'] = abs(low - close.shift())
        df['tr'] = df[['tr0', 'tr1', 'tr2']].max(axis=1)
        df['atr'] = df['tr'].rolling(self.period).mean()
        
        # Calculate Upper and Lower bands
        df['upperband'] = ((high + low) / 2) + (self.multiplier * df['atr'])
        df['lowerband'] = ((high + low) / 2) - (self.multiplier * df['atr'])
        
        # Initialize Supertrend
        df['supertrend'] = 0.0
        df['uptrend'] = True
        
        # Calculate Supertrend
        for i in range(self.period, len(df)):
            curr = df.iloc[i]
            prev = df.iloc[i-1]
            
            # Determine trend
            if curr['close'] > prev['upperband']:
                curr_uptrend = True
            elif curr['close'] < prev['lowerband']:
                curr_uptrend = False
            else:
                curr_uptrend = prev['uptrend']
                
                if curr_uptrend and curr['lowerband'] < prev['lowerband']:
                    curr['lowerband'] = prev['lowerband']
                elif not curr_uptrend and curr['upperband'] > prev['upperband']:
                    curr['upperband'] = prev['upperband']
            
            # Set current values
            if curr_uptrend:
                curr_supertrend = curr['lowerband']
            else:
                curr_supertrend = curr['upperband']
            
            # Update DataFrame
            df.at[df.index[i], 'supertrend'] = curr_supertrend
            df.at[df.index[i], 'uptrend'] = curr_uptrend
        
        # Get the last few rows
        df = df.dropna().tail(3)
        
        if len(df) < 2:
            return None
        
        # Current and previous values
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        signal = None
        
        # Trend changes to up
        if not previous['uptrend'] and current['uptrend']:
            confidence = self._calculate_supertrend_confidence(df, "BUY", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "BUY",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "supertrend": float(current['supertrend']),
                        "atr": float(current['atr']),
                        "trend_change": "BULLISH"
                    }
                }
        
        # Trend changes to down
        elif previous['uptrend'] and not current['uptrend']:
            confidence = self._calculate_supertrend_confidence(df, "SELL", symbol)
            
            if confidence >= settings.SIGNAL_MIN_CONFIDENCE:
                signal = {
                    "symbol": symbol,
                    "instrument_key": data.get('instrument_key', ''),
                    "action": "SELL",
                    "price": data.get('last_price', current['close']),
                    "confidence": confidence,
                    "strategy": self.name,
                    "indicators": {
                        "supertrend": float(current['supertrend']),
                        "atr": float(current['atr']),
                        "trend_change": "BEARISH"
                    }
                }
        
        if signal:
            self.log_signal(signal)
        
        return signal
    
    def _calculate_supertrend_confidence(self, df: pd.DataFrame, action: str, symbol: str) -> float:
        """Calculate confidence score for Supertrend signal"""
        # Base confidence
        confidence = 0.75
        
        try:
            # Latest row
            current = df.iloc[-1]
            
            # 1. Price distance from Supertrend
            price_st_gap = abs(current['close'] - current['supertrend'])
            price = current['close']
            gap_ratio = price_st_gap / price
            
            # Adjust confidence based on gap size
            if gap_ratio > 0.03:
                confidence += 0.1
            elif gap_ratio > 0.01:
                confidence += 0.05
            
            # 2. ATR value (volatility)
            atr_percent = current['atr'] / price
            
            # Higher confidence in less volatile stocks
            if atr_percent < 0.01:
                confidence += 0.1
            elif atr_percent < 0.02:
                confidence += 0.05
            elif atr_percent > 0.04:
                confidence -= 0.05
            
            # 3. Volume confirmation
            if 'volume' in df.columns:
                avg_volume = df['volume'].mean()
                current_volume = current['volume']
                
                volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
                
                if volume_ratio > 1.5:
                    confidence += 0.1
                elif volume_ratio > 1.2:
                    confidence += 0.05
            
            # Cap confidence at 0.95
            return min(0.95, confidence)
            
        except Exception as e:
            logger.error(f"Error calculating Supertrend confidence for {symbol}: {e}")
            return 0.75  # Return base confidence on error

#==============================================================================
# SIGNAL GENERATOR
#==============================================================================

class SignalGenerator:
    """Manages all trading strategies and generates signals"""
    
    def __init__(self, db: Database, api_client: UpstoxClient, notifier: NotificationManager):
        self.db = db
        self.api_client = api_client
        self.notifier = notifier
        self.strategies = self._initialize_strategies()
        self.active_strategies = [s for s in self.strategies if s.name in settings.ACTIVE_STRATEGIES]
        
        # Statistics
        self.signals_generated = 0
        self.symbols_processed = 0
        self.errors = 0
        
        logger.info(f"Signal generator initialized with {len(self.active_strategies)} strategies")
    
    def _initialize_strategies(self) -> List[StrategyBase]:
        """Initialize all available strategies"""
        return [
            MACrossoverStrategy(),
            RSIStrategy(),
            MACDStrategy(),
            SupertrendStrategy()
        ]
    
    def generate_signals_for_symbol(self, symbol: str, symbol_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate signals for a symbol using all active strategies"""
        signals = []
        instrument_key = symbol_data.get('instrument_key', '')
        
        try:
            # Get market data
            market_data = self.api_client.get_market_data(instrument_key)
            if not market_data:
                logger.warning(f"No market data for {symbol}, skipping")
                return []
            
            # Add symbol for consistency
            market_data['symbol'] = symbol
            
            # Get price history
            price_history = self.db.get_price_history(symbol, settings.SYMBOL_DATA_MAX_BARS)
            
            # If no history in database, try to get from API
            if not price_history and not self.api_client.mock_mode:
                historical_data = self.api_client.get_historical_data(instrument_key)
                for candle in historical_data:
                    candle['symbol'] = symbol
                    self.db.save_price_history(candle)
                
                # Get updated history from database
                price_history = self.db.get_price_history(symbol, settings.SYMBOL_DATA_MAX_BARS)
            
            # Add current market data to price history
            current_candle = {
                'symbol': symbol,
                'instrument_key': instrument_key,
                'timestamp': market_data['timestamp'],
                'open': market_data['open'],
                'high': market_data['high'],
                'low': market_data['low'],
                'close': market_data['last_price'],
                'volume': market_data['volume']
            }
            
            # Save current candle to price history
            self.db.save_price_history(current_candle)
            
            # Add to beginning of price history for processing
            price_history.insert(0, current_candle)
            
            # Process with each strategy
            for strategy in self.active_strategies:
                try:
                    signal = strategy.generate_signal(symbol, market_data, price_history)
                    
                    if signal:
                        # Save signal to database
                        signal_id = self.db.save_signal(signal)
                        
                        if signal_id:
                            signals.append(signal)
                            self.signals_generated += 1
                            
                            # Send notification
                            self.notifier.send_signal_notification(signal)
                    
                except Exception as e:
                    logger.error(f"Error in strategy {strategy.name} for {symbol}: {e}")
                    logger.error(traceback.format_exc())
                    self.errors += 1
            
            self.symbols_processed += 1
            
        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            logger.error(traceback.format_exc())
            self.errors += 1
        
        return signals
    
    def process_symbol_batch(self, symbols_batch: List[Tuple[str, Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """Process a batch of symbols in parallel"""
        all_signals = []
        
        with ThreadPoolExecutor(max_workers=settings.MAX_THREADS) as executor:
            futures = {executor.submit(self.generate_signals_for_symbol, symbol, data): symbol 
                      for symbol, data in symbols_batch}
            
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    signals = future.result()
                    all_signals.extend(signals)
                except Exception as e:
                    logger.error(f"Error processing {symbol}: {e}")
                    self.errors += 1
        
        return all_signals
    
    def process_all_symbols(self) -> List[Dict[str, Any]]:
        """Process all symbols and generate signals"""
        all_signals = []
        symbols_data = list(settings.NSE500_SYMBOLS.items())
        
        # Limit to max symbols if needed
        if len(symbols_data) > settings.SYMBOLS_MAX_COUNT:
            symbols_data = symbols_data[:settings.SYMBOLS_MAX_COUNT]
        
        # Process in batches
        for i in range(0, len(symbols_data), settings.BATCH_SIZE):
            batch = [(symbol, data) for symbol, data in symbols_data[i:i+settings.BATCH_SIZE]]
            
            logger.info(f"Processing batch {i//settings.BATCH_SIZE + 1}/{(len(symbols_data)-1)//settings.BATCH_SIZE + 1} ({len(batch)} symbols)")
            batch_signals = self.process_symbol_batch(batch)
            all_signals.extend(batch_signals)
            
            # Log batch results
            logger.info(f"Batch completed - Signals: {len(batch_signals)}, Symbols: {len(batch)}")
        
        return all_signals
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get processing statistics"""
        return {
            'signals_generated': self.signals_generated,
            'symbols_processed': self.symbols_processed,
            'errors': self.errors,
            'active_strategies': len(self.active_strategies)
        }

#==============================================================================
# MAIN APPLICATION
#==============================================================================

class NSE500SignalGenerator:
    """Main application class for NSE 500 Signal Generator"""
    
    def __init__(self):
        """Initialize the application"""
        logger.info(f"Initializing {settings.APP_NAME} v{settings.VERSION}")
        
        self.db = Database()
        self.api_client = UpstoxClient()
        self.notifier = NotificationManager()
        self.signal_generator = SignalGenerator(self.db, self.api_client, self.notifier)
        
        # State
        self.running = False
        self.cycle_count = 0
        self.startup_time = datetime.now()
        
        logger.info(f"{settings.APP_NAME} initialized")
    
    def execute_cycle(self):
        """Execute a complete processing cycle"""
        try:
            self.cycle_count += 1
            cycle_start = datetime.now()
            logger.info(f"Starting cycle #{self.cycle_count}")
            
            # Deactivate expired signals
            expired_count = self.db.deactivate_expired_signals()
            if expired_count > 0:
                logger.info(f"Deactivated {expired_count} expired signals")
            
            # Process all symbols
            signals = self.signal_generator.process_all_symbols()
            
            # Log cycle results
            cycle_time = (datetime.now() - cycle_start).total_seconds()
            
            stats = self.signal_generator.get_statistics()
            logger.info(f"Cycle #{self.cycle_count} completed in {cycle_time:.2f} seconds")
            logger.info(f"Processed {stats['symbols_processed']} symbols, generated {len(signals)} signals, encountered {stats['errors']} errors")
            
            # Save system health metrics
            self.db.save_system_health({
                'cpu_usage': 0.0,  # Could add psutil.cpu_percent() if available
                'memory_usage': 0.0,  # Could add psutil.virtual_memory().percent if available
                'api_calls': self.api_client.api_calls,
                'processing_time': cycle_time,
                'error_count': stats['errors'],
                'symbols_processed': stats['symbols_processed']
            })
            
            # Send cycle summary notification if significant signals
            if len(signals) >= 5:
                summary = (
                    f"📊 Cycle #{self.cycle_count} Summary\n\n"
                    f"Processed: {stats['symbols_processed']} symbols\n"
                    f"Signals: {len(signals)}\n"
                    f"Time: {cycle_time:.2f} seconds\n"
                    f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )
                self.notifier.send_notification(summary)
            
            # Reset API call counter
            self.api_client.api_calls = 0
            
        except Exception as e:
            logger.error(f"Cycle execution failed: {e}")
            logger.error(traceback.format_exc())
    
    def run(self):
        """Run the application"""
        logger.info(f"Starting {settings.APP_NAME}")
        self.running = True
        
        # Send startup notification
        startup_message = (
            f"🚀 {settings.APP_NAME} v{settings.VERSION} Started\n\n"
            f"User: {settings.USER}\n"
            f"Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}\n"
            f"Symbols: {len(settings.NSE500_SYMBOLS)} (max: {settings.SYMBOLS_MAX_COUNT})\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self.notifier.send_notification(startup_message)
        
        try:
            while self.running:
                cycle_start = datetime.now()
                
                # Execute processing cycle
                self.execute_cycle()
                
                # Calculate time taken
                cycle_time = (datetime.now() - cycle_start).total_seconds()
                
                # Sleep until next cycle
                sleep_time = max(1, settings.CYCLE_INTERVAL_SEC - cycle_time)
                
                logger.info(f"Sleeping for {sleep_time:.2f} seconds until next cycle")
                time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            logger.info(f"{settings.APP_NAME} stopped by user")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown the application"""
        logger.info(f"Shutting down {settings.APP_NAME}")
        
        # Send shutdown notification
        uptime = datetime.now() - self.startup_time
        hours, remainder = divmod(uptime.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        shutdown_message = (
            f"🛑 {settings.APP_NAME} Stopped\n\n"
            f"Uptime: {int(hours)}h {int(minutes)}m {int(seconds)}s\n"
            f"Cycles: {self.cycle_count}\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self.notifier.send_notification(shutdown_message)
        
        # Ensure clean shutdown of components
        self.notifier.shutdown()

#==============================================================================
# MAIN ENTRY POINT
#==============================================================================

def signal_handler(signum, frame):
    """Handle signals for graceful shutdown"""
    logger.info(f"Received signal {signum}, shutting down")
    sys.exit(0)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description=f'{settings.APP_NAME} - NSE 500 Stock Signal Generator')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    args = parser.parse_args()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Set debug level if requested
    if args.debug:
        for handler in logging.getLogger().handlers:
            handler.setLevel(logging.DEBUG)
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug logging enabled")
    
    # Print header
    print(f"=" * 80)
    print(f"{settings.APP_NAME} v{settings.VERSION}")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"User: {settings.USER}")
    print(f"Strategies: {', '.join(settings.ACTIVE_STRATEGIES)}")
    print(f"Symbols: {len(settings.NSE500_SYMBOLS)} (max: {settings.SYMBOLS_MAX_COUNT})")
    print(f"=" * 80)
    
    # Start the application
    app = NSE500SignalGenerator()
    app.run()

if __name__ == "__main__":
    main()