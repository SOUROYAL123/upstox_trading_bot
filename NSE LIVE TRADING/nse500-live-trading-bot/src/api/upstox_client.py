from datetime import datetime
import requests
import json
import os

class UpstoxClient:
    def __init__(self):
        self.api_key = os.getenv("UPSTOX_API_KEY")
        self.api_secret = os.getenv("UPSTOX_API_SECRET")
        self.redirect_uri = os.getenv("UPSTOX_REDIRECT_URI")
        self.access_token = None
        self.refresh_token = None
        self.expires_at = None

    def authenticate(self):
        # Implement the authentication flow to get the access token
        auth_url = f"https://api.upstox.com/index/authorize?apiKey={self.api_key}&redirect_uri={self.redirect_uri}&response_type=code"
        print(f"Please visit this URL to authorize: {auth_url}")
        authorization_code = input("Enter the authorization code: ")

        token_url = "https://api.upstox.com/index/token"
        payload = {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "grant_type": "authorization_code",
            "redirect_uri": self.redirect_uri,
            "code": authorization_code
        }

        response = requests.post(token_url, data=payload)
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access_token']
            self.refresh_token = token_data['refresh_token']
            self.expires_at = datetime.now().timestamp() + token_data['expires_in']
            print("Authentication successful!")
        else:
            print("Authentication failed:", response.text)

    def refresh_access_token(self):
        if self.refresh_token is None:
            print("No refresh token available.")
            return

        token_url = "https://api.upstox.com/index/token"
        payload = {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token
        }

        response = requests.post(token_url, data=payload)
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access_token']
            self.expires_at = datetime.now().timestamp() + token_data['expires_in']
            print("Access token refreshed successfully!")
        else:
            print("Failed to refresh access token:", response.text)

    def get_market_data(self, symbol):
        if self.access_token is None or datetime.now().timestamp() >= self.expires_at:
            self.refresh_access_token()

        market_data_url = f"https://api.upstox.com/live/marketdata/{symbol}"
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        response = requests.get(market_data_url, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            print("Failed to fetch market data:", response.text)
            return None

    def place_order(self, order_details):
        if self.access_token is None or datetime.now().timestamp() >= self.expires_at:
            self.refresh_access_token()

        order_url = "https://api.upstox.com/orders"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

        response = requests.post(order_url, headers=headers, data=json.dumps(order_details))
        if response.status_code == 200:
            return response.json()
        else:
            print("Failed to place order:", response.text)
            return None

    def get_account_balance(self):
        if self.access_token is None or datetime.now().timestamp() >= self.expires_at:
            self.refresh_access_token()

        balance_url = "https://api.upstox.com/accounts/balance"
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        response = requests.get(balance_url, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            print("Failed to fetch account balance:", response.text)
            return None