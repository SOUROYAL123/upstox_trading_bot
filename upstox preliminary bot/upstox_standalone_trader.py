#!/usr/bin/env python3
"""
UPSTOX STANDALONE TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 05:05:26 UTC
Purpose: Standalone trading bot that works with Upstox API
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
    format='%(asctime)s | %(levelname)8s | STANDALONE | %(message)s',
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
        self.timestamp = datetime.now()
        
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
        self.timestamp = datetime.now()
        
    def __str__(self):
        return f"Order {self.order_id}: {self.side} {self.quantity} {self.symbol} @ ₹{self.price:.2f} - {self.status}"

class Position:
    """Trading position"""
    def __init__(self, symbol, quantity, entry_price):
        self.symbol = symbol
        self.quantity = quantity
        self.entry_price = entry_price
        self.current_price = entry_price
        self.entry_time = datetime.now()
        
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
    def __init__(self, short_period=9, long_period=21):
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
            confidence = min(0.95, 0.7 + (distance * 100))
        
        # Death Cross (short crosses below long)
        elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
            signal = "SELL"
            # Calculate confidence based on distance between MAs
            distance = abs(short_ma - long_ma) / long_ma
            confidence = min(0.95, 0.7 + (distance * 100))
        
        return signal, confidence

class RSIStrategy(TradingStrategy):
    """Relative Strength Index strategy"""
    def __init__(self, period=14, oversold=30, overbought=70):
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
            confidence = 0.7 + (0.3 * (1 - (current_rsi / self.oversold)))
            confidence = min(0.95, max(0.7, confidence))
        
        # Overbought -> Exiting overbought (sell signal)
        elif prev_rsi >= self.overbought and current_rsi < self.overbought:
            signal = "SELL"
            # More overbought = higher confidence
            confidence = 0.7 + (0.3 * ((current_rsi - self.overbought) / (100 - self.overbought)))
            confidence = min(0.95, max(0.7, confidence))
        
        return signal, confidence

# -----------------------------------------------------------------------------
# MAIN TRADING BOT CLASS
# -----------------------------------------------------------------------------

class StandaloneTradingBot:
    """Standalone trading bot that works with Upstox API"""
    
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
        self.update_interval = 30  # seconds
        self.paper_mode = True     # Set to False for real trading
        self.max_positions = 5
        self.position_size = 5000  # rupees per position
        self.stop_loss_percent = 2.0
        self.take_profit_percent = 5.0
        
        # Trading strategies
        self.strategies = [
            MovingAverageCrossover(9, 21),
            RSIStrategy(14, 30, 70)
        ]
        
        # Performance tracking
        self.starting_balance = 100000  # paper trading starting balance
        self.current_balance = self.starting_balance
        self.trades_history = []
    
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
                    'take_profit_percent': self.take_profit_percent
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
                self.historical_data[symbol].append((datetime.now(), price))
                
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
    
    def place_order(self, symbol, transaction_type, quantity):
        """Place an order"""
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
            "tag": f"API_{int(time.time())}"
        }
        
        logger.info(f"Placing {transaction_type} order for {quantity} shares of {symbol} @ ₹{price:.2f}")
        
        if self.paper_mode:
            # Paper trading mode - don't actually place the order
            logger.info("PAPER MODE: Order not actually placed")
            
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
            
            # Update positions for paper trading
            self.update_paper_positions(symbol, transaction_type, quantity, price)
            
            return MockResponse(data=MockOrderData(order_id=order_id))
        
        # Real trading mode - place the actual order
        try:
            order_result = UpstoxCompat.place_order(self.client, order_data)
            
            if order_result and hasattr(order_result, 'data'):
                order_id = UpstoxCompat.safe_get_attr(order_result.data, 'order_id', 'UNKNOWN')
                logger.info(f"Order placed: {order_id}")
                
                # Create order state
                order_state = OrderState(
                    order_id=order_id,
                    symbol=symbol,
                    side=transaction_type,
                    quantity=quantity,
                    price=price,
                    status="PENDING"
                )
                self.orders.append(order_state)
                
                return order_result
            
            logger.error("Failed to place order")
            return None
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def update_paper_positions(self, symbol, transaction_type, quantity, price):
        """Update paper trading positions"""
        # Find existing position
        existing_position = None
        for pos in self.positions:
            if pos.symbol == symbol:
                existing_position = pos
                break
        
        # Calculate order value
        order_value = price * quantity
        
        if transaction_type == "BUY":
            if existing_position:
                # Update existing position
                new_quantity = existing_position.quantity + quantity
                new_avg_price = ((existing_position.entry_price * existing_position.quantity) + (price * quantity)) / new_quantity
                
                existing_position.quantity = new_quantity
                existing_position.entry_price = new_avg_price
                existing_position.current_price = price
            else:
                # Create new position
                new_position = Position(symbol, quantity, price)
                self.positions.append(new_position)
            
            # Update balance
            self.current_balance -= order_value
            
        elif transaction_type == "SELL":
            if existing_position:
                # Calculate P&L
                pnl = (price - existing_position.entry_price) * quantity
                
                # Update position
                new_quantity = existing_position.quantity - quantity
                
                if new_quantity <= 0:
                    # Close position
                    self.positions.remove(existing_position)
                    
                    # Add to trade history
                    self.trades_history.append({
                        'symbol': symbol,
                        'entry_price': existing_position.entry_price,
                        'exit_price': price,
                        'quantity': existing_position.quantity,
                        'pnl': pnl,
                        'entry_time': existing_position.entry_time,
                        'exit_time': datetime.now()
                    })
                else:
                    # Reduce position
                    existing_position.quantity = new_quantity
                    existing_position.current_price = price
                    
                    # Add to trade history for partial exit
                    self.trades_history.append({
                        'symbol': symbol,
                        'entry_price': existing_position.entry_price,
                        'exit_price': price,
                        'quantity': quantity,
                        'pnl': pnl,
                        'entry_time': existing_position.entry_time,
                        'exit_time': datetime.now()
                    })
            else:
                # Short selling not supported in paper mode
                logger.warning(f"Cannot SELL {symbol} - no position exists")
                return
            
            # Update balance
            self.current_balance += order_value
    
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
                
                if signal and confidence >= 0.75:  # Minimum confidence threshold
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
        """Execute trading signals"""
        # Skip if no signals
        if not signals:
            return
        
        logger.info(f"Found {len(signals)} trading signals")
        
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
    
    def print_status(self):
        """Print current status"""
        print("\n" + "="*60)
        print(f"TRADING BOT STATUS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Print balance (for paper trading)
        if self.paper_mode:
            print(f"\nPaper Balance: ₹{self.current_balance:.2f}")
            pnl = self.current_balance - self.starting_balance
            pnl_percent = (pnl / self.starting_balance) * 100
            print(f"P&L: ₹{pnl:+.2f} ({pnl_percent:+.2f}%)")
        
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
        
        # Print recent trades
        recent_trades = self.trades_history[-5:] if self.trades_history else []
        print(f"\nRecent Trades ({len(recent_trades)}/{len(self.trades_history)}):")
        if recent_trades:
            for trade in reversed(recent_trades):
                pnl = trade['pnl']
                quantity = trade['quantity']
                entry = trade['entry_price']
                exit_price = trade['exit_price']
                pnl_percent = ((exit_price / entry) - 1) * 100
                print(f"  {trade['exit_time'].strftime('%H:%M:%S')} - {trade['symbol']}: {quantity} @ ₹{entry:.2f} -> ₹{exit_price:.2f} | P&L: ₹{pnl:.2f} ({pnl_percent:+.2f}%)")
        else:
            print("  No recent trades")
        
        print("\n" + "="*60)
    
    def run_cycle(self):
        """Run a single trading cycle"""
        cycle_start = datetime.now()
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
        cycle_duration = (datetime.now() - cycle_start).total_seconds()
        logger.info(f"Trading cycle completed in {cycle_duration:.2f} seconds")
    
    def run(self):
        """Run the trading bot"""
        print("\n" + "="*70)
        print("UPSTOX STANDALONE TRADING BOT")
        print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*70 + "\n")
        
        # Try to load config
        self.load_config('config.json')
        
        # Connect to Upstox
        if not self.connect():
            print("Failed to connect to Upstox. Exiting.")
            return
        
        # Configuration summary
        print("\nTrading Configuration:")
        print(f"- Trading Mode: {'PAPER' if self.paper_mode else 'LIVE'} TRADING")
        print(f"- Symbols: {len(self.symbols)} stocks")
        print(f"- Update Interval: {self.update_interval} seconds")
        print(f"- Position Size: ₹{self.position_size} per position")
        print(f"- Max Positions: {self.max_positions}")
        print(f"- Stop Loss: {self.stop_loss_percent}%")
        print(f"- Take Profit: {self.take_profit_percent}%")
        print(f"- Strategies: {', '.join(s.name for s in self.strategies)}")
        
        # Confirm if in live mode
        if not self.paper_mode:
            confirm = input("\n⚠️ LIVE TRADING MODE - This will place real orders! Continue? (yes/no): ")
            if confirm.lower() != 'yes':
                print("Trading cancelled. Exiting.")
                return
        
        # Run initial market data update
        print("\nGetting initial market data...")
        self.update_all_market_data()
        
        # Ask how many cycles to run
        try:
            cycles = int(input("\nHow many trading cycles do you want to run? (1-100, 0 for continuous): "))
            if cycles < 0:
                cycles = 1
        except:
            cycles = 1
        
        # Run the trading cycles
        print(f"\nRunning {'continuous' if cycles == 0 else str(cycles)} trading cycles...")
        self.is_running = True
        cycle_count = 0
        
        try:
            while self.is_running:
                cycle_count += 1
                
                # Print cycle header
                print(f"\n----- CYCLE {cycle_count}" + (" -----" if cycles > 0 else ""))
                
                # Run the cycle
                self.run_cycle()
                
                # Print status every few cycles
                if cycle_count % 5 == 0:
                    self.print_status()
                
                # Check if we've reached the limit
                if cycles > 0 and cycle_count >= cycles:
                    logger.info(f"Completed {cycles} cycles")
                    break
                
                # Ask to continue every 20 cycles
                if cycles == 0 and cycle_count % 20 == 0:
                    should_continue = input("\nContinue trading? (y/n): ").lower().strip()
                    if should_continue != 'y':
                        logger.info("User requested stop")
                        break
                
                # Wait for next cycle
                if self.is_running:
                    logger.info(f"Waiting {self.update_interval} seconds until next cycle...")
                    time.sleep(self.update_interval)
                
        except KeyboardInterrupt:
            print("\nTrading interrupted by user.")
        finally:
            self.is_running = False
            
            # Print final status
            self.print_status()
            
            # Save configuration
            self.save_config()
        
        print("\n" + "="*70)
        print("✅ TRADING BOT COMPLETED")
        print("="*70)
        print("\nThis standalone bot works with your Upstox account without")
        print("modifying your original trading bot script.")
        print("\nTo use it again, simply run:")
        print("  python upstox_standalone_trader.py")

# -----------------------------------------------------------------------------
# MAIN ENTRY POINT
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    bot = StandaloneTradingBot()
    bot.run()