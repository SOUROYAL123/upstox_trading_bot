"""Event-driven intraday backtester.

Replays 1-minute candles bar by bar through the same strategies and risk
manager as the live engine, with next-bar-open fills, slippage and the full
cost model.  Use this (and then paper mode) before ever going live.
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass, field
from datetime import datetime, time as dtime, timedelta

from .config import IST, Settings
from .models import Candle, Position, Side, TradeRecord
from .risk import RiskManager
from .strategies.base import Strategy

log = logging.getLogger(__name__)

SQUAREOFF = dtime(15, 12)
ENTRY_CUTOFF = dtime(14, 45)
EVAL_EVERY_N_BARS = 5


@dataclass
class BacktestResult:
    trades: list[TradeRecord] = field(default_factory=list)
    daily_net: dict[str, float] = field(default_factory=dict)

    @property
    def net_pnl(self) -> float:
        return sum(t.net_pnl for t in self.trades)

    @property
    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return sum(1 for t in self.trades if t.net_pnl > 0) / len(self.trades)

    def summary(self, capital: float) -> str:
        days = sorted(self.daily_net)
        pos_days = sum(1 for d in days if self.daily_net[d] > 0)
        lines = [
            f"Backtest: {len(self.trades)} trades over {len(days)} days",
            f"Net P&L: {self.net_pnl:+.2f} ({self.net_pnl / capital * 100:+.2f}% of capital)",
            f"Win rate: {self.win_rate * 100:.1f}% | positive days: {pos_days}/{len(days)}",
        ]
        for d in days:
            net = self.daily_net[d]
            lines.append(f"  {d}: {net:+10.2f} ({net / capital * 100:+.3f}%)")
        return "\n".join(lines)


class Backtester:
    def __init__(self, settings: Settings, strategies: list[Strategy]):
        self.s = settings
        self.strategies = strategies

    def _costs(self, entry: float, exit_: float, qty: int) -> float:
        turnover = (entry + exit_) * qty
        return 2 * self.s.brokerage_per_order + turnover * self.s.cost_bps_per_side / 10_000.0

    def run(self, data: dict[str, dict[str, list[Candle]]]) -> BacktestResult:
        """data: {trade_date: {symbol: [1-min candles, oldest first]}}"""
        result = BacktestResult()
        for date_str in sorted(data):
            day_trades = self._run_day(data[date_str])
            result.trades.extend(day_trades)
            result.daily_net[date_str] = sum(t.net_pnl for t in day_trades)
        return result

    def _run_day(self, day_data: dict[str, list[Candle]]) -> list[TradeRecord]:
        risk = RiskManager(self.s)
        positions: dict[str, Position] = {}
        trades: list[TradeRecord] = []
        n_bars = max((len(c) for c in day_data.values()), default=0)

        def close_position(sym: str, price: float, ts: datetime, reason: str) -> None:
            pos = positions.pop(sym)
            direction = 1 if pos.side is Side.BUY else -1
            slip = price * 2.0 / 10_000.0
            exit_price = price - slip * direction
            gross = round((exit_price - pos.entry_price) * pos.quantity * direction, 2)
            costs = round(self._costs(pos.entry_price, exit_price, pos.quantity), 2)
            trades.append(
                TradeRecord(
                    symbol=sym, side=pos.side.value, quantity=pos.quantity,
                    entry_price=pos.entry_price, exit_price=round(exit_price, 2),
                    entry_time=pos.opened_at, exit_time=ts,
                    gross_pnl=gross, costs=costs,
                    net_pnl=round(gross - costs, 2),
                    strategy=pos.strategy, exit_reason=reason,
                )
            )
            risk.on_trade_closed(sym, gross - costs)

        for i in range(1, n_bars):
            for sym, candles in day_data.items():
                if i >= len(candles):
                    continue
                bar = candles[i]
                bar_time = bar.ts.timetz().replace(tzinfo=None)

                # --- manage open position on this bar
                if sym in positions:
                    pos = positions[sym]
                    long = pos.side is Side.BUY
                    risk_ps = abs(pos.entry_price - pos.stop) or 0.01
                    best = max(pos.trail_anchor, bar.high) if long else min(pos.trail_anchor, bar.low)
                    pos.trail_anchor = best
                    moved = (best - pos.entry_price) if long else (pos.entry_price - best)
                    if moved >= 1.5 * risk_ps:
                        lock = pos.entry_price + (0.5 * risk_ps if long else -0.5 * risk_ps)
                        pos.stop = max(pos.stop, lock) if long else min(pos.stop, lock)
                    elif moved >= risk_ps:
                        pos.stop = max(pos.stop, pos.entry_price) if long else min(pos.stop, pos.entry_price)

                    if bar_time >= SQUAREOFF:
                        close_position(sym, bar.close, bar.ts, "square-off")
                    elif (long and bar.low <= pos.stop) or (not long and bar.high >= pos.stop):
                        close_position(sym, pos.stop, bar.ts, "stop-loss")
                    elif (long and bar.high >= pos.target) or (not long and bar.low <= pos.target):
                        close_position(sym, pos.target, bar.ts, "target")
                    continue

                # --- look for entries
                if bar_time >= ENTRY_CUTOFF or i % EVAL_EVERY_N_BARS != 0:
                    continue
                ok, _ = risk.check_day()
                if not ok or len(positions) >= self.s.max_open_positions:
                    continue
                for strat in self.strategies:
                    sig = strat.evaluate(sym, candles[: i + 1])
                    if not sig:
                        continue
                    qty = risk.size_position(sig, len(positions), self.s.capital)
                    if qty <= 0:
                        break
                    # fill at next bar open with slippage
                    if i + 1 >= len(candles):
                        break
                    fill_bar = candles[i + 1]
                    slip = fill_bar.open * 2.0 / 10_000.0
                    fill = fill_bar.open + (slip if sig.side is Side.BUY else -slip)
                    offset = fill - sig.entry
                    positions[sym] = Position(
                        symbol=sym, side=sig.side, quantity=qty, entry_price=round(fill, 2),
                        stop=sig.stop + offset, target=sig.target + offset,
                        strategy=sig.strategy, opened_at=fill_bar.ts,
                        last_price=fill, trail_anchor=fill,
                    )
                    risk.on_trade_opened(sym, fill * qty)
                    break

        # square off anything left at the last bar
        for sym in list(positions):
            candles = day_data[sym]
            close_position(sym, candles[-1].close, candles[-1].ts, "eod")
        return trades


def synthetic_day(
    symbol: str, base_price: float, trade_date: str, seed: int | None = None
) -> list[Candle]:
    """Generate a plausible 1-minute session for demos/tests (random walk
    with volume smile). Not a substitute for real historical data."""
    rng = random.Random(seed if seed is not None else hash((symbol, trade_date)) & 0xFFFF)
    day = datetime.strptime(trade_date, "%Y-%m-%d").replace(tzinfo=IST)
    start = day.replace(hour=9, minute=15)
    candles: list[Candle] = []
    price = base_price * (1 + rng.uniform(-0.01, 0.01))
    drift = rng.uniform(-0.00004, 0.00004)
    n = 375  # minutes in an NSE session
    for i in range(n):
        vol_factor = 1.0 + 1.5 * (abs(i - n / 2) / (n / 2)) ** 2  # U-shaped volume
        ret = rng.gauss(drift, 0.0009)
        o = price
        c = o * (1 + ret)
        hi = max(o, c) * (1 + abs(rng.gauss(0, 0.0004)))
        lo = min(o, c) * (1 - abs(rng.gauss(0, 0.0004)))
        candles.append(
            Candle(ts=start + timedelta(minutes=i), open=round(o, 2), high=round(hi, 2),
                   low=round(lo, 2), close=round(c, 2),
                   volume=round(rng.uniform(5_000, 20_000) * vol_factor))
        )
        price = c
    return candles
