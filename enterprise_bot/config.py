"""Configuration for the enterprise bot.

Everything is driven by environment variables (a local ``.env`` is loaded if
python-dotenv is installed) so the same code runs in paper, backtest and live
modes without edits.  Live trading is opt-in twice: ``TRADING_MODE=live`` AND
``LIVE_TRADING_CONFIRM=I_UNDERSTAND_THE_RISKS`` must both be set.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from zoneinfo import ZoneInfo

try:  # optional dependency
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

IST = ZoneInfo("Asia/Kolkata")

# Liquid large-caps used when no explicit watchlist is configured.
DEFAULT_WATCHLIST = [
    "RELIANCE", "HDFCBANK", "ICICIBANK", "INFY", "TCS",
    "SBIN", "AXISBANK", "KOTAKBANK", "ITC", "LT",
    "BHARTIARTL", "TATAMOTORS", "TATASTEEL", "MARUTI", "SUNPHARMA",
    "HINDUNILVR", "BAJFINANCE", "NTPC", "POWERGRID", "WIPRO",
]


def _env(name: str, default: str) -> str:
    value = os.environ.get(name, "").strip()
    return value if value else default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


@dataclass
class Settings:
    # --- mode -----------------------------------------------------------
    #: "paper" (default), "live" or "backtest"
    mode: str = field(default_factory=lambda: _env("TRADING_MODE", "paper").lower())
    live_confirm: str = field(default_factory=lambda: _env("LIVE_TRADING_CONFIRM", ""))

    # --- broker credentials --------------------------------------------
    upstox_api_key: str = field(default_factory=lambda: _env("UPSTOX_API_KEY", ""))
    upstox_api_secret: str = field(default_factory=lambda: _env("UPSTOX_API_SECRET", ""))
    upstox_redirect_uri: str = field(
        default_factory=lambda: _env("UPSTOX_REDIRECT_URI", "http://localhost:8080/callback")
    )
    upstox_access_token: str = field(default_factory=lambda: _env("UPSTOX_ACCESS_TOKEN", ""))

    # --- capital & risk -------------------------------------------------
    capital: float = field(default_factory=lambda: _env_float("TRADING_CAPITAL", 100_000.0))
    #: fraction of capital risked per trade (0.005 = 0.5%)
    risk_per_trade: float = field(default_factory=lambda: _env_float("RISK_PER_TRADE", 0.005))
    #: stop trading for the day once net P&L reaches +this fraction of capital
    daily_profit_target: float = field(default_factory=lambda: _env_float("DAILY_PROFIT_TARGET", 0.01))
    #: hard stop for the day at -this fraction of capital
    daily_max_loss: float = field(default_factory=lambda: _env_float("DAILY_MAX_LOSS", 0.01))
    max_open_positions: int = field(default_factory=lambda: _env_int("MAX_OPEN_POSITIONS", 5))
    max_trades_per_day: int = field(default_factory=lambda: _env_int("MAX_TRADES_PER_DAY", 20))
    #: max fraction of capital deployed in a single symbol
    max_symbol_exposure: float = field(default_factory=lambda: _env_float("MAX_SYMBOL_EXPOSURE", 0.20))
    #: consecutive losing trades that trip the kill switch for the day
    max_consecutive_losses: int = field(default_factory=lambda: _env_int("MAX_CONSECUTIVE_LOSSES", 3))

    # --- costs (paper/backtest realism) --------------------------------
    #: flat brokerage per executed order, in rupees
    brokerage_per_order: float = field(default_factory=lambda: _env_float("BROKERAGE_PER_ORDER", 20.0))
    #: taxes/fees + slippage as basis points of turnover per side
    cost_bps_per_side: float = field(default_factory=lambda: _env_float("COST_BPS_PER_SIDE", 5.0))

    # --- universe -------------------------------------------------------
    #: comma-separated trading symbols; falls back to DEFAULT_WATCHLIST
    watchlist_env: str = field(default_factory=lambda: _env("WATCHLIST", ""))
    exchange: str = field(default_factory=lambda: _env("EXCHANGE", "NSE").upper())

    # --- session timing (IST) ------------------------------------------
    open_time: str = "09:15"
    #: no fresh entries after this
    entry_cutoff: str = field(default_factory=lambda: _env("ENTRY_CUTOFF", "14:45"))
    #: force square-off of all intraday positions
    squareoff_time: str = field(default_factory=lambda: _env("SQUAREOFF_TIME", "15:12"))
    close_time: str = "15:30"
    #: seconds between engine scan cycles
    scan_interval: int = field(default_factory=lambda: _env_int("SCAN_INTERVAL", 30))

    # --- persistence / notifications -----------------------------------
    db_path: str = field(default_factory=lambda: _env("BOT_DB_PATH", "enterprise_bot.db"))
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO").upper())
    telegram_bot_token: str = field(default_factory=lambda: _env("TELEGRAM_BOT_TOKEN", ""))
    telegram_chat_id: str = field(default_factory=lambda: _env("TELEGRAM_CHAT_ID", ""))

    @property
    def watchlist(self) -> list[str]:
        if self.watchlist_env:
            return [s.strip().upper() for s in self.watchlist_env.split(",") if s.strip()]
        return list(DEFAULT_WATCHLIST)

    @property
    def is_live(self) -> bool:
        return self.mode == "live" and self.live_confirm == "I_UNDERSTAND_THE_RISKS"

    def validate(self) -> list[str]:
        """Return a list of configuration problems (empty = OK)."""
        problems = []
        if self.mode not in ("paper", "live", "backtest"):
            problems.append(f"TRADING_MODE must be paper/live/backtest, got '{self.mode}'")
        if self.mode == "live":
            if self.live_confirm != "I_UNDERSTAND_THE_RISKS":
                problems.append(
                    "Live mode requires LIVE_TRADING_CONFIRM=I_UNDERSTAND_THE_RISKS"
                )
            if not self.upstox_access_token:
                problems.append("Live mode requires UPSTOX_ACCESS_TOKEN")
        if self.capital <= 0:
            problems.append("TRADING_CAPITAL must be positive")
        if not 0 < self.risk_per_trade <= 0.05:
            problems.append("RISK_PER_TRADE must be in (0, 0.05]")
        if self.daily_max_loss <= 0:
            problems.append("DAILY_MAX_LOSS must be positive")
        if self.exchange not in ("NSE", "BSE"):
            problems.append("EXCHANGE must be NSE or BSE")
        return problems
