"""Opening Range Breakout with momentum confirmation.

Long when price breaks above the first-30-minutes high on above-average
volume with EMA9 > EMA21; short on a break below the opening-range low with
EMA9 < EMA21.  Stop at the opposite side of the opening range (ATR-capped),
target at 2R.
"""

from __future__ import annotations

from ..indicators import atr, ema
from ..models import Candle, Signal, Side
from .base import Strategy

OPENING_RANGE_BARS = 30  # first 30 x 1-minute bars


class OrbMomentumStrategy(Strategy):
    name = "orb_momentum"

    def __init__(self, min_bars: int = 45, volume_mult: float = 1.5):
        self.min_bars = min_bars
        self.volume_mult = volume_mult

    def evaluate(self, symbol: str, candles: list[Candle]) -> Signal | None:
        if len(candles) < self.min_bars:
            return None
        opening = candles[:OPENING_RANGE_BARS]
        or_high = max(c.high for c in opening)
        or_low = min(c.low for c in opening)
        or_range = or_high - or_low
        last = candles[-1]
        if or_range <= 0 or last.close <= 0:
            return None
        # skip stocks whose opening range is too wide (gap chaos) or too tight
        range_pct = or_range / last.close
        if not 0.002 <= range_pct <= 0.03:
            return None

        closes = self.closes(candles)
        e9 = ema(closes, 9)[-1]
        e21 = ema(closes, 21)[-1]
        if e9 is None or e21 is None:
            return None

        vols = self.volumes(candles)
        avg_vol = sum(vols[-21:-1]) / 20 if len(vols) > 21 else 0
        vol_ok = avg_vol > 0 and last.volume >= self.volume_mult * avg_vol

        a = atr(self.highs(candles), self.lows(candles), closes, 14)[-1]
        max_stop = 2 * a if a else or_range

        if last.close > or_high and e9 > e21 and vol_ok:
            stop = max(or_low, last.close - max_stop)
            risk = last.close - stop
            return Signal(
                symbol=symbol, side=Side.BUY, entry=last.close, stop=stop,
                target=last.close + 2 * risk, strategy=self.name,
                reason=f"ORB long: close {last.close:.2f} > OR high {or_high:.2f}, "
                       f"EMA9>EMA21, vol {last.volume:.0f} vs avg {avg_vol:.0f}",
                strength=min(1.0, (last.close - or_high) / or_range + 0.5),
            )
        if last.close < or_low and e9 < e21 and vol_ok:
            stop = min(or_high, last.close + max_stop)
            risk = stop - last.close
            return Signal(
                symbol=symbol, side=Side.SELL, entry=last.close, stop=stop,
                target=last.close - 2 * risk, strategy=self.name,
                reason=f"ORB short: close {last.close:.2f} < OR low {or_low:.2f}, "
                       f"EMA9<EMA21, vol {last.volume:.0f} vs avg {avg_vol:.0f}",
                strength=min(1.0, (or_low - last.close) / or_range + 0.5),
            )
        return None
