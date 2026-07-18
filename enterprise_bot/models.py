"""Shared dataclasses used across the bot."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

    @property
    def opposite(self) -> "Side":
        return Side.SELL if self is Side.BUY else Side.BUY


@dataclass
class Candle:
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class Signal:
    symbol: str
    side: Side
    entry: float
    stop: float
    target: float
    strategy: str
    reason: str
    strength: float = 1.0  # 0..1, used to rank competing signals

    @property
    def risk_per_share(self) -> float:
        return abs(self.entry - self.stop)

    @property
    def reward_risk(self) -> float:
        risk = self.risk_per_share
        return abs(self.target - self.entry) / risk if risk > 0 else 0.0


@dataclass
class Order:
    symbol: str
    side: Side
    quantity: int
    price: float | None = None  # None = market
    order_id: str = ""
    status: str = "PENDING"
    filled_price: float = 0.0
    tag: str = ""


@dataclass
class Position:
    symbol: str
    side: Side
    quantity: int
    entry_price: float
    stop: float
    target: float
    strategy: str
    opened_at: datetime
    entry_order_id: str = ""
    last_price: float = 0.0
    trail_anchor: float = field(default=0.0)  # best price seen, for trailing stop

    def unrealized(self) -> float:
        direction = 1 if self.side is Side.BUY else -1
        return (self.last_price - self.entry_price) * self.quantity * direction


@dataclass
class TradeRecord:
    symbol: str
    side: str
    quantity: int
    entry_price: float
    exit_price: float
    entry_time: datetime
    exit_time: datetime
    gross_pnl: float
    costs: float
    net_pnl: float
    strategy: str
    exit_reason: str
