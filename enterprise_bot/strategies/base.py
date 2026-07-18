"""Strategy interface.

A strategy receives one symbol's intraday candles (oldest first, current
session only) and returns a Signal or None.  Strategies are stateless with
respect to positions - the engine and risk manager decide what actually
gets traded.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Candle, Signal


class Strategy(ABC):
    name: str = "base"

    @abstractmethod
    def evaluate(self, symbol: str, candles: list[Candle]) -> Signal | None:
        """Return a Signal if the setup is present, else None."""

    @staticmethod
    def closes(candles: list[Candle]) -> list[float]:
        return [c.close for c in candles]

    @staticmethod
    def highs(candles: list[Candle]) -> list[float]:
        return [c.high for c in candles]

    @staticmethod
    def lows(candles: list[Candle]) -> list[float]:
        return [c.low for c in candles]

    @staticmethod
    def volumes(candles: list[Candle]) -> list[float]:
        return [c.volume for c in candles]
