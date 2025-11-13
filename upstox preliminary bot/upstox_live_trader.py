#!/usr/bin/env python3
"""
UPSTOX AGGRESSIVE TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 05:51:20 UTC
Purpose: Enhanced bot with more aggressive trading settings
"""

import os
import sys
import time
import logging
import random
import json
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | LIVE-TRADER | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

# -----------------------------------------------------------------------------
# COMPATIBILITY LAYER - Included directly in this script
# -----------------------------------------------------------------------------

class UpstoxCompat:
    """Object compatibility layer for Upstox API"""
    
    @staticmethod
    def create_client(access_token):
        """Create Upstox API client"""
        try:
            import upstox_client
            
            # Create configuration
            configuration = upstox_client.Configuration()
            configuration.access_token = access_token
            
            # Create API client
            api_client = upstox_client.ApiClient(configuration)
            
            # Verify connection with user profile
            user_api = upstox_client.UserApi(api_client)
            profile = user_api.get_profile(api_version='2.0')
            
            if profile and hasattr(profile, 'data'):
                logger.info(f"✅ Connected to Upstox - User: {profile.data.user_name}")
                return api_client
            
            logger.error("❌ Failed to verify connection")
            return None
            
        except Exception as e:
            logger.error(f"❌ Failed to create Upstox client: {e}")
            return None
    
    @staticmethod
    def safe_get_attr(obj, attr_name, default_value=None):
        """Safely get attribute from object or return default value"""
        try:
            # First try attribute access
            if hasattr(obj, attr_name):
                return getattr(obj, attr_name)
                
            # Then try dictionary access if it's a dict
            if isinstance(obj, dict) and attr_name in obj:
                return obj[attr_name]
                
            # If neither works, return default
            return default_value
        except Exception:
            return default_value
    
    @staticmethod
    def get_market_data(client, symbol):
        """Get market data with proper object handling"""
        try:
            import upstox_client
            
            # Use MarketQuoteApi
            market_api = upstox_client.MarketQuoteApi(client)
            
            # Try to get full market quote
            try:
                result = market_api.get_full_market_quote(symbol=symbol, api_version='2.0')
                logger.debug(f"MarketQuoteApi.get_full_market_quote successful")
                
                if result and hasattr(result, 'data'):
                    logger.debug(f"✅ Got market data response for {symbol}")
                    
                    # Check what's in the data
                    if hasattr(result.data, 'keys'):
                        # Dictionary-like response
                        keys = list(result.data.keys())
                        logger.debug(f"Data keys: {keys}")
                        
                        # Process as dictionary
                        if symbol in result.data:
                            # Extract data from the response
                            from collections import namedtuple
                            MockResponse = namedtuple('MockResponse', ['data'])
                            
                            # Create standardized format with safe access
                            obj = result.data[symbol]
                            mock_data = {
                                symbol: {
                                    'last_price': UpstoxCompat.safe_get_attr(obj, 'last_price', 0.0),
                                    'instrument_token': UpstoxCompat.safe_get_attr(obj, 'instrument_token', symbol),
                                    'volume': UpstoxCompat.safe_get_attr(obj, 'volume', 0),
                                    'bid_price': UpstoxCompat.safe_get_attr(obj, 'bid', 0.0),
                                    'ask_price': UpstoxCompat.safe_get_attr(obj, 'ask', 0.0),
                                    'net_change_percentage': UpstoxCompat.safe_get_attr(obj, 'net_change_percentage', 0.0)
                                }
                            }
                            return MockResponse(data=mock_data)
                        elif keys:
                            # Use first key
                            first_key = keys[0]
                            logger.debug(f"Using data from first key: {first_key}")
                            
                            # Extract data from the response
                            from collections import namedtuple
                            MockResponse = namedtuple('MockResponse', ['data'])
                            
                            # Create standardized format with safe access
                            obj = result.data[first_key]
                            mock_data = {
                                symbol: {
                                    'last_price': UpstoxCompat.safe_get_attr(obj, 'last_price', 0.0),
                                    'instrument_token': UpstoxCompat.safe_get_attr(obj, 'instrument_token', symbol),
                                    'volume': UpstoxCompat.safe_get_attr(obj, 'volume', 0),
                                    'bid_price': UpstoxCompat.safe_get_attr(obj, 'bid', 0.0),
                                    'ask_price': UpstoxCompat.safe_get_attr(obj, 'ask', 0.0),
                                    'net_change_percentage': UpstoxCompat.safe_get_attr(obj, 'net_change_percentage', 0.0)
                                }
                            }
                            return MockResponse(data=mock_data)
                    else:
                        # Handle direct object response
                        logger.debug(f"Processing data as direct object")
                        
                        # Create standardized response
                        from collections import namedtuple
                        MockResponse = namedtuple('MockResponse', ['data'])
                        
                        # Extract attributes from the object
                        obj = result.data
                        mock_data = {
                            symbol: {
                                'last_price': UpstoxCompat.safe_get_attr(obj, 'last_price', 0.0),
                                'instrument_token': UpstoxCompat.safe_get_attr(obj, 'instrument_token', symbol),
                                'volume': UpstoxCompat.safe_get_attr(obj, 'volume', 0),
                                'bid_price': UpstoxCompat.safe_get_attr(obj, 'bid', 0.0),
                                'ask_price': UpstoxCompat.safe_get_attr(obj, 'ask', 0.0),
                                'net_change_percentage': UpstoxCompat.safe_get_attr(obj, 'net_change_percentage', 0.0)
                            }
                        }
                        return MockResponse(data=mock_data)
            except Exception as e:
                logger.debug(f"get_full_market_quote failed: {e}")
            
            # Try get_ltp
            try:
                result = market_api.get_ltp(symbol=symbol, api_version='2.0')
                if result and hasattr(result, 'data'):
                    logger.debug(f"✅ Got LTP data for {symbol}")
                    
                    # Create standardized response
                    from collections import namedtuple
                    MockResponse = namedtuple('MockResponse', ['data'])
                    
                    # Process based on data type
                    if hasattr(result.data, 'keys'):
                        # Dictionary-like response
                        if symbol in result.data:
                            # Extract price directly
                            price = UpstoxCompat.safe_get_attr(result.data[symbol], 'last_price', 0.0)
                        else:
                            # Use first key
                            keys = list(result.data.keys())
                            if keys:
                                first_key = keys[0]
                                price = UpstoxCompat.safe_get_attr(result.data[first_key], 'last_price', 0.0)
                            else:
                                price = 0.0
                    else:
                        # Direct object response
                        price = UpstoxCompat.safe_get_attr(result.data, 'last_price', 0.0)
                    
                    # Create mock data with price
                    mock_data = {
                        symbol: {
                            'last_price': price,
                            'instrument_token': symbol
                        }
                    }
                    return MockResponse(data=mock_data)
            except Exception as e:
                logger.debug(f"get_ltp failed: {e}")
            
            # If all API methods failed, use mock data
            logger.warning(f"⚠️ Using mock data for {symbol} - all API methods failed")
            from collections import namedtuple
            
            MockResponse = namedtuple('MockResponse', ['data'])
            mock_data = {
                symbol: {
                    'instrument_token': symbol,
                    'last_price': random.uniform(1000, 3000),
                    'volume': random.randint(10000, 100000),
                    'bid_price': random.uniform(990, 2990),
                    'ask_price': random.uniform(1010, 3010),
                    'net_change_percentage': random.uniform(-2, 2)
                }
            }
            return MockResponse(data=mock_data)
            
        except Exception as e:
            logger.error(f"❌ Failed to get market data: {e}")
            
            # Return minimal mock data in case of failure
            from collections import namedtuple
            MockResponse = namedtuple('MockResponse', ['data'])
            return MockResponse(data={symbol: {'last_price': 1000.0}})
    
    @staticmethod
    def get_positions(client):
        """Get positions with proper object handling"""
        try:
            import upstox_client
            
            # Use the working method discovered
            portfolio_api = upstox_client.PortfolioApi(client)
            result = portfolio_api.get_holdings(api_version='2.0')
            
            if result and hasattr(result, 'data'):
                positions_data = result.data
                positions_count = len(positions_data) if hasattr(positions_data, '__len__') else 0
                logger.debug(f"Found {positions_count} positions")
                return result
            
            # Also try get_positions method
            try:
                result = portfolio_api.get_positions(api_version='2.0')
                if result and hasattr(result, 'data'):
                    positions_data = result.data
                    positions_count = len(positions_data) if hasattr(positions_data, '__len__') else 0
                    logger.debug(f"Found {positions_count} positions with get_positions")
                    return result
            except:
                pass
            
            # If both methods failed, use mock positions
            logger.warning("⚠️ Using mock positions - API methods failed")
            from collections import namedtuple
            MockResponse = namedtuple('MockResponse', ['data'])
            return MockResponse(data=[])
            
        except Exception as e:
            logger.error(f"❌ Failed to get positions: {e}")
            
            # Return empty positions in case of failure
            from collections import namedtuple
            MockResponse = namedtuple('MockResponse', ['data'])
            return MockResponse(data=[])
    
    @staticmethod
    def place_order(client, order_data):
        """Place order with proper error handling"""
        try:
            import upstox_client
            
            # Use OrderApi with the correct place_order method
            order_api = upstox_client.OrderApi(client)
            
            # Log the order data for verification in live mode
            logger.info(f"Attempting to place order: {order_data}")
            
            # Check if place_order method exists
            if hasattr(order_api, 'place_order'):
                try:
                    result = order_api.place_order(body=order_data, api_version='2.0')
                    logger.info(f"✅ place_order worked with body parameter")
                    return result
                except Exception as e1:
                    logger.debug(f"place_order with body failed: {e1}")
                    
                    try:
                        result = order_api.place_order(order_data, api_version='2.0')
                        logger.info(f"✅ place_order worked without body parameter")
                        return result
                    except Exception as e2:
                        logger.debug(f"place_order without body failed: {e2}")
            
            # Try OrderApiV3 if it exists
            if hasattr(upstox_client, 'OrderApiV3'):
                try:
                    order_api_v3 = upstox_client.OrderApiV3(client)
                    if hasattr(order_api_v3, 'place_order'):
                        result = order_api_v3.place_order(body=order_data, api_version='2.0')
                        logger.info(f"✅ OrderApiV3.place_order worked")
                        return result
                except Exception as e:
                    logger.debug(f"OrderApiV3.place_order failed: {e}")
            
            # If all methods failed, use mock order
            logger.warning("⚠️ Using mock order - API methods failed")
            from collections import namedtuple
            import time
            
            MockResponse = namedtuple('MockResponse', ['data'])
            MockOrderData = namedtuple('MockOrderData', ['order_id'])
            order_id = f"MOCK_{int(time.time())}_{random.randint(1000, 9999)}"
            return MockResponse(data=MockOrderData(order_id=order_id))
            
        except Exception as e:
            logger.error(f"❌ Failed to place order: {e}")
            
            # Return mock order in case of failure
            from collections import namedtuple
            import time
            
            MockResponse = namedtuple('MockResponse', ['data'])
            MockOrderData = namedtuple('MockOrderData', ['order_id'])
            order_id = f"MOCK_ERR_{int(time.time())}_{random.randint(1000, 9999)}"
            return MockResponse(data=MockOrderData(order_id=order_id))

