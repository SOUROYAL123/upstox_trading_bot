from datetime import datetime
import requests
import json
import os

class ZerodhaClient:
    def __init__(self):
        self.api_key = os.getenv("ZERODHA_API_KEY")
        self.api_secret = os.getenv("ZERODHA_API_SECRET")
        self.access_token = None
        self.base_url = "https://api.kite.trade"
        self.session = requests.Session()
        self.session.headers.update({"X-Kite-Version": "3"})

    def authenticate(self, request_token):
        """Authenticate with Zerodha and get access token."""
        url = f"{self.base_url}/session/token"
        data = {
            "api_key": self.api_key,
            "request_token": request_token,
            "grant_type": "authorization_code"
        }
        response = self.session.post(url, data=data)
        if response.status_code == 200:
            self.access_token = response.json().get("access_token")
            self.session.headers.update({"Authorization": f"token {self.api_key}:{self.access_token}"})
            print("Authentication successful.")
        else:
            print("Authentication failed:", response.json())

    def get_market_data(self, symbol):
        """Fetch market data for a given symbol."""
        url = f"{self.base_url}/quote"
        params = {"i": symbol}
        response = self.session.get(url, params=params)
        if response.status_code == 200:
            return response.json()
        else:
            print("Failed to fetch market data:", response.json())
            return None

    def place_order(self, order_type, symbol, quantity, price):
        """Place an order with Zerodha."""
        url = f"{self.base_url}/orders"
        order_data = {
            "tradingsymbol": symbol,
            "exchange": "NSE",
            "transaction_type": order_type,
            "quantity": quantity,
            "order_type": "LIMIT",
            "price": price,
            "product": "MIS"
        }
        response = self.session.post(url, json=order_data)
        if response.status_code == 200:
            print("Order placed successfully:", response.json())
            return response.json()
        else:
            print("Failed to place order:", response.json())
            return None

    def get_order_status(self, order_id):
        """Get the status of a specific order."""
        url = f"{self.base_url}/orders/{order_id}"
        response = self.session.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            print("Failed to fetch order status:", response.json())
            return None

    def logout(self):
        """Logout from the Zerodha session."""
        self.access_token = None
        print("Logged out successfully.")