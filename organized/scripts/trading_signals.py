import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_signals.log"),
        logging.StreamHandler()
    ]
)

# Constants
PRICES_FILE = "current_prices.json"
HISTORY_FILE = "price_history.json"
SIGNALS_FILE = "trading_signals.json"

# Signal parameters
RSI_PERIOD = 14
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30

def load_prices():
    """Load current prices"""
    try:
        with open(PRICES_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Failed to load prices: {e}")
        return {}

def load_history():
    """Load price history"""
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        if "No such file" in str(e):
            return {}  # New file will be created
        logging.error(f"Failed to load history: {e}")
        return {}

def save_history(history):
    """Save price history"""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        logging.error(f"Failed to save history: {e}")

def save_signals(signals):
    """Save trading signals"""
    try:
        with open(SIGNALS_FILE, 'w') as f:
            json.dump(signals, f, indent=2)
    except Exception as e:
        logging.error(f"Failed to save signals: {e}")

def update_price_history(history, current_prices):
    """Update price history with current prices"""
    timestamp = datetime.now().isoformat()
    
    for symbol, price in current_prices.items():
        if price == "Price Unavailable" or not isinstance(price, (int, float)):
            continue
            
        if symbol not in history:
            history[symbol] = {"timestamps": [], "prices": []}
        
        history[symbol]["timestamps"].append(timestamp)
        history[symbol]["prices"].append(float(price))
        
        # Keep only last 100 data points
        if len(history[symbol]["timestamps"]) > 100:
            history[symbol]["timestamps"] = history[symbol]["timestamps"][-100:]
            history[symbol]["prices"] = history[symbol]["prices"][-100:]
    
    return history

def calculate_rsi(prices, period=14):
    """Calculate Relative Strength Index"""
    if len(prices) < period + 1:
        return None  # Not enough data
        
    # Calculate price changes
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    
    # Separate gains and losses
    gains = [delta if delta > 0 else 0 for delta in deltas]
    losses = [-delta if delta < 0 else 0 for delta in deltas]
    
    # Calculate average gain and loss
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    
    # Calculate subsequent average gains and losses
    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    
    # Calculate RS and RSI
    if avg_loss == 0:
        return 100  # No losses, RSI is 100
        
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return round(rsi, 2)

def generate_signals(history):
    """Generate trading signals based on indicators"""
    signals = {}
    
    for symbol, data in history.items():
        prices = data["prices"]
        
        if len(prices) < RSI_PERIOD + 1:
            continue  # Not enough data
            
        # Calculate RSI
        rsi = calculate_rsi(prices, RSI_PERIOD)
        
        # Simple moving averages
        if len(prices) >= 20:
            sma20 = sum(prices[-20:]) / 20
        else:
            sma20 = None
            
        if len(prices) >= 50:
            sma50 = sum(prices[-50:]) / 50
        else:
            sma50 = None
        
        # Current price
        current_price = prices[-1]
        
        # Generate signals
        signal = "HOLD"
        reason = []
        
        # RSI signals
        if rsi is not None:
            if rsi < RSI_OVERSOLD:
                signal = "BUY"
                reason.append(f"RSI oversold ({rsi})")
            elif rsi > RSI_OVERBOUGHT:
                signal = "SELL"
                reason.append(f"RSI overbought ({rsi})")
        
        # Moving average crossover
        if sma20 is not None and sma50 is not None:
            if sma20 > sma50 and prices[-2] < prices[-1]:
                if signal != "SELL":  # Don't override RSI sell signal
                    signal = "BUY"
                    reason.append("SMA20 above SMA50 with upward momentum")
            elif sma20 < sma50 and prices[-2] > prices[-1]:
                if signal != "BUY":  # Don't override RSI buy signal
                    signal = "SELL"
                    reason.append("SMA20 below SMA50 with downward momentum")
        
        # Store signal info
        signals[symbol] = {
            "signal": signal,
            "price": current_price,
            "rsi": rsi,
            "sma20": sma20,
            "sma50": sma50,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
    
    return signals

def main():
    logging.info(f"=== Trading Signal Generator Started at {datetime.now()} ===")
    
    # Load data
    current_prices = load_prices()
    history = load_history()
    
    if not current_prices:
        logging.error("No current prices available")
        return
    
    # Update price history
    history = update_price_history(history, current_prices)
    save_history(history)
    
    # Generate signals
    signals = generate_signals(history)
    
    # Log signals
    for symbol, data in signals.items():
        signal_str = f"{symbol}: {data['signal']}"
        if data['reason']:
            signal_str += f" - {', '.join(data['reason'])}"
        logging.info(signal_str)
    
    # Save signals
    save_signals(signals)
    
    logging.info(f"=== Trading Signal Generator Ended at {datetime.now()} ===")

if __name__ == "__main__":
    main()