"""Broker interface shared by the live Upstox broker and the paper simulator."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Order


class BrokerBase(ABC):
    @abstractmethod
    def get_ltp(self, instrument_keys: list[str]) -> dict[str, float]:
        """Last traded price for each instrument key."""

    @abstractmethod
    def place_market_order(self, order: Order, instrument_key: str) -> Order:
        """Place an intraday market order and return it with id/status/fill."""

    @abstractmethod
    def get_available_margin(self) -> float:
        """Deployable capital in rupees."""
