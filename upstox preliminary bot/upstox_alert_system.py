#!/usr/bin/env python3
"""
UPSTOX ALERTS SYSTEM
For: SOUROYAL123
Date: 2025-08-25 07:30:00 UTC
Purpose: Generate trading alerts until DDPI is activated
"""

import os
import time
import json
import logging
import numpy as np
from datetime import datetime, timedelta
import threading
import webbrowser
import platform
import sys

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | ALERTS | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

# Also log to file
file_handler = logging.FileHandler('alerts.log')
file_handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)8s | %(message)s'))
logger.addHandler(file_handler)

class TechnicalAnalysis:
    """Technical analysis indicators"""
    
    @staticmethod
    def calculate_rsi(prices, period=14):
        """Calculate Relative Strength Index"""
        if len(prices) < period + 1:
            return 50  # Default to neutral if not enough data
        
        # Calculate price changes
        deltas = np.diff(prices)
        seed = deltas[:period+1]
        up = seed[seed >= 0].sum()/period
        down = -seed[seed < 0].sum()/period
        
        if down == 0:  # Avoid division by zero
            return 100
        
        rs = up/down
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def calculate_macd(prices, fast_period=12, slow_period=26, signal_period=9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if len(prices) < slow_period + signal_period:
            return 0, 0, 0  # Default if not enough data
        
        # Calculate EMAs
        ema_fast = np.array(prices).ewm(span=fast_period, adjust=False).mean()
        ema_slow = np.array(prices).ewm(span=slow_period, adjust=False).mean()
        
        # Calculate MACD line and signal line
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        
        # Calculate histogram
        histogram = macd_line - signal_line
        
        return macd_line[-1], signal_line[-1], histogram[-1]
    
    @staticmethod
    def moving_average(prices, period=20):
        """Calculate simple moving average"""
        if len(prices) < period:
            return prices[-1] if prices else 0
        return sum(prices[-period:]) / period
    
    @staticmethod
    def support_resistance(prices, window=5):
        """Identify potential support and resistance levels"""
        if len(prices) < window * 3:
            return prices[-1], prices[-1]  # Not enough data
        
        # Find local minimums and maximums
        supports = []
        resistances = []
        
        for i in range(window, len(prices) - window):
            # Check if this point is a local minimum
            if all(prices[i] <= prices[i-j] for j in range(1, window+1)) and \
               all(prices[i] <= prices[i+j] for j in range(1, window+1)):
                supports.append(prices[i])
            
            # Check if this point is a local maximum
            if all(prices[i] >= prices[i-j] for j in range(1, window+1)) and \
               all(prices[i] >= prices[i+j] for j in range(1, window+1)):
                resistances.append(prices[i])
        
        # Return the most recent support and resistance
        support = min(prices[-window:]) if not supports else supports[-1]
        resistance = max(prices[-window:]) if not resistances else resistances[-1]
        
        return support, resistance

class UpstoxAlerts:
    """Upstox alerts generator - works without DDPI/POA"""
    
    def __init__(self):
        self.access_token = ""
        self.client = None
        self.market_data = {}
        self.alerts = []
        self.price_history = {}  # Store price history for technical analysis
        self.last_notification_time = {}  # To prevent alert spam
        
        # Standard symbols with friendly names
        self.symbols = {
            "NSE_EQ|INE002A01018": "RELIANCE",
            "NSE_EQ|INE467B01029": "TCS",
            "NSE_EQ|INE009A01021": "INFY", 
            "NSE_EQ|INE040A01034": "HDFCBANK",
            "NSE_EQ|INE090A01021": "ICICIBANK"
        }
        
        # Alert settings
        self.settings = {
            "min_price_move_pct": 0.25,  # Minimum price move to generate alert
            "rsi_overbought": 70,        # RSI overbought threshold
            "rsi_oversold": 30,          # RSI oversold threshold
            "price_history_max": 100,    # Maximum price history to store
            "notification_cooldown": 300, # Seconds between repeated alerts
            "enable_desktop_notifications": True,
            "alert_sound": True
        }
        
        # Load config
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        config_file = 'alerts_config.json'
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                if 'access_token' in config:
                    self.access_token = config['access_token']
                
                if 'symbols' in config:
                    # Load symbols but keep the friendly name format
                    self.symbols = {}
                    for symbol in config['symbols']:
                        # If it's just a symbol string
                        if isinstance(symbol, str):
                            # Extract a simple name from the symbol
                            simple_name = symbol.split('|')[-1][-6:] if '|' in symbol else symbol
                            self.symbols[symbol] = simple_name
                        # If it's a dictionary with symbol and name
                        elif isinstance(symbol, dict) and 'symbol' in symbol and 'name' in symbol:
                            self.symbols[symbol['symbol']] = symbol['name']
                
                if 'settings' in config:
                    for key, value in config['settings'].items():
                        if key in self.settings:
                            self.settings[key] = value
                
                logger.info(f"Loaded configuration from {config_file}")
                return True
            except Exception as e:
                logger.error(f"Failed to load configuration: {e}")
                return False
        return False
    
    def save_config(self):
        """Save current configuration to file"""
        config_file = 'alerts_config.json'
        try:
            # Convert symbols dict to list for cleaner JSON
            symbols_list = [{"symbol": s, "name": n} for s, n in self.symbols.items()]
            
            config = {
                "access_token": self.access_token,
                "symbols": symbols_list,
                "settings": self.settings
            }
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            logger.info(f"Saved configuration to {config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def connect(self):
        """Connect to Upstox API"""
        try:
            import upstox_client
            
            # Get access token if not available
            if not self.access_token:
                self.access_token = input("Enter your Upstox access token: ")
            
            # Create configuration
            configuration = upstox_client.Configuration()
            configuration.access_token = self.access_token
            
            # Create API client
            api_client = upstox_client.ApiClient(configuration)
            
            # Verify connection with user profile
            user_api = upstox_client.UserApi(api_client)
            profile = user_api.get_profile(api_version='2.0')
            
            if profile and hasattr(profile, 'data'):
                user_name = profile.data.user_name
                logger.info(f"✅ Connected to Upstox - User: {user_name}")
                
                # Check for POA/DDPI status
                poa_status = getattr(profile.data, 'poa', False)
                logger.info(f"DDPI/POA Status: {'Enabled' if poa_status else 'Disabled'}")
                
                if not poa_status:
                    logger.warning("⚠️ DDPI is not enabled. You won't be able to place orders via API.")
                
                self.client = api_client
                return True
            
            logger.error("❌ Failed to verify connection")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to create Upstox client: {e}")
            return False
    
    def get_market_data(self):
        """Get market data for all symbols"""
        if not self.client:
            logger.error("Not connected to Upstox API")
            return False
        
        try:
            import upstox_client
            market_api = upstox_client.MarketQuoteApi(self.client)
            
            for symbol in self.symbols.keys():
                try:
                    # Try full market quote
                    result = market_api.get_full_market_quote(symbol=symbol, api_version='2.0')
                    
                    if result and hasattr(result, 'data'):
                        # Look for the data under the right key
                        for key in result.data.keys():
                            obj = result.data[key]
                            
                            # Get the last price
                            if hasattr(obj, 'last_price'):
                                price = obj.last_price
                                volume = getattr(obj, 'volume', 0)
                                open_price = getattr(obj, 'open_price', price)
                                high_price = getattr(obj, 'high_price', price)
                                low_price = getattr(obj, 'low_price', price)
                                close_price = getattr(obj, 'close_price', price)
                                
                                # Get friendly name
                                friendly_name = self.symbols[symbol]
                                
                                # Store previous price for comparison
                                prev_price = None
                                if symbol in self.market_data:
                                    prev_price = self.market_data[symbol]['price']
                                
                                # Update current price data
                                self.market_data[symbol] = {
                                    'price': price,
                                    'volume': volume,
                                    'open': open_price,
                                    'high': high_price,
                                    'low': low_price,
                                    'close': close_price,
                                    'timestamp': datetime.utcnow()
                                }
                                
                                # Initialize price history if needed
                                if symbol not in self.price_history:
                                    self.price_history[symbol] = []
                                
                                # Add to price history
                                self.price_history[symbol].append(price)
                                
                                # Keep history size in check
                                if len(self.price_history[symbol]) > self.settings["price_history_max"]:
                                    self.price_history[symbol] = self.price_history[symbol][-self.settings["price_history_max"]:]
                                
                                # Calculate change
                                if prev_price and prev_price > 0:
                                    change_pct = ((price / prev_price) - 1) * 100
                                    logger.info(f"{friendly_name} ({symbol}): ₹{price:.2f} ({change_pct:+.2f}%)")
                                else:
                                    logger.info(f"{friendly_name} ({symbol}): ₹{price:.2f}")
                                
                                break
                except Exception as e:
                    logger.error(f"Error getting market data for {symbol}: {e}")
            
            if not self.market_data:
                logger.error("Failed to get market data for any symbol")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to get market data: {e}")
            return False
    
    def generate_alerts(self):
        """Generate trading alerts based on price movements and technical indicators"""
        if not self.market_data:
            logger.error("No market data available")
            return []
        
        new_alerts = []
        
        for symbol, data in self.market_data.items():
            # Skip if no price history
            if symbol not in self.price_history or len(self.price_history[symbol]) < 2:
                continue
            
            current_price = data['price']
            previous_price = self.price_history[symbol][-2] if len(self.price_history[symbol]) > 1 else current_price
            
            # Skip if prices are identical
            if current_price == previous_price:
                continue
            
            # Get friendly name
            friendly_name = self.symbols[symbol]
            
            # Calculate percentage change
            change_pct = ((current_price / previous_price) - 1) * 100
            
            # Initialize technical indicators
            indicators = {}
            
            # Calculate technical indicators if enough data
            if len(self.price_history[symbol]) >= 14:
                # RSI
                indicators['rsi'] = TechnicalAnalysis.calculate_rsi(self.price_history[symbol])
                
                # MACD
                macd, signal, histogram = TechnicalAnalysis.calculate_macd(self.price_history[symbol])
                indicators['macd'] = macd
                indicators['macd_signal'] = signal
                indicators['macd_histogram'] = histogram
                
                # Moving Averages
                indicators['ma20'] = TechnicalAnalysis.moving_average(self.price_history[symbol], 20)
                indicators['ma50'] = TechnicalAnalysis.moving_average(self.price_history[symbol], 50)
                
                # Support/Resistance
                support, resistance = TechnicalAnalysis.support_resistance(self.price_history[symbol])
                indicators['support'] = support
                indicators['resistance'] = resistance
            
            # Check for price movement alerts
            alert_generated = False
            
            # 1. Price movement alerts
            if abs(change_pct) > self.settings["min_price_move_pct"]:
                action = "BUY" if change_pct > 0 else "SELL"
                reason = f"Price {'up' if change_pct > 0 else 'down'} {abs(change_pct):.2f}% - momentum signal"
                
                # Check notification cooldown
                if self._check_cooldown(symbol, "price_move"):
                    alert = self._create_alert(symbol, friendly_name, action, current_price, change_pct, reason, indicators)
                    new_alerts.append(alert)
                    alert_generated = True
            
            # 2. RSI alerts
            if 'rsi' in indicators:
                rsi = indicators['rsi']
                
                if rsi <= self.settings["rsi_oversold"]:
                    # Oversold condition - potential buy
                    if self._check_cooldown(symbol, "rsi_oversold"):
                        reason = f"RSI oversold at {rsi:.1f} - potential reversal"
                        alert = self._create_alert(symbol, friendly_name, "BUY", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
                
                elif rsi >= self.settings["rsi_overbought"]:
                    # Overbought condition - potential sell
                    if self._check_cooldown(symbol, "rsi_overbought"):
                        reason = f"RSI overbought at {rsi:.1f} - potential reversal"
                        alert = self._create_alert(symbol, friendly_name, "SELL", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
            
            # 3. Moving average crossover
            if 'ma20' in indicators and 'ma50' in indicators:
                ma20 = indicators['ma20']
                ma50 = indicators['ma50']
                
                # Get previous values if possible
                prev_ma20 = 0
                prev_ma50 = 0
                
                if len(self.price_history[symbol]) > 50:
                    prev_prices = self.price_history[symbol][:-1]  # All except the latest
                    prev_ma20 = TechnicalAnalysis.moving_average(prev_prices, 20)
                    prev_ma50 = TechnicalAnalysis.moving_average(prev_prices, 50)
                
                # Check for crossover (current vs previous state)
                if prev_ma20 < prev_ma50 and ma20 > ma50:
                    # Bullish crossover (20MA crosses above 50MA)
                    if self._check_cooldown(symbol, "ma_crossover"):
                        reason = f"Bullish crossover: 20MA crossed above 50MA"
                        alert = self._create_alert(symbol, friendly_name, "BUY", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
                
                elif prev_ma20 > prev_ma50 and ma20 < ma50:
                    # Bearish crossover (20MA crosses below 50MA)
                    if self._check_cooldown(symbol, "ma_crossover"):
                        reason = f"Bearish crossover: 20MA crossed below 50MA"
                        alert = self._create_alert(symbol, friendly_name, "SELL", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
            
            # 4. Support/Resistance tests
            if 'support' in indicators and 'resistance' in indicators:
                support = indicators['support']
                resistance = indicators['resistance']
                
                # Price testing support - potential buy
                if abs(current_price - support) / support < 0.01:  # Within 1% of support
                    if self._check_cooldown(symbol, "support_test"):
                        reason = f"Price testing support at ₹{support:.2f}"
                        alert = self._create_alert(symbol, friendly_name, "BUY", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
                
                # Price testing resistance - potential sell
                elif abs(current_price - resistance) / resistance < 0.01:  # Within 1% of resistance
                    if self._check_cooldown(symbol, "resistance_test"):
                        reason = f"Price testing resistance at ₹{resistance:.2f}"
                        alert = self._create_alert(symbol, friendly_name, "SELL", current_price, change_pct, reason, indicators)
                        new_alerts.append(alert)
                        alert_generated = True
            
            # Show notification if enabled
            if alert_generated and self.settings["enable_desktop_notifications"]:
                self._show_notification(friendly_name, current_price, change_pct)
        
        # Add all new alerts to the master list
        self.alerts.extend(new_alerts)
        
        return new_alerts
    
    def _create_alert(self, symbol, friendly_name, action, price, change_pct, reason, indicators=None):
        """Create a structured alert"""
        alert = {
            'symbol': symbol,
            'name': friendly_name,
            'action': action,
            'price': price,
            'change_pct': change_pct,
            'reason': reason,
            'timestamp': datetime.utcnow()
        }
        
        # Add indicators if available
        if indicators:
            alert['indicators'] = indicators
        
        return alert
    
    def _check_cooldown(self, symbol, alert_type):
        """Check if enough time has passed since last alert of this type"""
        cooldown_key = f"{symbol}_{alert_type}"
        
        # Check if we've sent this alert type recently
        if cooldown_key in self.last_notification_time:
            last_time = self.last_notification_time[cooldown_key]
            elapsed = (datetime.utcnow() - last_time).total_seconds()
            
            # If not enough time has passed, skip this alert
            if elapsed < self.settings["notification_cooldown"]:
                return False
        
        # Update the last notification time for this alert type
        self.last_notification_time[cooldown_key] = datetime.utcnow()
        return True
    
    def _show_notification(self, stock_name, price, change_pct):
        """Show desktop notification"""
        try:
            # Play sound if enabled
            if self.settings["alert_sound"]:
                self._play_alert_sound()
            
            # Show desktop notification
            title = f"Upstox Alert: {stock_name}"
            message = f"₹{price:.2f} ({change_pct:+.2f}%)"
            
            # Try platform-specific notification methods
            system = platform.system()
            
            if system == "Windows":
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(title, message, duration=5, threaded=True)
                
            elif system == "Darwin":  # macOS
                os.system(f"""osascript -e 'display notification "{message}" with title "{title}"'""")
                
            elif system == "Linux":
                os.system(f"""notify-send "{title}" "{message}" """)
                
            else:
                # Fallback for other systems - just log it
                logger.info(f"NOTIFICATION: {title} - {message}")
                
        except Exception as e:
            logger.error(f"Failed to show notification: {e}")
    
    def _play_alert_sound(self):
        """Play an alert sound"""
        try:
            system = platform.system()
            
            if system == "Windows":
                import winsound
                winsound.Beep(1000, 500)  # Frequency 1000Hz, duration 500ms
                
            elif system == "Darwin":  # macOS
                os.system("afplay /System/Library/Sounds/Ping.aiff")
                
            elif system == "Linux":
                os.system("paplay /usr/share/sounds/freedesktop/stereo/complete.oga")
                
        except Exception as e:
            logger.debug(f"Failed to play alert sound: {e}")
    
    def open_web_trade(self, symbol):
        """Open web browser to trade the symbol"""
        try:
            # Extract clean symbol
            clean_symbol = symbol.split('|')[-1] if '|' in symbol else symbol
            
            # Open Upstox website
            url = f"https://upstox.com/markets/stocks/{clean_symbol}"
            webbrowser.open(url)
            logger.info(f"Opening trade page for {symbol}")
            
            return True
        except Exception as e:
            logger.error(f"Failed to open web trade: {e}")
            return False
    
    def run(self):
        """Run the alerts generator"""
        print("\n" + "="*60)
        print("UPSTOX TRADING ALERTS GENERATOR")
        print(f"For: SOUROYAL123 | Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        print("="*60)
        
        # Display DDPI warning
        print("\n⚠️ IMPORTANT: Your account likely has DDPI disabled")
        print("You need to contact Upstox to enable DDPI (formerly POA) for API trading.")
        print("Until then, this tool will generate alerts only.\n")
        
        # Connect to Upstox
        if not self.connect():
            print("Failed to connect to Upstox API. Exiting.")
            return
        
        # Initial market data
        print("\nGetting initial market data...")
        if not self.get_market_data():
            print("Failed to get initial market data. Exiting.")
            return
        
        # Main menu
        self.run_menu()
    
    def run_menu(self):
        """Run the interactive menu"""
        cycle = 0
        monitoring = False
        monitor_thread = None
        
        def monitor_loop():
            nonlocal cycle
            while monitoring:
                cycle += 1
                print(f"\n----- Cycle {cycle} -----")
                
                # Update market data
                self.get_market_data()
                
                # Generate alerts
                alerts = self.generate_alerts()
                
                if alerts:
                    print(f"⚠️ {len(alerts)} new alerts generated!")
                    
                    for alert in alerts:
                        print(f"\n🔔 ALERT: {alert['action']} {alert['name']} @ ₹{alert['price']:.2f}")
                        print(f"   Reason: {alert['reason']}")
                        print(f"   Time: {alert['timestamp'].strftime('%H:%M:%S')}")
                        print(f"   ➡️ Execute this trade on Upstox website/app")
                
                # Wait before next cycle
                for i in range(20):
                    if not monitoring:
                        break
                    time.sleep(1)
        
        while True:
            print("\n" + "="*60)
            print("UPSTOX ALERTS SYSTEM - MAIN MENU")
            print("="*60)
            print(f"Monitoring Status: {'ACTIVE' if monitoring else 'STOPPED'}")
            print(f"Total Alerts: {len(self.alerts)}")
            print("="*60)
            print("1. Start/Stop Monitoring")
            print("2. View Market Data")
            print("3. View Recent Alerts")
            print("4. Open Web Trading Page")
            print("5. Settings")
            print("6. Exit")
            
            try:
                choice = input("\nEnter your choice (1-6): ").strip()
                
                if choice == '1':
                    if monitoring:
                        monitoring = False
                        print("Stopping monitoring...")
                        if monitor_thread:
                            monitor_thread.join(timeout=2)
                        print("Monitoring stopped.")
                    else:
                        monitoring = True
                        print("Starting monitoring...")
                        monitor_thread = threading.Thread(target=monitor_loop)
                        monitor_thread.daemon = True
                        monitor_thread.start()
                        print("Monitoring started! Alerts will appear automatically.")
                
                elif choice == '2':
                    self.view_market_data()
                
                elif choice == '3':
                    self.view_alerts()
                
                elif choice == '4':
                    self.select_web_trading()
                
                elif choice == '5':
                    self.edit_settings()
                
                elif choice == '6':
                    if monitoring:
                        monitoring = False
                        if monitor_thread:
                            monitor_thread.join(timeout=1)
                    print("\nExiting. Thank you for using Upstox Alerts System.")
                    break
                    
                else:
                    print("Invalid choice. Please try again.")
                    
            except KeyboardInterrupt:
                if monitoring:
                    monitoring = False
                    if monitor_thread:
                        monitor_thread.join(timeout=1)
                print("\nExiting due to user interrupt.")
                break
                
            except Exception as e:
                print(f"Error: {e}")
    
    def view_market_data(self):
        """View current market data"""
        print("\n" + "="*60)
        print("CURRENT MARKET DATA")
        print("="*60)
        
        # Refresh market data
        print("Refreshing market data...")
        self.get_market_data()
        
        if not self.market_data:
            print("No market data available.")
            return
        
        print("\nCurrent Prices:")
        
        # Sort by symbol name for consistency
        for symbol in sorted(self.market_data.keys()):
            data = self.market_data[symbol]
            name = self.symbols[symbol]
            price = data['price']
            
            # Calculate change from previous close if available
            change_str = ""
            if 'close' in data and data['close'] > 0:
                change_pct = ((price / data['close']) - 1) * 100
                change_str = f" ({change_pct:+.2f}%)"
            
            print(f"- {name} ({symbol}): ₹{price:.2f}{change_str}")
            
            # Print technical indicators if available
            if symbol in self.price_history and len(self.price_history[symbol]) >= 14:
                rsi = TechnicalAnalysis.calculate_rsi(self.price_history[symbol])
                ma20 = TechnicalAnalysis.moving_average(self.price_history[symbol], 20)
                
                # Color coding for RSI
                rsi_status = "NEUTRAL"
                if rsi >= 70:
                    rsi_status = "OVERBOUGHT"
                elif rsi <= 30:
                    rsi_status = "OVERSOLD"
                
                print(f"  RSI: {rsi:.1f} ({rsi_status}), MA20: ₹{ma20:.2f}")
        
        input("\nPress Enter to return to menu...")
    
    def view_alerts(self):
        """View recent alerts"""
        print("\n" + "="*60)
        print("RECENT ALERTS")
        print("="*60)
        
        if not self.alerts:
            print("No alerts have been generated yet.")
            return
        
        # Show the 10 most recent alerts
        recent_alerts = self.alerts[-10:]
        
        for i, alert in enumerate(reversed(recent_alerts), 1):
            symbol = alert['symbol']
            name = alert.get('name', self.symbols.get(symbol, symbol))
            action = alert['action']
            price = alert['price']
            reason = alert['reason']
            timestamp = alert['timestamp']
            
            print(f"\n{i}. {action} {name} @ ₹{price:.2f}")
            print(f"   Symbol: {symbol}")
            print(f"   Reason: {reason}")
            print(f"   Time: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Show indicators if available
            if 'indicators' in alert:
                indicators = alert['indicators']
                if 'rsi' in indicators:
                    print(f"   RSI: {indicators['rsi']:.1f}")
                if 'ma20' in indicators and 'ma50' in indicators:
                    print(f"   MA20: ₹{indicators['ma20']:.2f}, MA50: ₹{indicators['ma50']:.2f}")
        
        # Offer to open web trading for selected alert
        print("\nOptions:")
        print("1. Return to menu")
        print("2. Open web trading page for an alert")
        
        try:
            choice = input("\nEnter your choice (1-2): ").strip()
            
            if choice == '2':
                alert_num = input("Enter alert number to trade: ").strip()
                try:
                    alert_idx = int(alert_num) - 1
                    if 0 <= alert_idx < len(recent_alerts):
                        alert = list(reversed(recent_alerts))[alert_idx]
                        self.open_web_trade(alert['symbol'])
                    else:
                        print("Invalid alert number.")
                except ValueError:
                    print("Please enter a valid number.")
        except Exception as e:
            print(f"Error: {e}")
    
    def select_web_trading(self):
        """Select a symbol to open web trading"""
        print("\n" + "="*60)
        print("OPEN WEB TRADING")
        print("="*60)
        
        if not self.market_data:
            print("No market data available. Refreshing...")
            self.get_market_data()
        
        if not self.market_data:
            print("Failed to get market data.")
            return
        
        print("\nSelect a symbol to trade:")
        
        # Show numbered list of symbols
        symbols_list = sorted(self.market_data.keys())
        for i, symbol in enumerate(symbols_list, 1):
            name = self.symbols[symbol]
            price = self.market_data[symbol]['price']
            print(f"{i}. {name} ({symbol}) - ₹{price:.2f}")
        
        print(f"{len(symbols_list) + 1}. Return to menu")
        
        try:
            choice = input("\nEnter your choice: ").strip()
            idx = int(choice) - 1
            
            if 0 <= idx < len(symbols_list):
                symbol = symbols_list[idx]
                self.open_web_trade(symbol)
            elif idx == len(symbols_list):
                return  # Return to menu
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(f"Error: {e}")
    
    def edit_settings(self):
        """Edit alert settings"""
        print("\n" + "="*60)
        print("ALERT SETTINGS")
        print("="*60)
        
        print("\nCurrent Settings:")
        
        # Show numbered list of settings
        settings_list = []
        for key, value in self.settings.items():
            settings_list.append((key, value))
            print(f"{len(settings_list)}. {key} = {value}")
        
        print(f"{len(settings_list) + 1}. Return to menu")
        
        try:
            choice = input("\nEnter setting number to change: ").strip()
            idx = int(choice) - 1
            
            if 0 <= idx < len(settings_list):
                key, current_value = settings_list[idx]
                
                # Handle boolean settings differently
                if isinstance(current_value, bool):
                    new_value = not current_value
                    print(f"Changed {key} from {current_value} to {new_value}")
                else:
                    # For numeric settings
                    try:
                        new_value_str = input(f"Enter new value for {key} (current: {current_value}): ").strip()
                        
                        # Convert to appropriate type
                        if isinstance(current_value, int):
                            new_value = int(new_value_str)
                        elif isinstance(current_value, float):
                            new_value = float(new_value_str)
                        else:
                            new_value = new_value_str
                        
                        print(f"Changed {key} from {current_value} to {new_value}")
                    except ValueError:
                        print("Invalid value. Setting unchanged.")
                        return
                
                # Update the setting
                self.settings[key] = new_value
                
                # Save settings to config file
                self.save_config()
                
            elif idx == len(settings_list):
                return  # Return to menu
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    alerts = UpstoxAlerts()
    alerts.run()