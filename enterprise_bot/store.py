"""SQLite persistence for trades, signals and the daily equity curve."""

from __future__ import annotations

import sqlite3
from datetime import datetime

from .models import Signal, TradeRecord

SCHEMA = """
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    entry_price REAL NOT NULL,
    exit_price REAL NOT NULL,
    entry_time TEXT NOT NULL,
    exit_time TEXT NOT NULL,
    gross_pnl REAL NOT NULL,
    costs REAL NOT NULL,
    net_pnl REAL NOT NULL,
    strategy TEXT NOT NULL,
    exit_reason TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL,
    entry REAL, stop REAL, target REAL,
    strategy TEXT, reason TEXT, acted INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS daily_summary (
    trade_date TEXT PRIMARY KEY,
    trades INTEGER NOT NULL,
    wins INTEGER NOT NULL,
    gross_pnl REAL NOT NULL,
    costs REAL NOT NULL,
    net_pnl REAL NOT NULL,
    return_pct REAL NOT NULL,
    halt_reason TEXT
);
"""


class Store:
    def __init__(self, path: str):
        self.conn = sqlite3.connect(path)
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def record_signal(self, signal: Signal, acted: bool) -> None:
        self.conn.execute(
            "INSERT INTO signals (ts, symbol, side, entry, stop, target, strategy, reason, acted)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (
                datetime.now().isoformat(timespec="seconds"),
                signal.symbol, signal.side.value, signal.entry, signal.stop,
                signal.target, signal.strategy, signal.reason, int(acted),
            ),
        )
        self.conn.commit()

    def record_trade(self, t: TradeRecord) -> None:
        self.conn.execute(
            "INSERT INTO trades (symbol, side, quantity, entry_price, exit_price,"
            " entry_time, exit_time, gross_pnl, costs, net_pnl, strategy, exit_reason)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                t.symbol, t.side, t.quantity, t.entry_price, t.exit_price,
                t.entry_time.isoformat(timespec="seconds"),
                t.exit_time.isoformat(timespec="seconds"),
                t.gross_pnl, t.costs, t.net_pnl, t.strategy, t.exit_reason,
            ),
        )
        self.conn.commit()

    def record_daily_summary(
        self, trade_date: str, trades: int, wins: int, gross: float,
        costs: float, net: float, return_pct: float, halt_reason: str,
    ) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO daily_summary"
            " (trade_date, trades, wins, gross_pnl, costs, net_pnl, return_pct, halt_reason)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (trade_date, trades, wins, gross, costs, net, return_pct, halt_reason),
        )
        self.conn.commit()

    def todays_trades(self, trade_date: str) -> list[tuple]:
        cur = self.conn.execute(
            "SELECT symbol, side, quantity, entry_price, exit_price, net_pnl, strategy,"
            " exit_reason FROM trades WHERE date(exit_time) = ? ORDER BY exit_time",
            (trade_date,),
        )
        return cur.fetchall()

    def close(self) -> None:
        self.conn.close()
