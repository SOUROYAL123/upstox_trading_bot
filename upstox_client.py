import os, requests
from datetime import datetime

class UpstoxLiveAPIClient:
    def __init__(self):
        self.key = os.getenv("UPSTOX_API_KEY")
        self.token = os.getenv("UPSTOX_ACCESS_TOKEN")
        self.base = "https://api.upstox.com/v2"
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def place_live_order(self, symbol, action, quantity, order_type):
        order = {
            "symbol": symbol,
            "qty": quantity,
            "side": action.value.lower(),
            "type": order_type.value.lower(),
            "product": "MIS",
            "price": 0,
            "duration": "DAY"
        }
        r = requests.post(f"{self.base}/order/place", headers=self.headers, json=order)
        if r.status_code == 200:
            return type("Order", (), {
                "status": "COMPLETED",
                "filled_quantity": quantity,
                "average_price": 0
            })
        return type("Order", (), {"status": "FAILED", "error": r.text})
