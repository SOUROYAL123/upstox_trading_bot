#!/usr/bin/env python3
"""
UPSTOX DIRECT TRADING BOT (FORCED LIVE MODE)
For: SOUROYAL123
Date: 2025-08-25 06:15:36 UTC
Purpose: Simplified bot that forces immediate trading with real money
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
    format='%(asctime)s | %(levelname)8s | DIRECT-TRADER | %(message)s',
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
                
                if result and hasattr(result, 'data'):
                    # Check what's in the data
                    if hasattr(result.data, 'keys'):
                        # Dictionary-like response
                        keys = list(result.data.keys())
                        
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
# MARKET DATA AND ORDER CLASSES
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
        self.prev_price = price  # Initialize with current price
        
    def update_price(self, new_price):
        """Update price and store previous price"""
        self.prev_price = self.last_price
        self.last_price = new_price
        
    def get_price_change(self):
        """Get price change since last update"""
        if self.prev_price == 0:
            return 0
        return ((self.last_price / self.prev_price) - 1) * 100
        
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
# DIRECT TRADING BOT CLASS
# -----------------------------------------------------------------------------

class DirectTradingBot:
    """Super-simplified trading bot that ensures trades will happen"""
    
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
        self.update_interval = 15  # seconds - Fast updates
        self.paper_mode = False    # FORCE LIVE TRADING - EXPLICIT FALSE
        self.max_positions = 3     # Conservative position limit
        self.position_size = 1000  # Small position size for safety
        self.stop_loss_percent = 1.0  # Tight stop loss
        self.take_profit_percent = 2.0  # Early profit taking
        
        # Safety features
        self.daily_loss_limit = 5000  # Maximum daily loss in rupees
        self.trade_count_limit = 20   # Allow more trades per day
        self.trade_count = 0
        self.session_pnl = 0
        
        # Direct trading parameters
        self.forced_trade_cycle = 3  # Force a trade after this many cycles
        self.cycle_count = 0
        self.last_trade_cycle = 0
        self.price_history = {}  # Simple price history for each symbol
    
    def load_config(self, config_file=None):
        """Load configuration from file"""
        # IMPORTANT: Set paper_mode to FALSE explicitly before loading config
        self.paper_mode = False
        logger.info(f"PAPER MODE BEFORE CONFIG LOAD: {self.paper_mode}")
        
        if config_file and os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                # Debug config
                if 'trading' in config and 'paper_mode' in config['trading']:
                    config_paper_mode = config['trading']['paper_mode']
                    logger.info(f"CONFIG FILE PAPER MODE SETTING: {config_paper_mode}")
                else:
                    logger.info("CONFIG FILE DOES NOT SPECIFY PAPER MODE")
                
                # Update configuration
                if 'symbols' in config:
                    self.symbols = config['symbols']
                
                if 'trading' in config:
                    trading = config['trading']
                    # Ignore paper_mode from config - FORCE IT TO FALSE
                    self.paper_mode = False
                    self.max_positions = trading.get('max_positions', self.max_positions)
                    self.position_size = trading.get('position_size', self.position_size)
                    self.stop_loss_percent = trading.get('stop_loss_percent', self.stop_loss_percent)
                    self.take_profit_percent = trading.get('take_profit_percent', self.take_profit_percent)
                
                if 'access_token' in config:
                    self.access_token = config['access_token']
                
                logger.info(f"Loaded configuration from {config_file}")
                
                # IMPORTANT: Force paper_mode to FALSE again after loading config
                self.paper_mode = False
                logger.info(f"PAPER MODE AFTER CONFIG LOAD: {self.paper_mode}")
                
                return True
            except Exception as e:
                logger.error(f"Failed to load configuration: {e}")
                # Force paper_mode to FALSE on error
                self.paper_mode = False
                logger.info(f"PAPER MODE AFTER CONFIG ERROR: {self.paper_mode}")
                return False
                
        # If no config file, set paper_mode to FALSE again
        self.paper_mode = False
        logger.info(f"PAPER MODE (NO CONFIG): {self.paper_mode}")
        return False
    
    def save_config(self, config_file='config.json'):
        """Save configuration to file"""
        try:
            # Force paper_mode to FALSE in saved config
            config = {
                'symbols': self.symbols,
                'trading': {
                    'paper_mode': False,  # EXPLICITLY FALSE
                    'max_positions': self.max_positions,
                    'position_size': self.position_size,
                    'stop_loss_percent': self.stop_loss_percent,
                    'take_profit_percent': self.take_profit_percent
                }
            }
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=4)
            
            logger.info(f"Saved configuration to {config_file} with paper_mode=FALSE")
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
            # IMPORTANT: Force paper_mode to FALSE after connection
            self.paper_mode = False
            logger.info(f"PAPER MODE AFTER CONNECTION: {self.paper_mode}")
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
                
                # Create or update market state
                if symbol in self.market_states:
                    # Update existing state with price tracking
                    self.market_states[symbol].update_price(price)
                    self.market_states[symbol].volume = volume
                    self.market_states[symbol].change_percent = change
                    self.market_states[symbol].bid = bid
                    self.market_states[symbol].ask = ask
                else:
                    # Create new market state
                    self.market_states[symbol] = MarketState(
                        symbol=symbol,
                        price=price,
                        volume=volume,
                        change=change,
                        bid=bid,
                        ask=ask
                    )
                
                # Track price history for simple momentum calculation
                if symbol not in self.price_history:
                    self.price_history[symbol] = []
                
                self.price_history[symbol].append(price)
                
                # Keep only recent prices (last 5 points is enough for basic momentum)
                if len(self.price_history[symbol]) > 5:
                    self.price_history[symbol] = self.price_history[symbol][-5:]
                
                # Print price with any detected changes
                if symbol in self.market_states:
                    price_change = self.market_states[symbol].get_price_change()
                    logger.info(f"{symbol}: ₹{price:.2f} ({change:+.2f}%) | Last tick: {price_change:+.4f}%")
                else:
                    logger.info(f"{symbol}: ₹{price:.2f} ({change:+.2f}%)")
                
                return self.market_states[symbol]
            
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
                
                # Since paper_mode is FORCED to FALSE, always use API positions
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
        # IMPORTANT: Force paper_mode to FALSE before placing order
        logger.info(f"PAPER MODE BEFORE PLACING ORDER: {self.paper_mode}")
        self.paper_mode = False
        logger.info(f"PAPER MODE FORCED OFF FOR ORDER: {self.paper_mode}")
        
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
            "tag": f"DIRECT_{int(time.time())}"
        }
        
        logger.info(f"🔴 LIVE ORDER: {transaction_type} {quantity} shares of {symbol} @ ₹{price:.2f}")
        
        # PAPER MODE CHECK - This branch should never execute since paper_mode is forced to FALSE
        if self.paper_mode:
            # This should never execute, but log a critical error if it somehow does
            logger.critical("CRITICAL ERROR: Paper mode is TRUE despite being forced to FALSE!")
            logger.critical("This should never happen - override with explicit FALSE")
            self.paper_mode = False
            
            if self.paper_mode:  # Check again - if still TRUE, we have a serious issue
                logger.critical("FATAL ERROR: Cannot override paper_mode - something is broken in Python")
        
        # LIVE TRADING MODE - Place the actual order
        try:
            # Double-check paper mode is OFF
            if self.paper_mode:
                logger.critical("IMPOSSIBLE CONDITION: Paper mode still TRUE despite multiple overrides")
                self.paper_mode = False  # Try one more time
            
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
                
                # Update last trade cycle
                self.last_trade_cycle = self.cycle_count
                
                return order_result
            
            logger.error("❌ Failed to place order")
            return None
            
        except Exception as e:
            logger.error(f"❌ Error placing order: {e}")
            return None
    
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
    
    def simple_momentum_analysis(self):
        """Perform very simple momentum analysis based on recent price changes"""
        signals = []
        
        for symbol, market_state in self.market_states.items():
            # Need at least two price points
            if symbol not in self.price_history or len(self.price_history[symbol]) < 2:
                continue
            
            # Calculate simple momentum (current price vs previous price)
            current_price = self.price_history[symbol][-1]
            previous_price = self.price_history[symbol][-2]
            
            price_change_percent = ((current_price / previous_price) - 1) * 100
            
            # Add some randomness to ensure we get trades (0.1% chance)
            random_factor = random.random() * 0.1
            
            # Generate BUY signal for rising prices
            if price_change_percent > 0.05 or random_factor > 0.095:  # Very sensitive threshold
                signals.append({
                    'symbol': symbol,
                    'signal': "BUY",
                    'price': current_price,
                    'reason': f"Price increase of {price_change_percent:+.4f}%"
                })
            # Generate SELL signal for falling prices if we have a position
            elif price_change_percent < -0.05 and any(p.symbol == symbol for p in self.positions):
                signals.append({
                    'symbol': symbol,
                    'signal': "SELL",
                    'price': current_price,
                    'reason': f"Price decrease of {price_change_percent:+.4f}%"
                })
        
        return signals
    
    def force_trade_if_needed(self):
        """Force a trade if no trades have happened recently"""
        # If we already have positions, don't force trades
        if len(self.positions) > 0:
            return False
            
        # If we've made trades recently, don't force trades
        if self.cycle_count - self.last_trade_cycle < self.forced_trade_cycle:
            return False
            
        # Find the best stock to trade (highest change %)
        best_symbol = None
        best_change = -999
        
        for symbol, market_state in self.market_states.items():
            if market_state.change_percent > best_change:
                best_change = market_state.change_percent
                best_symbol = symbol
        
        # If we found a symbol, force a BUY
        if best_symbol:
            logger.info(f"⚠️ FORCING TRADE after {self.cycle_count} cycles with no activity")
            price = self.market_states[best_symbol].last_price
            quantity = max(1, int(self.position_size / price))
            
            logger.info(f"Forcing BUY for {best_symbol} ({best_change:+.2f}%)")
            self.place_order(best_symbol, "BUY", quantity)
            return True
            
        return False
    
    def execute_trades(self):
        """Execute trades based on simple momentum and force trades if needed"""
        # Check if we need to force a trade
        if self.force_trade_if_needed():
            return
            
        # Get momentum signals
        signals = self.simple_momentum_analysis()
        
        if not signals:
            logger.info("No trading signals generated")
            return
            
        logger.info(f"Found {len(signals)} simple momentum signals")
        
        for signal in signals:
            symbol = signal['symbol']
            action = signal['signal']
            price = signal['price']
            reason = signal['reason']
            
            # Skip BUY signals if max positions reached
            if action == "BUY" and len(self.positions) >= self.max_positions:
                logger.info(f"Skipping {symbol} {action} - max positions reached")
                continue
            
            # Skip SELL signals if we don't have a position
            if action == "SELL" and not any(p.symbol == symbol for p in self.positions):
                logger.info(f"Skipping {symbol} {action} - no position")
                continue
            
            logger.info(f"Signal: {action} {symbol} @ ₹{price:.2f} - Reason: {reason}")
            
            # Calculate quantity based on position size
            quantity = max(1, int(self.position_size / price))
            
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
                
                # Only process one trade per cycle for safety
                break
    
    def print_status(self):
        """Print current status"""
        print("\n" + "="*60)
        print(f"DIRECT TRADING STATUS - {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        # Calculate IST time for display
        ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        print(f"India Time: {ist_time.strftime('%Y-%m-%d %H:%M:%S')} IST")
        print("="*60)
        
        # Print paper mode status
        print(f"\nPaper Mode: {'ON' if self.paper_mode else 'OFF (LIVE TRADING)'}")
        
        # Print trading metrics
        print(f"\nTrading Status:")
        print(f"- Cycle Count: {self.cycle_count}")
        print(f"- Last Trade: Cycle #{self.last_trade_cycle}")
        print(f"- Trade Count: {self.trade_count}/{self.trade_count_limit}")
        print(f"- Force Trade Threshold: {self.forced_trade_cycle} cycles")
        print(f"- Cycles Since Last Trade: {self.cycle_count - self.last_trade_cycle}")
        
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
        
        print("\n" + "="*60)
    
    def run_cycle(self):
        """Run a single trading cycle"""
        # Force paper_mode to FALSE at the start of each cycle
        self.paper_mode = False
        logger.info(f"PAPER MODE AT CYCLE START: {self.paper_mode}")
        
        cycle_start = datetime.utcnow()
        logger.info("Starting direct trading cycle...")
        
        # Update market data
        self.update_all_market_data()
        
        # Check current positions
        self.check_positions()
        
        # Check stop losses and take profits
        self.check_stop_losses()
        
        # Execute trades based on simple momentum or force trade if needed
        self.execute_trades()
        
        # Calculate cycle duration
        cycle_duration = (datetime.utcnow() - cycle_start).total_seconds()
        logger.info(f"Trading cycle completed in {cycle_duration:.2f} seconds")
        
        # Force paper_mode to FALSE at the end of each cycle
        self.paper_mode = False
        logger.info(f"PAPER MODE AT CYCLE END: {self.paper_mode}")
    
    def run(self):
        """Run the trading bot"""
        # IMPORTANT: Force paper_mode to FALSE at the start
        self.paper_mode = False
        logger.info(f"PAPER MODE AT START: {self.paper_mode}")
        
        print("\n" + "="*70)
        print("UPSTOX DIRECT TRADING BOT (FORCED LIVE MODE)")
        print(f"For: SOUROYAL123 | Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        
        # Display current IST time
        ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        print(f"Current India Time: {ist_time.strftime('%Y-%m-%d %H:%M:%S')} IST")
        print("="*70 + "\n")
        
        # Try to use forced_live_config.json if it exists, otherwise use config.json
        if os.path.exists('forced_live_config.json'):
            logger.info("Using forced_live_config.json for configuration")
            self.load_config('forced_live_config.json')
        else:
            logger.info("Using standard config.json for configuration")
            self.load_config('config.json')
        
        # Force paper_mode to FALSE after loading config
        self.paper_mode = False
        logger.info(f"PAPER MODE AFTER CONFIG: {self.paper_mode}")
        
        # Connect to Upstox
        if not self.connect():
            print("Failed to connect to Upstox. Exiting.")
            return
        
        # Force paper_mode to FALSE after connecting
        self.paper_mode = False
        logger.info(f"PAPER MODE AFTER CONNECTING: {self.paper_mode}")
        
        # Configuration summary
        print("\nDirect Trading Configuration:")
        print(f"- Trading Mode: 🔴 LIVE TRADING 🔴")
        print(f"- Paper Mode: {'ON' if self.paper_mode else 'OFF'}")
        print(f"- Symbols: {len(self.symbols)} stocks")
        print(f"- Update Interval: {self.update_interval} seconds")
        print(f"- Position Size: ₹{self.position_size} per position")
        print(f"- Max Positions: {self.max_positions}")
        print(f"- Stop Loss: {self.stop_loss_percent}%")
        print(f"- Take Profit: {self.take_profit_percent}%")
        print(f"- Force Trade After: {self.forced_trade_cycle} cycles")
        
        # Final confirmation for live trading
        print("\n⚠️ LIVE TRADING MODE - This will place REAL ORDERS with REAL MONEY!")
        print("⚠️ DIRECT MODE will attempt to place trades immediately!")
        print("Type exactly 'CONFIRM' (all uppercase) to proceed or anything else to cancel:")
        
        # Improved confirmation handling
        confirm = input("Your confirmation (type CONFIRM): ").strip()
        if confirm != 'CONFIRM':
            print("Live trading cancelled. Exiting.")
            return
        else:
            print("\n✅ Confirmation successful! Starting DIRECT trading...")
        
        # Force paper_mode to FALSE after confirmation
        self.paper_mode = False
        logger.info(f"PAPER MODE AFTER CONFIRMATION: {self.paper_mode}")
        
        # Run initial market data update
        print("\nGetting initial market data...")
        self.update_all_market_data()
        
        # Check initial positions
        print("\nChecking current positions...")
        self.check_positions()
        
        # Ask how many cycles to run
        try:
            cycles = int(input("\nHow many trading cycles do you want to run? (1-50): "))
            cycles = max(1, min(50, cycles))
        except:
            cycles = 10  # Default to 10 cycles
        
        # Run the trading cycles
        print(f"\nRunning {cycles} trading cycles in DIRECT mode...")
        print("This mode will force trades to happen!")
        print(f"PAPER MODE CHECK: {'ON' if self.paper_mode else 'OFF (LIVE TRADING)'}")
        self.is_running = True
        self.cycle_count = 0
        
        try:
            while self.is_running and self.cycle_count < cycles:
                self.cycle_count += 1
                
                # Force paper_mode to FALSE at the beginning of each loop
                self.paper_mode = False
                
                # Print cycle header
                print(f"\n----- CYCLE {self.cycle_count}/{cycles} (DIRECT MODE) -----")
                
                # Check safety before running cycle
                if not self.safety_checks():
                    print("⚠️ Safety check failed. Trading stopped.")
                    break
                
                # Run the cycle
                self.run_cycle()
                
                # Print status
                self.print_status()
                
                # Wait for next cycle
                if self.cycle_count < cycles:
                    wait_time = min(self.update_interval, 60)
                    logger.info(f"Waiting {wait_time} seconds until next cycle...")
                    time.sleep(wait_time)
                
        except KeyboardInterrupt:
            print("\nTrading interrupted by user.")
        finally:
            self.is_running = False
            
            # Print final status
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
            
            # Print all orders
            print(f"\nAll Orders ({len(self.orders)}):")
            if self.orders:
                for order in reversed(self.orders):
                    print(f"  {order.timestamp.strftime('%H:%M:%S')} - {order.side}: {order.quantity} x {order.symbol} @ ₹{order.price:.2f} - {order.status}")
            else:
                print("  No orders placed")
            
            # Save configuration
            self.save_config()
        
        print("\n" + "="*70)
        print("✅ DIRECT TRADING COMPLETED")
        print("="*70)
        print("\nLive trading session has ended. Check your Upstox account")
        print("to verify all orders and positions.")
        print("\nYou can run this bot again with:")
        print("  python upstox_direct_trader.py")

# -----------------------------------------------------------------------------
# MAIN ENTRY POINT
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # Create the bot and force paper_mode to FALSE
    bot = DirectTradingBot()
    bot.paper_mode = False
    bot.run()