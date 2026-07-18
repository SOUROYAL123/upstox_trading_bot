"""The intraday trading engine.

Each scan cycle (default every 30s during market hours):

1. refresh intraday 1-minute candles for the watchlist;
2. mark open positions to market; exit on stop / target / trailing stop /
   square-off time;
3. ask the risk manager whether the day is still tradeable (profit target,
   max loss, kill switch);
4. collect fresh signals from every strategy, rank by strength, and open
   the best ones that pass sizing.

The same engine runs paper mode (real market data, simulated fills) and
live mode (real Upstox orders).  All timestamps are IST.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, time as dtime

from .broker.base import BrokerBase
from .broker.upstox import UpstoxClient, UpstoxError
from .config import IST, Settings
from .instruments import Instrument
from .models import Order, Position, Side, Signal, TradeRecord
from .notifier import Notifier
from .risk import RiskManager
from .store import Store
from .strategies.base import Strategy

log = logging.getLogger(__name__)


def _parse_hhmm(value: str) -> dtime:
    hh, mm = value.split(":")
    return dtime(int(hh), int(mm))


class TradingEngine:
    def __init__(
        self,
        settings: Settings,
        broker: BrokerBase,
        data_client: UpstoxClient,
        instruments: dict[str, Instrument],
        strategies: list[Strategy],
        store: Store,
        notifier: Notifier | None = None,
    ):
        self.s = settings
        self.broker = broker
        self.data = data_client
        self.instruments = instruments
        self.strategies = strategies
        self.store = store
        self.notifier = notifier or Notifier()
        self.risk = RiskManager(settings)
        self.positions: dict[str, Position] = {}
        self.closed_trades: list[TradeRecord] = []
        self._open = _parse_hhmm(settings.open_time)
        self._entry_cutoff = _parse_hhmm(settings.entry_cutoff)
        self._squareoff = _parse_hhmm(settings.squareoff_time)
        self._close = _parse_hhmm(settings.close_time)

    # ------------------------------------------------------------- session
    @staticmethod
    def now() -> datetime:
        return datetime.now(IST)

    def market_open(self, at: datetime | None = None) -> bool:
        at = at or self.now()
        if at.weekday() >= 5:  # Sat/Sun; exchange holidays end the loop via no data
            return False
        return self._open <= at.time() <= self._close

    # ------------------------------------------------------------- costs
    def _round_trip_costs(self, entry: float, exit_: float, qty: int) -> float:
        turnover = (entry + exit_) * qty
        return 2 * self.s.brokerage_per_order + turnover * self.s.cost_bps_per_side / 10_000.0

    # ------------------------------------------------------------ exits
    def _exit_position(self, pos: Position, price_hint: float, reason: str) -> None:
        order = Order(symbol=pos.symbol, side=pos.side.opposite, quantity=pos.quantity,
                      tag="entbot-exit")
        inst = self.instruments[pos.symbol]
        order = self.broker.place_market_order(order, inst.instrument_key)
        if order.status not in ("FILLED", "OPEN"):
            log.error("Exit order for %s failed (%s); will retry next cycle",
                      pos.symbol, order.status)
            return
        exit_price = order.filled_price or price_hint
        direction = 1 if pos.side is Side.BUY else -1
        gross = round((exit_price - pos.entry_price) * pos.quantity * direction, 2)
        costs = round(self._round_trip_costs(pos.entry_price, exit_price, pos.quantity), 2)
        net = round(gross - costs, 2)
        record = TradeRecord(
            symbol=pos.symbol, side=pos.side.value, quantity=pos.quantity,
            entry_price=pos.entry_price, exit_price=exit_price,
            entry_time=pos.opened_at, exit_time=self.now(),
            gross_pnl=gross, costs=costs, net_pnl=net,
            strategy=pos.strategy, exit_reason=reason,
        )
        self.closed_trades.append(record)
        self.store.record_trade(record)
        self.risk.on_trade_closed(pos.symbol, net)
        del self.positions[pos.symbol]
        msg = (f"EXIT {pos.side.value} {pos.symbol} x{pos.quantity} "
               f"@ {exit_price:.2f} ({reason}) net {net:+.2f} | day P&L "
               f"{self.risk.day.realized_pnl:+.2f}")
        log.info(msg)
        self.notifier.send(msg)

    def _manage_positions(self, force_exit: bool = False) -> None:
        if not self.positions:
            return
        keys = [self.instruments[sym].instrument_key for sym in self.positions]
        try:
            ltps = self.broker.get_ltp(keys)
        except (UpstoxError, Exception) as exc:  # noqa: BLE001 - keep loop alive
            log.warning("LTP fetch failed: %s", exc)
            return
        for sym in list(self.positions):
            pos = self.positions[sym]
            ltp = ltps.get(self.instruments[sym].instrument_key, 0.0)
            if ltp <= 0:
                continue
            pos.last_price = ltp
            long = pos.side is Side.BUY
            risk = abs(pos.entry_price - pos.stop) or 0.01

            # trailing: breakeven at +1R, lock 0.5R at +1.5R
            best = max(pos.trail_anchor, ltp) if long else min(pos.trail_anchor or ltp, ltp)
            pos.trail_anchor = best
            moved = (best - pos.entry_price) if long else (pos.entry_price - best)
            if moved >= 1.5 * risk:
                lock = pos.entry_price + 0.5 * risk if long else pos.entry_price - 0.5 * risk
                pos.stop = max(pos.stop, lock) if long else min(pos.stop, lock)
            elif moved >= 1.0 * risk:
                pos.stop = max(pos.stop, pos.entry_price) if long else min(pos.stop, pos.entry_price)

            if force_exit:
                self._exit_position(pos, ltp, "square-off")
            elif (long and ltp <= pos.stop) or (not long and ltp >= pos.stop):
                self._exit_position(pos, ltp, "stop-loss")
            elif (long and ltp >= pos.target) or (not long and ltp <= pos.target):
                self._exit_position(pos, ltp, "target")

    # ----------------------------------------------------------- entries
    def _try_enter(self, signal: Signal) -> None:
        if signal.symbol in self.positions:
            return
        try:
            margin = self.broker.get_available_margin()
        except Exception as exc:  # noqa: BLE001
            log.warning("Margin fetch failed: %s", exc)
            return
        qty = self.risk.size_position(signal, len(self.positions), margin)
        self.store.record_signal(signal, acted=qty > 0)
        if qty <= 0:
            return
        order = Order(symbol=signal.symbol, side=signal.side, quantity=qty, tag="entbot-entry")
        inst = self.instruments[signal.symbol]
        order = self.broker.place_market_order(order, inst.instrument_key)
        if order.status != "FILLED":
            log.warning("Entry for %s not filled (%s)", signal.symbol, order.status)
            return
        fill = order.filled_price
        # re-anchor stop/target to the actual fill
        offset = fill - signal.entry
        pos = Position(
            symbol=signal.symbol, side=signal.side, quantity=qty,
            entry_price=fill, stop=signal.stop + offset, target=signal.target + offset,
            strategy=signal.strategy, opened_at=self.now(),
            entry_order_id=order.order_id, last_price=fill, trail_anchor=fill,
        )
        self.positions[signal.symbol] = pos
        self.risk.on_trade_opened(signal.symbol, fill * qty)
        msg = (f"ENTRY {signal.side.value} {signal.symbol} x{qty} @ {fill:.2f} "
               f"stop {pos.stop:.2f} target {pos.target:.2f} [{signal.strategy}] {signal.reason}")
        log.info(msg)
        self.notifier.send(msg)

    def _scan_for_signals(self) -> list[Signal]:
        signals: list[Signal] = []
        for sym, inst in self.instruments.items():
            if sym in self.positions:
                continue
            try:
                candles = self.data.intraday_candles(inst.instrument_key, "1minute")
            except (UpstoxError, Exception) as exc:  # noqa: BLE001
                log.debug("Candle fetch failed for %s: %s", sym, exc)
                continue
            if not candles:
                continue
            for strat in self.strategies:
                sig = strat.evaluate(sym, candles)
                if sig:
                    signals.append(sig)
                    break  # first strategy that fires wins for this symbol
        signals.sort(key=lambda s: s.strength, reverse=True)
        return signals

    # -------------------------------------------------------------- loop
    def run_cycle(self) -> None:
        now = self.now()
        past_squareoff = now.time() >= self._squareoff
        self._manage_positions(force_exit=past_squareoff)

        unrealized = sum(p.unrealized() for p in self.positions.values())
        ok, reason = self.risk.check_day(unrealized)
        if not ok:
            if self.positions:
                log.info("Day halted (%s) - closing all positions", reason)
                self._manage_positions(force_exit=True)
            return

        if past_squareoff or now.time() >= self._entry_cutoff:
            return
        for signal in self._scan_for_signals():
            if len(self.positions) >= self.s.max_open_positions:
                break
            ok, _ = self.risk.check_day(unrealized)
            if not ok:
                break
            self._try_enter(signal)

    def run(self) -> None:
        log.info(
            "Engine start: mode=%s capital=%.0f watchlist=%d symbols, "
            "target +%.1f%%/day, max loss -%.1f%%/day",
            self.s.mode, self.s.capital, len(self.instruments),
            self.s.daily_profit_target * 100, self.s.daily_max_loss * 100,
        )
        self.notifier.send(f"Bot started in {self.s.mode.upper()} mode")
        try:
            while True:
                now = self.now()
                if now.time() > self._close:
                    break
                if not self.market_open(now):
                    log.info("Market closed (%s); waiting", now.strftime("%a %H:%M"))
                    time.sleep(60)
                    continue
                cycle_start = time.monotonic()
                try:
                    self.run_cycle()
                except Exception:  # noqa: BLE001 - never die mid-session
                    log.exception("Cycle error")
                elapsed = time.monotonic() - cycle_start
                time.sleep(max(self.s.scan_interval - elapsed, 1))
        except KeyboardInterrupt:
            log.info("Interrupted - squaring off open positions")
            self._manage_positions(force_exit=True)
        finally:
            self.end_of_day()

    # ------------------------------------------------------------ summary
    def end_of_day(self) -> None:
        trades = self.closed_trades
        wins = sum(1 for t in trades if t.net_pnl > 0)
        gross = sum(t.gross_pnl for t in trades)
        costs = sum(t.costs for t in trades)
        net = sum(t.net_pnl for t in trades)
        ret_pct = net / self.s.capital * 100 if self.s.capital else 0.0
        date_str = self.now().strftime("%Y-%m-%d")
        self.store.record_daily_summary(
            date_str, len(trades), wins, round(gross, 2), round(costs, 2),
            round(net, 2), round(ret_pct, 4), self.risk.day.halt_reason,
        )
        summary = (
            f"EOD {date_str}: {len(trades)} trades, {wins} wins | gross {gross:+.2f} "
            f"costs {costs:.2f} net {net:+.2f} ({ret_pct:+.2f}% of capital)"
        )
        if self.risk.day.halt_reason:
            summary += f" | halt: {self.risk.day.halt_reason}"
        log.info(summary)
        self.notifier.send(summary)
