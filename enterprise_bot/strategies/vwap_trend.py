"""VWAP trend-following.

Long when price pulls back to within a small band of session VWAP while the
trend is up (price above VWAP, EMA20 rising, positive rate of change);
mirror logic for shorts.  Stop beyond VWAP by 1 ATR, target 2R.
"""

from __future__ import annotations

from ..indicators import atr, ema, roc, vwap
from ..models import Candle, Signal, Side
from .base import Strategy


class VwapTrendStrategy(Strategy):
    name = "vwap_trend"

    def __init__(self, min_bars: int = 40, band_bps: float = 15.0):
        self.min_bars = min_bars
        self.band_bps = band_bps  # pullback proximity to VWAP, in basis points

    def evaluate(self, symbol: str, candles: list[Candle]) -> Signal | None:
        if len(candles) < self.min_bars:
            return None
        closes = self.closes(candles)
        highs = self.highs(candles)
        lows = self.lows(candles)
        vols = self.volumes(candles)

        vw = vwap(highs, lows, closes, vols)[-1]
        e20 = ema(closes, 20)
        momentum = roc(closes, 15)[-1]
        a = atr(highs, lows, closes, 14)[-1]
        if vw is None or e20[-1] is None or e20[-5] is None or momentum is None or not a:
            return None

        last = closes[-1]
        band = vw * self.band_bps / 10_000.0
        ema_rising = e20[-1] > e20[-5]
        near_vwap = abs(last - vw) <= band

        if near_vwap and last >= vw and ema_rising and momentum > 0.1:
            stop = vw - a
            risk = last - stop
            if risk <= 0:
                return None
            return Signal(
                symbol=symbol, side=Side.BUY, entry=last, stop=stop,
                target=last + 2 * risk, strategy=self.name,
                reason=f"VWAP pullback long: close {last:.2f} near VWAP {vw:.2f}, "
                       f"EMA20 rising, ROC {momentum:.2f}%",
                strength=min(1.0, momentum / 2.0 + 0.5),
            )
        if near_vwap and last <= vw and not ema_rising and momentum < -0.1:
            stop = vw + a
            risk = stop - last
            if risk <= 0:
                return None
            return Signal(
                symbol=symbol, side=Side.SELL, entry=last, stop=stop,
                target=last - 2 * risk, strategy=self.name,
                reason=f"VWAP pullback short: close {last:.2f} near VWAP {vw:.2f}, "
                       f"EMA20 falling, ROC {momentum:.2f}%",
                strength=min(1.0, -momentum / 2.0 + 0.5),
            )
        return None
