class BaseClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret

    def authenticate(self):
        raise NotImplementedError("Subclasses should implement this method.")

    def get_account_info(self):
        raise NotImplementedError("Subclasses should implement this method.")

    def place_order(self, symbol: str, quantity: int, order_type: str, price: float = None):
        raise NotImplementedError("Subclasses should implement this method.")

    def get_market_data(self, symbol: str):
        raise NotImplementedError("Subclasses should implement this method.")