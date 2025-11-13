class Trade:
    def __init__(self, symbol: str, action: str, quantity: int, price: float, timestamp: str):
        self.symbol = symbol
        self.action = action  # BUY or SELL
        self.quantity = quantity
        self.price = price
        self.timestamp = timestamp

class MarketData:
    def __init__(self, symbol: str, last_price: float, volume: int, change_percent: float):
        self.symbol = symbol
        self.last_price = last_price
        self.volume = volume
        self.change_percent = change_percent

class Signal:
    def __init__(self, symbol: str, action: str, confidence: float, entry_price: float, quantity: int):
        self.symbol = symbol
        self.action = action  # BUY or SELL
        self.confidence = confidence
        self.entry_price = entry_price
        self.quantity = quantity
        self.timestamp = datetime.now().isoformat()  # Automatically set the timestamp to now

class TechnicalIndicators:
    def __init__(self, symbol: str, rsi: float = 50.0, sma_20: float = 0.0, sma_50: float = 0.0):
        self.symbol = symbol
        self.rsi = rsi
        self.sma_20 = sma_20
        self.sma_50 = sma_50
        self.volatility = 0.0  # Placeholder for volatility calculation

    def calculate_volatility(self, high: float, low: float, prev_close: float):
        if high == low:
            self.volatility = 0.0
        else:
            self.volatility = ((high - low) / prev_close) * 100
