class Settings:
    def __init__(self):
        # Trading Parameters
        self.target_symbols = [
            'RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN',
            'BHARTIARTL', 'ITC', 'KOTAKBANK', 'LT', 'HINDUNILVR', 'AXISBANK'
        ]
        self.max_positions = 10
        self.position_size_percent = 5.0
        self.cycle_interval_sec = 15  # Time interval for trading cycles
        self.trading_mode = "live"  # Set to "live" for live trading
        
        # Risk Management
        self.max_portfolio_risk = 2.0
        self.default_stop_loss_percent = 5.0
        self.default_take_profit_percent = 15.0
        
        # Technical Analysis Settings
        self.rsi_oversold = 35
        self.rsi_overbought = 65
        self.min_confidence = 0.25  # Minimum confidence for signals
        
        # Logging Settings
        self.log_level = "INFO"

    def display_settings(self):
        print("Current Trading Settings:")
        print(f"Target Symbols: {self.target_symbols}")
        print(f"Max Positions: {self.max_positions}")
        print(f"Position Size Percent: {self.position_size_percent}%")
        print(f"Cycle Interval: {self.cycle_interval_sec}s")
        print(f"Trading Mode: {self.trading_mode}")
        print(f"Max Portfolio Risk: {self.max_portfolio_risk}%")
        print(f"Default Stop Loss: {self.default_stop_loss_percent}%")
        print(f"Default Take Profit: {self.default_take_profit_percent}%")
        print(f"RSI Oversold Level: {self.rsi_oversold}")
        print(f"RSI Overbought Level: {self.rsi_overbought}")
        print(f"Minimum Confidence: {self.min_confidence}")
        print(f"Log Level: {self.log_level}")