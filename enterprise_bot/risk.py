"""Risk management: position sizing and daily guardrails.

The guardrails are the heart of the "1% a day" discipline:

* stop opening trades once the daily profit target (+1% of capital) is hit;
* kill the day at the max daily loss (-1% of capital);
* fixed-fractional sizing (risk a small fraction of capital per trade);
* caps on open positions, trades per day, per-symbol exposure and
  consecutive losses.

There is NO way to guarantee a profit every day. The target is a discipline
mechanism - lock in good days, cap bad ones - not a promise.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .config import Settings
from .models import Signal

log = logging.getLogger(__name__)


@dataclass
class DayState:
    realized_pnl: float = 0.0
    trades_opened: int = 0
    consecutive_losses: int = 0
    halted: bool = False
    halt_reason: str = ""
    symbol_exposure: dict[str, float] = field(default_factory=dict)


class RiskManager:
    def __init__(self, settings: Settings):
        self.s = settings
        self.day = DayState()

    def reset_day(self) -> None:
        self.day = DayState()

    # ------------------------------------------------------------- checks
    def check_day(self, unrealized_pnl: float = 0.0) -> tuple[bool, str]:
        """May we keep trading today? Sets the halt latch on breach."""
        if self.day.halted:
            return False, self.day.halt_reason
        total = self.day.realized_pnl + unrealized_pnl
        if total >= self.s.capital * self.s.daily_profit_target:
            self._halt(f"Daily profit target reached ({total:+.2f}). Locking in the day.")
        elif total <= -self.s.capital * self.s.daily_max_loss:
            self._halt(f"Daily max loss hit ({total:+.2f}). Trading stopped.")
        elif self.day.trades_opened >= self.s.max_trades_per_day:
            self._halt(f"Max trades per day ({self.s.max_trades_per_day}) reached.")
        elif self.day.consecutive_losses >= self.s.max_consecutive_losses:
            self._halt(
                f"{self.day.consecutive_losses} consecutive losses - kill switch tripped."
            )
        if self.day.halted:
            return False, self.day.halt_reason
        return True, ""

    def _halt(self, reason: str) -> None:
        self.day.halted = True
        self.day.halt_reason = reason
        log.warning("RISK HALT: %s", reason)

    # -------------------------------------------------------------- sizing
    def size_position(self, signal: Signal, open_positions: int, available_margin: float) -> int:
        """Quantity for a signal, or 0 if the trade must be skipped."""
        ok, reason = self.check_day()
        if not ok:
            log.info("Skip %s: %s", signal.symbol, reason)
            return 0
        if open_positions >= self.s.max_open_positions:
            return 0
        if signal.reward_risk < 1.2:
            log.info("Skip %s: reward/risk %.2f < 1.2", signal.symbol, signal.reward_risk)
            return 0
        risk_per_share = signal.risk_per_share
        if risk_per_share <= 0 or signal.entry <= 0:
            return 0

        risk_budget = self.s.capital * self.s.risk_per_trade
        qty = int(risk_budget / risk_per_share)

        # cap by per-symbol exposure and by actually-available margin
        max_notional = min(
            self.s.capital * self.s.max_symbol_exposure,
            max(available_margin, 0.0),
        )
        qty = min(qty, int(max_notional / signal.entry))
        if qty <= 0:
            log.info("Skip %s: sizing produced 0 qty (entry %.2f, risk/share %.2f)",
                     signal.symbol, signal.entry, risk_per_share)
        return max(qty, 0)

    # ------------------------------------------------------------ feedback
    def on_trade_opened(self, symbol: str, notional: float) -> None:
        self.day.trades_opened += 1
        self.day.symbol_exposure[symbol] = self.day.symbol_exposure.get(symbol, 0.0) + notional

    def on_trade_closed(self, symbol: str, net_pnl: float) -> None:
        self.day.realized_pnl += net_pnl
        self.day.symbol_exposure.pop(symbol, None)
        if net_pnl < 0:
            self.day.consecutive_losses += 1
        else:
            self.day.consecutive_losses = 0
