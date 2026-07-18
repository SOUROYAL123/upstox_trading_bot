"""RSI + Bollinger mean reversion.

Long when RSI(14) < 30 and price closes below the lower Bollinger band then
turns up; short when RSI > 70 and price closes above the upper band then
turns down.  Stop 1.5 ATR beyond the extreme, target at the middle band.
"""

from __future__ import annotations

from ..indicators import atr, bollinger, rsi
from ..models import Candle, Signal, Side
from .base import Strategy


class MeanReversionStrategy(Strategy):
    name = "mean_reversion"

    def __init__(self, min_bars: int = 35, rsi_low: float = 30.0, rsi_high: float = 70.0):
        self.min_bars = min_bars
        self.rsi_low = rsi_low
        self.rsi_high = rsi_high

    def evaluate(self, symbol: str, candles: list[Candle]) -> Signal | None:
        if len(candles) < self.min_bars:
            return None
        closes = self.closes(candles)
        highs = self.highs(candles)
        lows = self.lows(candles)

        r = rsi(closes, 14)[-1]
        lower, mid, upper = bollinger(closes, 20, 2.0)
        a = atr(highs, lows, closes, 14)[-1]
        if r is None or lower[-1] is None or mid[-1] is None or not a:
            return None

        last, prev = closes[-1], closes[-2]
        # oversold bounce: previous close pierced the lower band, current bar turns up
        if r < self.rsi_low and prev < (lower[-2] or prev + 1) and last > prev:
            stop = min(lows[-3:]) - 1.5 * a
            risk = last - stop
            if risk <= 0 or mid[-1] <= last:
                return None
            return Signal(
                symbol=symbol, side=Side.BUY, entry=last, stop=stop,
                target=mid[-1], strategy=self.name,
                reason=f"Oversold bounce: RSI {r:.1f}, close back above lower band",
                strength=min(1.0, (self.rsi_low - r) / 15.0 + 0.5),
            )
        # overbought fade
        if r > self.rsi_high and prev > (upper[-2] or prev - 1) and last < prev:
            stop = max(highs[-3:]) + 1.5 * a
            risk = stop - last
            if risk <= 0 or mid[-1] >= last:
                return None
            return Signal(
                symbol=symbol, side=Side.SELL, entry=last, stop=stop,
                target=mid[-1], strategy=self.name,
                reason=f"Overbought fade: RSI {r:.1f}, close back below upper band",
                strength=min(1.0, (r - self.rsi_high) / 15.0 + 0.5),
            )
        return None
