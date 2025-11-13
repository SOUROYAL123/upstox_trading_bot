from datetime import datetime
import requests

class MarketDataFetcher:
    def __init__(self, api_client):
        self.api_client = api_client

    def fetch_market_data(self, symbols):
        """Fetch market data for the given symbols."""
        market_data = {}
        for symbol in symbols:
            data = self.api_client.get_market_data(symbol)
            if data:
                market_data[symbol] = self.process_data(data)
        return market_data

    def process_data(self, data):
        """Process raw market data into a structured format."""
        return {
            'symbol': data['symbol'],
            'last_price': data['last_price'],
            'change_percent': data['change_percent'],
            'volume': data['volume'],
            'high': data['high'],
            'low': data['low'],
            'open': data['open'],
            'prev_close': data['prev_close'],
            'timestamp': datetime.now()
        }