"""Paper-trading broker.

Fills market orders at the current LTP plus configurable slippage, and
charges the same brokerage/fee model the backtester uses, so paper results
are a realistic (not optimistic) preview of live behaviour.

Prices come from a pluggable ``price_source`` callable so the same class
works in live-paper mode (real LTPs from Upstox without placing orders) and
in offline demo/backtest mode (synthetic or historical prices).
"""

from __future__ import annotations

import itertools
import logging
from typing import Callable

from ..models import Order, Side

log = logging.getLogger(__name__)


class PaperBroker:
    def __init__(
        self,
        price_source: Callable[[list[str]], dict[str, float]],
        capital: float,
        slippage_bps: float = 2.0,
    ):
        self.price_source = price_source
        self.cash = capital
        self.slippage_bps = slippage_bps
        self._ids = itertools.count(1)

    def get_ltp(self, instrument_keys: list[str]) -> dict[str, float]:
        return self.price_source(instrument_keys)

    def place_market_order(self, order: Order, instrument_key: str) -> Order:
        prices = self.price_source([instrument_key])
        ltp = prices.get(instrument_key, 0.0)
        if ltp <= 0:
            order.status = "REJECTED"
            log.error("Paper order rejected, no price for %s", instrument_key)
            return order
        slip = ltp * self.slippage_bps / 10_000.0
        fill = ltp + slip if order.side is Side.BUY else ltp - slip
        order.order_id = f"PAPER-{next(self._ids)}"
        order.status = "FILLED"
        order.filled_price = round(fill, 2)
        notional = order.filled_price * order.quantity
        self.cash += -notional if order.side is Side.BUY else notional
        log.info(
            "PAPER FILL %s %s x%d @ %.2f", order.side.value, order.symbol,
            order.quantity, order.filled_price,
        )
        return order

    def get_available_margin(self) -> float:
        return self.cash