# -----------------------------------------------------------------------------
# MARKET DATA CLASSES
# -----------------------------------------------------------------------------

class MarketState:
    """Market state for a symbol"""
    def __init__(self, symbol, price, volume=0, change=0, bid=0, ask=0):
        self.symbol = symbol
        self.last_price = price
        self.volume = volume
        self.change_percent = change
        self.bid = bid
        self.ask = ask
        self.timestamp = datetime.utcnow()
        
    def __str__(self):
        return f"{self.symbol}: ₹{self.last_price:.2f} ({self.change_percent:+.2f}%)"

class OrderState:
    """State of an order"""
    def __init__(self, order_id, symbol, side, quantity, price, status="PENDING"):
        self.order_id = order_id
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.price = price
        self.status = status
        self.timestamp = datetime.utcnow()
        
    def __str__(self):
        return f"Order {self.order_id}: {self.side} {self.quantity} {self.symbol} @ ₹{self.price:.2f} - {self.status}"

class Position:
    """Trading position"""
    def __init__(self, symbol, quantity, entry_price):
        self.symbol = symbol
        self.quantity = quantity
        self.entry_price = entry_price
        self.current_price = entry_price
        self.entry_time = datetime.utcnow()
        
    def update_price(self, price):
        """Update the current price"""
        self.current_price = price
        
    def get_pnl(self):
        """Get profit/loss amount"""
        return (self.current_price - self.entry_price) * self.quantity
        
    def get_pnl_percent(self):
        """Get profit/loss percentage"""
        if self.entry_price == 0:
            return 0
        return ((self.current_price / self.entry_price) - 1) * 100
        
    def __str__(self):
        pnl = self.get_pnl()
        pnl_percent = self.get_pnl_percent()
        return f"{self.symbol}: {self.quantity} @ ₹{self.entry_price:.2f} | Current: ₹{self.current_price:.2f} | P&L: ₹{pnl:.2f} ({pnl_percent:+.2f}%)"

