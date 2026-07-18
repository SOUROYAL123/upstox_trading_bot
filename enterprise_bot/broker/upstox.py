"""Upstox v2 REST client and live broker adapter.

Covers the endpoints the bot needs: OAuth token exchange, LTP/full quotes,
historical + intraday candles, order placement, positions and funds.  All
requests go through one session with retry + exponential backoff and simple
client-side rate limiting.
"""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime

import requests

from ..models import Candle, Order

log = logging.getLogger(__name__)

BASE_URL = "https://api.upstox.com/v2"


class UpstoxError(Exception):
    pass


class UpstoxClient:
    def __init__(self, access_token: str, max_retries: int = 3, min_interval: float = 0.25):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            }
        )
        self.max_retries = max_retries
        self.min_interval = min_interval
        self._lock = threading.Lock()
        self._last_request = 0.0

    # ------------------------------------------------------------------ auth
    @staticmethod
    def exchange_code_for_token(
        api_key: str, api_secret: str, redirect_uri: str, auth_code: str
    ) -> str:
        """Exchange an OAuth authorization code for an access token."""
        resp = requests.post(
            f"{BASE_URL}/login/authorization/token",
            data={
                "code": auth_code,
                "client_id": api_key,
                "client_secret": api_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
            headers={"Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        token = resp.json().get("access_token")
        if not token:
            raise UpstoxError(f"No access_token in response: {resp.text[:200]}")
        return token

    @staticmethod
    def login_url(api_key: str, redirect_uri: str) -> str:
        return (
            f"{BASE_URL}/login/authorization/dialog"
            f"?response_type=code&client_id={api_key}&redirect_uri={redirect_uri}"
        )

    # ------------------------------------------------------------- plumbing
    def _request(self, method: str, path: str, **kwargs) -> dict:
        url = f"{BASE_URL}{path}"
        backoff = 1.0
        for attempt in range(1, self.max_retries + 1):
            with self._lock:
                wait = self.min_interval - (time.monotonic() - self._last_request)
                if wait > 0:
                    time.sleep(wait)
                self._last_request = time.monotonic()
            try:
                resp = self.session.request(method, url, timeout=30, **kwargs)
                if resp.status_code == 429 or resp.status_code >= 500:
                    raise UpstoxError(f"HTTP {resp.status_code}: {resp.text[:200]}")
                if resp.status_code == 401:
                    raise UpstoxError(
                        "401 Unauthorized - access token expired or invalid. "
                        "Upstox tokens expire daily; regenerate via the login flow."
                    )
                resp.raise_for_status()
                body = resp.json()
                if body.get("status") == "error":
                    raise UpstoxError(str(body.get("errors", body))[:300])
                return body
            except (requests.RequestException, UpstoxError) as exc:
                if "401" in str(exc) or attempt == self.max_retries:
                    raise
                log.warning("Upstox request failed (attempt %d/%d): %s", attempt, self.max_retries, exc)
                time.sleep(backoff)
                backoff *= 2
        raise UpstoxError("unreachable")

    # -------------------------------------------------------------- quotes
    def ltp(self, instrument_keys: list[str]) -> dict[str, float]:
        """LTP per instrument key. Batches of up to 500 keys."""
        out: dict[str, float] = {}
        for i in range(0, len(instrument_keys), 500):
            batch = instrument_keys[i : i + 500]
            body = self._request(
                "GET", "/market-quote/ltp", params={"instrument_key": ",".join(batch)}
            )
            for item in body.get("data", {}).values():
                key = item.get("instrument_token")
                if key:
                    out[key] = float(item.get("last_price", 0.0))
        return out

    # ------------------------------------------------------------- candles
    @staticmethod
    def _parse_candles(body: dict) -> list[Candle]:
        candles = []
        for row in body.get("data", {}).get("candles", []):
            # [timestamp, open, high, low, close, volume, oi]
            ts = datetime.fromisoformat(row[0])
            candles.append(
                Candle(ts=ts, open=float(row[1]), high=float(row[2]),
                       low=float(row[3]), close=float(row[4]), volume=float(row[5]))
            )
        candles.sort(key=lambda c: c.ts)  # API returns newest first
        return candles

    def intraday_candles(self, instrument_key: str, interval: str = "1minute") -> list[Candle]:
        body = self._request(
            "GET", f"/historical-candle/intraday/{instrument_key}/{interval}"
        )
        return self._parse_candles(body)

    def historical_candles(
        self, instrument_key: str, interval: str, from_date: str, to_date: str
    ) -> list[Candle]:
        """interval: 1minute | 30minute | day | week | month; dates YYYY-MM-DD."""
        body = self._request(
            "GET",
            f"/historical-candle/{instrument_key}/{interval}/{to_date}/{from_date}",
        )
        return self._parse_candles(body)

    # -------------------------------------------------------------- orders
    def place_order(
        self,
        instrument_key: str,
        side: str,
        quantity: int,
        order_type: str = "MARKET",
        price: float = 0.0,
        trigger_price: float = 0.0,
        product: str = "I",
        tag: str = "entbot",
    ) -> str:
        payload = {
            "quantity": quantity,
            "product": product,  # I = intraday
            "validity": "DAY",
            "price": price,
            "tag": tag,
            "instrument_token": instrument_key,
            "order_type": order_type,
            "transaction_type": side,
            "disclosed_quantity": 0,
            "trigger_price": trigger_price,
            "is_amo": False,
        }
        body = self._request("POST", "/order/place", json=payload)
        return body.get("data", {}).get("order_id", "")

    def order_details(self, order_id: str) -> dict:
        body = self._request("GET", "/order/details", params={"order_id": order_id})
        return body.get("data", {})

    def cancel_order(self, order_id: str) -> None:
        self._request("DELETE", "/order/cancel", params={"order_id": order_id})

    # ------------------------------------------------------ account state
    def positions(self) -> list[dict]:
        body = self._request("GET", "/portfolio/short-term-positions")
        return body.get("data", [])

    def funds(self) -> float:
        body = self._request("GET", "/user/get-funds-and-margin", params={"segment": "SEC"})
        equity = body.get("data", {}).get("equity", {})
        return float(equity.get("available_margin", 0.0))

    def profile(self) -> dict:
        body = self._request("GET", "/user/profile")
        return body.get("data", {})


class UpstoxBroker:
    """BrokerBase adapter over UpstoxClient for live trading."""

    def __init__(self, client: UpstoxClient):
        self.client = client

    def get_ltp(self, instrument_keys: list[str]) -> dict[str, float]:
        return self.client.ltp(instrument_keys)

    def place_market_order(self, order: Order, instrument_key: str) -> Order:
        order_id = self.client.place_order(
            instrument_key=instrument_key,
            side=order.side.value,
            quantity=order.quantity,
            order_type="MARKET",
            tag=order.tag or "entbot",
        )
        order.order_id = order_id
        # poll briefly for the fill price
        for _ in range(10):
            detail = self.client.order_details(order_id)
            status = detail.get("status", "").lower()
            if status == "complete":
                order.status = "FILLED"
                order.filled_price = float(detail.get("average_price", 0.0))
                return order
            if status in ("rejected", "cancelled"):
                order.status = status.upper()
                log.error("Order %s %s: %s", order_id, status, detail.get("status_message"))
                return order
            time.sleep(0.5)
        order.status = "OPEN"
        return order

    def get_available_margin(self) -> float:
        return self.client.funds()
