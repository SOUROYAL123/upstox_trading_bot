class BaseStrategy:
    def __init__(self, config):
        self.config = config

    def generate_signals(self, market_data):
        raise NotImplementedError("This method should be overridden by subclasses.")

    def execute_trade(self, signal):
        raise NotImplementedError("This method should be overridden by subclasses.")

    def update_market_data(self, market_data):
        raise NotImplementedError("This method should be overridden by subclasses.")

    def log_trade(self, signal, result):
        raise NotImplementedError("This method should be overridden by subclasses.")