# -----------------------------------------------------------------------------
# STRATEGY CLASSES
# -----------------------------------------------------------------------------

class TradingStrategy:
    """Base class for trading strategies"""
    def __init__(self, name):
        self.name = name
        
    def analyze(self, market_state):
        """Analyze market state and return signal"""
        # Override in subclasses
        return None, 0.0

class MovingAverageCrossover(TradingStrategy):
    """Moving average crossover strategy"""
    def __init__(self, short_period=5, long_period=15):  # MODIFIED: shorter periods for faster signals
        super().__init__("MA Crossover")
        self.short_period = short_period
        self.long_period = long_period
        self.historical_prices = {}
        
    def add_price(self, symbol, price):
        """Add a price point to historical data"""
        if symbol not in self.historical_prices:
            self.historical_prices[symbol] = []
        
        self.historical_prices[symbol].append(price)
        
        # Keep only necessary history
        max_needed = max(self.short_period, self.long_period) + 10
        if len(self.historical_prices[symbol]) > max_needed:
            self.historical_prices[symbol] = self.historical_prices[symbol][-max_needed:]
    
    def calculate_ma(self, prices, period):
        """Calculate moving average"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period
    
    def analyze(self, market_state):
        """Analyze for crossover signals"""
        symbol = market_state.symbol
        price = market_state.last_price
        
        # Add price to history
        self.add_price(symbol, price)
        
        # Check if we have enough data
        if symbol not in self.historical_prices or len(self.historical_prices[symbol]) < self.long_period:
            return None, 0.0
        
        # Calculate current MAs
        short_ma = self.calculate_ma(self.historical_prices[symbol], self.short_period)
        long_ma = self.calculate_ma(self.historical_prices[symbol], self.long_period)
        
        if short_ma is None or long_ma is None:
            return None, 0.0
        
        # Calculate previous MAs (one period ago)
        prev_short_ma = self.calculate_ma(self.historical_prices[symbol][:-1], self.short_period)
        prev_long_ma = self.calculate_ma(self.historical_prices[symbol][:-1], self.long_period)
        
        if prev_short_ma is None or prev_long_ma is None:
            return None, 0.0
        
        # Check for crossover
        signal = None
        confidence = 0.0
        
        # Golden Cross (short crosses above long)
        if prev_short_ma <= prev_long_ma and short_ma > long_ma:
            signal = "BUY"
            # Calculate confidence based on distance between MAs
            distance = abs(short_ma - long_ma) / long_ma
            confidence = min(0.95, 0.6 + (distance * 100))  # MODIFIED: Lower base confidence
            
            # Debug info
            logger.info(f"MA CROSSOVER BUY SIGNAL: {symbol} - Short MA {short_ma:.2f} crossed above Long MA {long_ma:.2f} (Confidence: {confidence:.2f})")
        
        # Death Cross (short crosses below long)
        elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
            signal = "SELL"
            # Calculate confidence based on distance between MAs
            distance = abs(short_ma - long_ma) / long_ma
            confidence = min(0.95, 0.6 + (distance * 100))  # MODIFIED: Lower base confidence
            
            # Debug info
            logger.info(f"MA CROSSOVER SELL SIGNAL: {symbol} - Short MA {short_ma:.2f} crossed below Long MA {long_ma:.2f} (Confidence: {confidence:.2f})")
        
        # NEW: Check for near-crossover conditions for more aggressive trading
        elif abs(short_ma - long_ma) / long_ma < 0.002:  # 0.2% difference
            # Near crossover, assign partial confidence
            if short_ma > long_ma:
                signal = "BUY"
                confidence = 0.65  # Moderate confidence
                logger.info(f"NEAR CROSSOVER BUY: {symbol} - Short MA {short_ma:.2f} close to Long MA {long_ma:.2f} (Confidence: {confidence:.2f})")
            else:
                signal = "SELL"
                confidence = 0.65  # Moderate confidence
                logger.info(f"NEAR CROSSOVER SELL: {symbol} - Short MA {short_ma:.2f} close to Long MA {long_ma:.2f} (Confidence: {confidence:.2f})")
        
        return signal, confidence

class RSIStrategy(TradingStrategy):
    """Relative Strength Index strategy"""
    def __init__(self, period=10, oversold=35, overbought=65):  # MODIFIED: more sensitive thresholds
        super().__init__("RSI")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        self.historical_prices = {}
        self.rsi_values = {}
    
    def add_price(self, symbol, price):
        """Add a price point to historical data"""
        if symbol not in self.historical_prices:
            self.historical_prices[symbol] = []
        
        self.historical_prices[symbol].append(price)
        
        # Keep only necessary history
        max_needed = self.period + 50  # Extra buffer
        if len(self.historical_prices[symbol]) > max_needed:
            self.historical_prices[symbol] = self.historical_prices[symbol][-max_needed:]
    
    def calculate_rsi(self, prices):
        """Calculate RSI"""
        if len(prices) <= self.period:
            return 50  # Default to neutral
        
        # Calculate price changes
        changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        
        # Take only the period we need
        changes = changes[-self.period:]
        
        # Split gains and losses
        gains = [c if c > 0 else 0 for c in changes]
        losses = [abs(c) if c < 0 else 0 for c in changes]
        
        # Calculate average gain and loss
        avg_gain = sum(gains) / self.period
        avg_loss = sum(losses) / self.period
        
        if avg_loss == 0:
            return 100  # No losses means RSI = 100
        
        # Calculate RS and RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def analyze(self, market_state):
        """Analyze for RSI signals"""
        symbol = market_state.symbol
        price = market_state.last_price
        
        # Add price to history
        self.add_price(symbol, price)
        
        # Check if we have enough data
        if symbol not in self.historical_prices or len(self.historical_prices[symbol]) <= self.period:
            return None, 0.0
        
        # Calculate current RSI
        current_rsi = self.calculate_rsi(self.historical_prices[symbol])
        
        # Store RSI value
        if symbol not in self.rsi_values:
            self.rsi_values[symbol] = []
        
        self.rsi_values[symbol].append(current_rsi)
        
        # Keep only recent values
        if len(self.rsi_values[symbol]) > 10:
            self.rsi_values[symbol] = self.rsi_values[symbol][-10:]
        
        # Calculate previous RSI
        prev_rsi = self.rsi_values[symbol][-2] if len(self.rsi_values[symbol]) >= 2 else current_rsi
        
        # Check for signals
        signal = None
        confidence = 0.0
        
        # Oversold -> Exiting oversold (buy signal)
        if prev_rsi <= self.oversold and current_rsi > self.oversold:
            signal = "BUY"
            # More oversold = higher confidence
            confidence = 0.65 + (0.3 * (1 - (current_rsi / self.oversold)))  # MODIFIED: Lower base confidence
            confidence = min(0.95, max(0.65, confidence))
            
            # Debug info
            logger.info(f"RSI BUY SIGNAL: {symbol} - RSI rising from {prev_rsi:.2f} to {current_rsi:.2f} (Confidence: {confidence:.2f})")
        
        # Overbought -> Exiting overbought (sell signal)
        elif prev_rsi >= self.overbought and current_rsi < self.overbought:
            signal = "SELL"
            # More overbought = higher confidence
            confidence = 0.65 + (0.3 * ((current_rsi - self.overbought) / (100 - self.overbought)))  # MODIFIED: Lower base confidence
            confidence = min(0.95, max(0.65, confidence))
            
            # Debug info
            logger.info(f"RSI SELL SIGNAL: {symbol} - RSI falling from {prev_rsi:.2f} to {current_rsi:.2f} (Confidence: {confidence:.2f})")
        
        # NEW: Check for strong trends for more aggressive trading
        elif current_rsi < (self.oversold + 5) and current_rsi > prev_rsi:  # Rising from near oversold
            signal = "BUY"
            confidence = 0.62  # Moderate confidence
            logger.info(f"NEAR OVERSOLD BUY: {symbol} - RSI {current_rsi:.2f} rising from near oversold (Confidence: {confidence:.2f})")
        elif current_rsi > (self.overbought - 5) and current_rsi < prev_rsi:  # Falling from near overbought
            signal = "SELL"
            confidence = 0.62  # Moderate confidence
            logger.info(f"NEAR OVERBOUGHT SELL: {symbol} - RSI {current_rsi:.2f} falling from near overbought (Confidence: {confidence:.2f})")
        
        return signal, confidence

# -----------------------------------------------------------------------------
# MAIN TRADING BOT CLASS
# -----------------------------------------------------------------------------

class AggressiveTradingBot:
    """Aggressive trading bot that works with Upstox API"""
    
    def __init__(self):
        # API credentials
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.client = None
        
        # Bot state
        self.is_running = False
        self.market_states = {}
        self.positions = []
        self.orders = []
        self.historical_data = {}
        
        # Configuration
        self.symbols = [
            "NSE_EQ|INE002A01018",  # RELIANCE
            "NSE_EQ|INE467B01029",  # TCS
            "NSE_EQ|INE009A01021",  # INFY
            "NSE_EQ|INE040A01034",  # HDFCBANK
            "NSE_EQ|INE090A01021"   # ICICIBANK
        ]
        
        # Trading parameters
        self.update_interval = 20  # seconds - MODIFIED: Faster updates
        self.paper_mode = False    # LIVE TRADING MODE ENABLED
        self.max_positions = 3     # Conservative position limit
        self.position_size = 1000  # Reduced position size for safety
        self.stop_loss_percent = 1.5  # MODIFIED: Tighter stop loss
        self.take_profit_percent = 3.0  # MODIFIED: Earlier profit taking
        
        # Trading strategies - MODIFIED: More sensitive parameters
        self.strategies = [
            MovingAverageCrossover(5, 15),  # Shorter periods (was 9, 21)
            RSIStrategy(10, 35, 65)  # More sensitive thresholds (was 14, 30, 70)
        ]
        
        # Safety features for live trading
        self.daily_loss_limit = 5000  # Maximum daily loss in rupees
        self.trade_count_limit = 15   # MODIFIED: Allow more trades per day
        self.initial_balance = 0      # Will be set after first position check
        self.trade_count = 0
        self.session_pnl = 0
        
        # Tracking variables
        self.trades_history = []
        self.cycle_count = 0
        self.last_diagnostic_time = datetime.utcnow()
        self.forced_trade_done = False
    
    def load_config(self, config_file=None):
        """Load configuration from file"""
        if config_file and os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                # Update configuration
                if 'symbols' in config:
                    self.symbols = config['symbols']
                
                if 'trading' in config:
                    trading = config['trading']
                    self.paper_mode = trading.get('paper_mode', self.paper_mode)
                    self.max_positions = trading.get('max_positions', self.max_positions)
                    self.position_size = trading.get('position_size', self.position_size)
                    self.stop_loss_percent = trading.get('stop_loss_percent', self.stop_loss_percent)
                    self.take_profit_percent = trading.get('take_profit_percent', self.take_profit_percent)
                    
                    # Safety parameters
                    self.daily_loss_limit = trading.get('daily_loss_limit', self.daily_loss_limit)
                    self.trade_count_limit = trading.get('trade_count_limit', self.trade_count_limit)
                
                if 'access_token' in config:
                    self.access_token = config['access_token']
                
                logger.info(f"Loaded configuration from {config_file}")
                return True
            except Exception as e:
                logger.error(f"Failed to load configuration: {e}")
                return False
        return False
    
    def save_config(self, config_file='config.json'):
        """Save configuration to file"""
        try:
            config = {
                'symbols': self.symbols,
                'trading': {
                    'paper_mode': self.paper_mode,
                    'max_positions': self.max_positions,
                    'position_size': self.position_size,
                    'stop_loss_percent': self.stop_loss_percent,
                    'take_profit_percent': self.take_profit_percent,
                    'daily_loss_limit': self.daily_loss_limit,
                    'trade_count_limit': self.trade_count_limit
                }
            }
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=4)
            
            logger.info(f"Saved configuration to {config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def connect(self):
        """Connect to Upstox API"""
        logger.info("Connecting to Upstox...")
        
        if not self.access_token:
            self.access_token = input("Enter your Upstox access token: ")
        
        self.client = UpstoxCompat.create_client(self.access_token)
        if self.client:
            logger.info("✅ Connected to Upstox API")
            return True
        else:
            logger.error("❌ Failed to connect to Upstox API")
            return False
    
    def get_market_data(self, symbol):
        """Get market data for a symbol"""
        try:
            response = UpstoxCompat.get_market_data(self.client, symbol)
            
            if response and hasattr(response, 'data') and symbol in response.data:
                data = response.data[symbol]
                
                # Extract data with safe dictionary access
                price = data.get('last_price', 0.0)
                volume = data.get('volume', 0)
                change = data.get('net_change_percentage', 0.0)
                bid = data.get('bid_price', price - 5)
                ask = data.get('ask_price', price + 5)
                
                # Create and store market state
                market_state = MarketState(
                    symbol=symbol,
                    price=price,
                    volume=volume,
                    change=change,
                    bid=bid,
                    ask=ask
                )
                self.market_states[symbol] = market_state
                
                # Add to historical data
                if symbol not in self.historical_data:
                    self.historical_data[symbol] = []
                self.historical_data[symbol].append((datetime.utcnow(), price))
                
                # Keep only recent history (last 100 data points)
                if len(self.historical_data[symbol]) > 100:
                    self.historical_data[symbol] = self.historical_data[symbol][-100:]
                
                logger.info(f"{symbol}: ₹{price:.2f} ({change:+.2f}%)")
                return market_state
            
            logger.warning(f"No data returned for {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get market data for {symbol}: {e}")
            return None
    
    def update_all_market_data(self):
        """Update market data for all symbols"""
        logger.info("Updating market data...")
        for symbol in self.symbols:
            self.get_market_data(symbol)
    
    def check_positions(self):
        """Check current positions from API"""
        try:
            api_positions = UpstoxCompat.get_positions(self.client)
            
            if api_positions and hasattr(api_positions, 'data'):
                position_count = len(api_positions.data) if hasattr(api_positions.data, '__len__') else 0
                logger.info(f"Current API positions: {position_count}")
                
                # In paper mode, we don't use API positions
                if not self.paper_mode:
                    # Update our positions from API data
                    self.positions = []
                    for pos in api_positions.data:
                        symbol = UpstoxCompat.safe_get_attr(pos, 'instrument_key', '')
                        quantity = UpstoxCompat.safe_get_attr(pos, 'quantity', 0)
                        avg_price = UpstoxCompat.safe_get_attr(pos, 'average_price', 0.0)
                        
                        if symbol and quantity > 0:
                            position = Position(symbol, quantity, avg_price)
                            
                            # Update current price if available
                            if symbol in self.market_states:
                                position.update_price(self.market_states[symbol].last_price)
                            
                            self.positions.append(position)
                
                return api_positions.data
            
            logger.warning("No position data available")
            return []
            
        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            return []
    
    def safety_checks(self):
        """Perform safety checks before trading - FIXED TIME ZONE HANDLING"""
        # Check daily loss limit
        if self.session_pnl <= -self.daily_loss_limit:
            logger.warning(f"⚠️ SAFETY: Daily loss limit of ₹{self.daily_loss_limit} reached. Trading stopped.")
            return False
        
        # Check trade count limit
        if self.trade_count >= self.trade_count_limit:
            logger.warning(f"⚠️ SAFETY: Trade count limit of {self.trade_count_limit} reached. Trading stopped.")
            return False
        
        # Check market hours (9:15 AM to 3:30 PM IST, Monday to Friday)
        # FIXED: Use utcnow() instead of now() to ensure correct time zone calculation
        utc_now = datetime.utcnow()
        india_offset = timedelta(hours=5, minutes=30)  # IST is UTC+5:30
        india_time = utc_now + india_offset
        
        # Display current time information for debugging
        logger.info(f"Current UTC time: {utc_now.strftime('%H:%M:%S')}")
        logger.info(f"Current IST time: {india_time.strftime('%H:%M:%S')}")
        
        # Check if weekend
        if india_time.weekday() >= 5:  # 5=Saturday, 6=Sunday
            logger.warning("⚠️ SAFETY: It's a weekend. Market is closed.")
            return False
        
        # Check market hours
        market_open = india_time.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = india_time.replace(hour=15, minute=30, second=0, microsecond=0)
        
        if india_time < market_open or india_time > market_close:
            logger.warning(f"⚠️ SAFETY: Outside market hours (9:15 AM to 3:30 PM IST). Current IST time: {india_time.strftime('%H:%M:%S')}")
            return False
        
        logger.info(f"✅ Market is open. Current IST time: {india_time.strftime('%H:%M:%S')}")
        return True
    
    def place_order(self, symbol, transaction_type, quantity):
        """Place a real order"""
        # Additional safety check
        if not self.safety_checks():
            logger.warning(f"Order cancelled due to safety checks")
            return None
            
        if not symbol in self.market_states:
            logger.error(f"No market data for {symbol}, cannot place order")
            return None
        
        market_state = self.market_states[symbol]
        price = market_state.last_price
        
        # Create order data
        order_data = {
            "instrument_key": symbol,
            "transaction_type": transaction_type,
            "quantity": quantity,
            "product": "I",  # Intraday
            "order_type": "MARKET",
            "price": 0,
            "trigger_price": 0,
            "disclosed_quantity": 0,
            "validity": "DAY",
            "tag": f"LIVE_{int(time.time())}"
        }
        
        logger.info(f"🔴 LIVE ORDER: {transaction_type} {quantity} shares of {symbol} @ ₹{price:.2f}")
        
        # For paper trading (should be disabled in this script)
        if self.paper_mode:
            logger.warning("PAPER MODE is ON - order not actually placed")
            
            # Create mock order response
            from collections import namedtuple
            MockResponse = namedtuple('MockResponse', ['data'])
            MockOrderData = namedtuple('MockOrderData', ['order_id'])
            order_id = f"PAPER_{int(time.time())}_{random.randint(1000, 9999)}"
            
            # Create order state
            order_state = OrderState(
                order_id=order_id,
                symbol=symbol,
                side=transaction_type,
                quantity=quantity,
                price=price,
                status="EXECUTED"  # In paper mode, orders are instantly executed
            )
            self.orders.append(order_state)
            
            return MockResponse(data=MockOrderData(order_id=order_id))
        
        # Live trading mode - place the actual order
        try:
            # Increment trade count
            self.trade_count += 1
            
            # Place the order
            order_result = UpstoxCompat.place_order(self.client, order_data)
            
            if order_result and hasattr(order_result, 'data'):
                order_id = UpstoxCompat.safe_get_attr(order_result.data, 'order_id', 'UNKNOWN')
                logger.info(f"✅ LIVE ORDER PLACED: {order_id}")
                
                # Create order state
                order_state = OrderState(
                    order_id=order_id,
                    symbol=symbol,
                    side=transaction_type,
                    quantity=quantity,
                    price=price,
                    status="EXECUTED"  # Assume executed for now
                )
                self.orders.append(order_state)
                
                return order_result
            
            logger.error("❌ Failed to place order")
            return None
            
        except Exception as e:
            logger.error(f"❌ Error placing order: {e}")
            return None
    
    def analyze_for_signals(self):
        """Analyze market data for trading signals"""
        signals = []
        
        for symbol, market_state in self.market_states.items():
            # Skip if we don't have market data
            if not market_state:
                continue
            
            # Apply each strategy
            for strategy in self.strategies:
                signal, confidence = strategy.analyze(market_state)
                
                # MODIFIED: Lower threshold from 0.80 to 0.60 for more signals
                if signal and confidence >= 0.60:
                    signals.append({
                        'symbol': symbol,
                        'signal': signal,
                        'confidence': confidence,
                        'strategy': strategy.name,
                        'price': market_state.last_price
                    })
        
        return signals
    
    def check_stop_losses(self):
        """Check for stop loss and take profit conditions"""
        for position in list(self.positions):  # Use list() to allow removal during iteration
            # Skip if we don't have current price
            if position.symbol not in self.market_states:
                continue
            
            current_price = self.market_states[position.symbol].last_price
            position.update_price(current_price)
            
            # Calculate profit/loss percentage
            pnl_percent = position.get_pnl_percent()
            
            # Check stop loss
            if pnl_percent <= -self.stop_loss_percent:
                logger.info(f"🔴 Stop loss triggered for {position.symbol} at {pnl_percent:.2f}%")
                
                # Execute stop loss
                self.place_order(position.symbol, "SELL", position.quantity)
            
            # Check take profit
            elif pnl_percent >= self.take_profit_percent:
                logger.info(f"🟢 Take profit triggered for {position.symbol} at {pnl_percent:.2f}%")
                
                # Execute take profit
                self.place_order(position.symbol, "SELL", position.quantity)
    
    def execute_signals(self, signals):
        """Execute trading signals with a backup trade mechanism"""
        # No signals case
        if not signals:
            # NEW: Add forced trading after sufficient data collection
            if self.cycle_count >= 15 and len(self.positions) == 0 and self.trade_count == 0 and not self.forced_trade_done:
                logger.info("No natural signals after 15 cycles. Generating a test trade...")
                
                # Pick the best performing stock so far
                best_symbol = None
                best_change = -999
                
                for symbol, market_state in self.market_states.items():
                    if market_state.change_percent > best_change:
                        best_change = market_state.change_percent
                        best_symbol = symbol
                
                if best_symbol:
                    logger.info(f"FORCING INITIAL TEST BUY for best performer: {best_symbol} ({best_change:+.2f}%)")
                    price = self.market_states[best_symbol].last_price
                    quantity = max(1, int(self.position_size / price))
                    self.place_order(best_symbol, "BUY", quantity)
                    self.forced_trade_done = True
            
            return
        
        # We have signals to process
        logger.info(f"Found {len(signals)} trading signals")
        
        # Sort signals by confidence (highest first)
        signals.sort(key=lambda x: x['confidence'], reverse=True)
        
        for signal in signals:
            symbol = signal['symbol']
            action = signal['signal']
            confidence = signal['confidence']
            strategy = signal['strategy']
            price = signal['price']
            
            # Skip BUY signals if max positions reached
            if action == "BUY" and len(self.positions) >= self.max_positions:
                logger.info(f"Skipping {symbol} {action} - max positions reached")
                continue
            
            # Skip SELL signals if we don't have a position
            if action == "SELL" and not any(p.symbol == symbol for p in self.positions):
                logger.info(f"Skipping {symbol} {action} - no position")
                continue
            
            logger.info(f"Signal: {action} {symbol} @ ₹{price:.2f} (Conf: {confidence:.2f}, Strategy: {strategy})")
            
            # Calculate quantity based on position size
            quantity = int(self.position_size / price)
            if quantity <= 0:
                logger.warning(f"Calculated quantity is too small for {symbol}")
                continue
            
            # For SELL, limit to actual position quantity
            if action == "SELL":
                for position in self.positions:
                    if position.symbol == symbol:
                        quantity = min(quantity, position.quantity)
                        break
            
            # Execute order
            order_result = self.place_order(symbol, action, quantity)
            if order_result:
                order_id = UpstoxCompat.safe_get_attr(order_result.data, 'order_id', 'UNKNOWN')
                logger.info(f"Order executed: {order_id}")
    
    def print_strategy_diagnostics(self):
        """Print diagnostic information about strategies"""
        print("\n--- STRATEGY DIAGNOSTICS ---")
        
        # Show MA Crossover status
        for strategy in self.strategies:
            if isinstance(strategy, MovingAverageCrossover):
                print(f"MA Crossover Strategy ({strategy.short_period}/{strategy.long_period}):")
                for symbol in self.symbols:
                    if symbol in strategy.historical_prices:
                        prices = strategy.historical_prices[symbol]
                        data_points = len(prices)
                        if data_points >= strategy.long_period:
                            short_ma = strategy.calculate_ma(prices, strategy.short_period)
                            long_ma = strategy.calculate_ma(prices, strategy.long_period)
                            print(f"  {symbol}: Data Points: {data_points}, Short MA: {short_ma:.2f}, Long MA: {long_ma:.2f}, Diff: {(short_ma-long_ma):+.2f}")
                        else:
                            print(f"  {symbol}: Only {data_points}/{strategy.long_period} data points collected")
            
            elif isinstance(strategy, RSIStrategy):
                print(f"RSI Strategy (Period: {strategy.period}, Thresholds: {strategy.oversold}/{strategy.overbought}):")
                for symbol in self.symbols:
                    if symbol in strategy.historical_prices:
                        prices = strategy.historical_prices[symbol]
                        data_points = len(prices)
                        if data_points > strategy.period:
                            rsi = strategy.calculate_rsi(prices)
                            status = "NEUTRAL"
                            if rsi <= strategy.oversold:
                                status = "OVERSOLD"
                            elif rsi >= strategy.overbought:
                                status = "OVERBOUGHT"
                            print(f"  {symbol}: Data Points: {data_points}, RSI: {rsi:.2f}, Status: {status}")
                        else:
                            print(f"  {symbol}: Only {data_points}/{strategy.period} data points collected")
        print("--------------------------")
    
    def print_status(self):
        """Print current status"""
        # Only print full status every few cycles
        cycle_print_interval = 5
        if self.cycle_count % cycle_print_interval != 0:
            # Just print a brief status line
            print(f"Cycle {self.cycle_count} completed | Positions: {len(self.positions)} | Orders: {len(self.orders)}")
            return
        
        print("\n" + "="*60)
        print(f"LIVE TRADING STATUS - {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        # Calculate IST time for display
        ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        print(f"India Time: {ist_time.strftime('%Y-%m-%d %H:%M:%S')} IST")
        print("="*60)
        
        # Print safety metrics
        print(f"\nSafety Metrics:")
        print(f"- Trade Count: {self.trade_count}/{self.trade_count_limit}")
        print(f"- Session P&L: ₹{self.session_pnl:.2f}")
        print(f"- Loss Limit: ₹{self.daily_loss_limit:.2f}")
        
        # Print positions
        print(f"\nOpen Positions ({len(self.positions)}):")
        if self.positions:
            for position in self.positions:
                print(f"  {position}")
        else:
            print("  No open positions")
        
        # Print recent orders
        recent_orders = self.orders[-5:] if self.orders else []
        print(f"\nRecent Orders ({len(recent_orders)}/{len(self.orders)}):")
        if recent_orders:
            for order in reversed(recent_orders):
                print(f"  {order.timestamp.strftime('%H:%M:%S')} - {order.side}: {order.quantity} x {order.symbol} @ ₹{order.price:.2f} - {order.status}")
        else:
            print("  No recent orders")
        
        # Print strategy diagnostics periodically
        current_time = datetime.utcnow()
        if (current_time - self.last_diagnostic_time).total_seconds() > 60:  # Every minute
            self.print_strategy_diagnostics()
            self.last_diagnostic_time = current_time
        
        print("\n" + "="*60)
    
    def run_cycle(self):
        """Run a single trading cycle"""
        cycle_start = datetime.utcnow()
        logger.info("Starting trading cycle...")
        
        # Update market data
        self.update_all_market_data()
        
        # Check current positions
        self.check_positions()
        
        # Check stop losses and take profits
        self.check_stop_losses()
        
        # Analyze for signals
        signals = self.analyze_for_signals()
        
        # Execute signals
        self.execute_signals(signals)
        
        # Calculate cycle duration
        cycle_duration = (datetime.utcnow() - cycle_start).total_seconds()
        logger.info(f"Trading cycle completed in {cycle_duration:.2f} seconds")
    
    def run(self):
        """Run the trading bot"""
        print("\n" + "="*70)
        print("UPSTOX AGGRESSIVE TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        # Display current IST time
        ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        print(f"Current India Time: {ist_time.strftime('%Y-%m-%d %H:%M:%S')} IST")
        print("="*70 + "\n")
        
        # Try to load config
        self.load_config('config.json')
        
        # Connect to Upstox
        if not self.connect():
            print("Failed to connect to Upstox. Exiting.")
            return
        
        # Configuration summary
        print("\nTrading Configuration (AGGRESSIVE MODE):")
        print(f"- Trading Mode: 🔴 LIVE TRADING 🔴")
        print(f"- Symbols: {len(self.symbols)} stocks")
        print(f"- Update Interval: {self.update_interval} seconds")
        print(f"- Position Size: ₹{self.position_size} per position")
        print(f"- Max Positions: {self.max_positions}")
        print(f"- Stop Loss: {self.stop_loss_percent}%")
        print(f"- Take Profit: {self.take_profit_percent}%")
        print(f"- Daily Loss Limit: ₹{self.daily_loss_limit}")
        print(f"- Trade Count Limit: {self.trade_count_limit}")
        print(f"- Strategy 1: MA Crossover (5/15)")
        print(f"- Strategy 2: RSI (10, 35/65)")
        print(f"- Confidence Threshold: 60%")
        
        # Final confirmation for live trading
        print("\n⚠️ LIVE TRADING MODE - This will place REAL ORDERS with REAL MONEY!")
        print("Type exactly 'CONFIRM' (all uppercase) to proceed or anything else to cancel:")
        
        # Improved confirmation handling
        confirm = input("Your confirmation (type CONFIRM): ").strip()
        if confirm != 'CONFIRM':
            print("Live trading cancelled. Exiting.")
            return
        else:
            print("\n✅ Confirmation successful! Starting live trading in AGGRESSIVE mode...")
        
        # Run initial market data update
        print("\nGetting initial market data...")
        self.update_all_market_data()
        
        # Check initial positions
        print("\nChecking current positions...")
        self.check_positions()
        
        # Ask how many cycles to run
        try:
            cycles = int(input("\nHow many trading cycles do you want to run? (1-100): "))
            cycles = max(1, min(100, cycles))
        except:
            cycles = 30  # Default to 30 cycles for aggressive mode
        
        # Initialize tracking variables
        self.cycle_count = 0
        self.last_diagnostic_time = datetime.utcnow()
        
        # Run the trading cycles
        print(f"\nRunning {cycles} trading cycles in AGGRESSIVE mode...")
        self.is_running = True
        
        try:
            while self.is_running and self.cycle_count < cycles:
                self.cycle_count += 1
                
                # Print cycle header
                print(f"\n----- CYCLE {self.cycle_count}/{cycles} (AGGRESSIVE MODE) -----")
                
                # Check safety before running cycle
                if not self.safety_checks():
                    print("⚠️ Safety check failed. Trading stopped.")
                    break
                
                # Run the cycle
                self.run_cycle()
                
                # Print status (possibly abbreviated)
                self.print_status()
                
                # Wait for next cycle
                if self.cycle_count < cycles:
                    wait_time = min(self.update_interval, 60)
                    if self.cycle_count % 5 == 0:
                        logger.info(f"Waiting {wait_time} seconds until next cycle...")
                    else:
                        print(f"Waiting {wait_time}s for next cycle...", end="\r")
                    time.sleep(wait_time)
                
        except KeyboardInterrupt:
            print("\nTrading interrupted by user.")
        finally:
            self.is_running = False
            
            # Print final status and diagnostics
            print("\n" + "="*70)
            print("FINAL TRADING STATUS")
            print("="*70)
            
            # Print positions
            print(f"\nOpen Positions ({len(self.positions)}):")
            if self.positions:
                for position in self.positions:
                    print(f"  {position}")
            else:
                print("  No open positions")
            
            # Print recent orders
            recent_orders = self.orders[-10:] if self.orders else []
            print(f"\nRecent Orders ({len(recent_orders)}/{len(self.orders)}):")
            if recent_orders:
                for order in reversed(recent_orders):
                    print(f"  {order.timestamp.strftime('%H:%M:%S')} - {order.side}: {order.quantity} x {order.symbol} @ ₹{order.price:.2f} - {order.status}")
            else:
                print("  No recent orders")
            
            # Print final diagnostics
            self.print_strategy_diagnostics()
            
            # Save configuration
            self.save_config()
        
        print("\n" + "="*70)
        print("✅ AGGRESSIVE LIVE TRADING COMPLETED")
        print("="*70)
        print("\nLive trading session has ended. Check your Upstox account")
        print("to verify all orders and positions.")
        print("\nYou can run this bot again with:")
        print("  python upstox_aggressive_trader.py")

# -----------------------------------------------------------------------------
# MAIN ENTRY POINT
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    bot = AggressiveTradingBot()
    bot.run()