#!/usr/bin/env python3
"""Enterprise NSE/BSE algo bot - command line entry point.

Commands:
    check              validate configuration and (if token set) connectivity
    login              print the Upstox OAuth URL / exchange an auth code
    backtest           run strategies over historical or synthetic data
    run                start the trading engine (paper by default)

Start with:  python run_enterprise_bot.py backtest --synthetic
Then paper-trade for at least a few weeks before even considering live mode.
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timedelta

from enterprise_bot.backtest import Backtester, synthetic_day
from enterprise_bot.broker.paper import PaperBroker
from enterprise_bot.broker.upstox import UpstoxBroker, UpstoxClient
from enterprise_bot.config import IST, Settings
from enterprise_bot.engine import TradingEngine
from enterprise_bot.instruments import InstrumentMaster
from enterprise_bot.notifier import Notifier
from enterprise_bot.store import Store
from enterprise_bot.strategies import default_strategies

DISCLAIMER = """
+----------------------------------------------------------------------+
| Trading equities is risky. Past or simulated performance does not    |
| guarantee future results. No strategy earns a fixed daily return.    |
| The daily profit target is a discipline mechanism, not a promise.    |
| Never trade money you cannot afford to lose.                         |
+----------------------------------------------------------------------+
"""


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("enterprise_bot.log"),
        ],
    )


def cmd_check(settings: Settings) -> int:
    problems = settings.validate()
    print(f"Mode: {settings.mode}  Capital: {settings.capital:,.0f}  "
          f"Target: +{settings.daily_profit_target:.1%}/day  "
          f"Max loss: -{settings.daily_max_loss:.1%}/day")
    print(f"Watchlist ({len(settings.watchlist)}): {', '.join(settings.watchlist)}")
    if problems:
        print("\nConfiguration problems:")
        for p in problems:
            print(f"  - {p}")
        return 1
    if settings.upstox_access_token:
        try:
            client = UpstoxClient(settings.upstox_access_token)
            profile = client.profile()
            print(f"\nUpstox connectivity OK - {profile.get('user_name')} "
                  f"({profile.get('user_id')})")
        except Exception as exc:  # noqa: BLE001
            print(f"\nUpstox connectivity FAILED: {exc}")
            return 1
    else:
        print("\nNo UPSTOX_ACCESS_TOKEN set (fine for backtest --synthetic).")
    print("\nConfiguration OK")
    return 0


def cmd_login(settings: Settings, auth_code: str | None) -> int:
    if not settings.upstox_api_key:
        print("Set UPSTOX_API_KEY (and UPSTOX_API_SECRET) in .env first.")
        return 1
    if not auth_code:
        print("1. Open this URL, log in, and approve access:")
        print(UpstoxClient.login_url(settings.upstox_api_key, settings.upstox_redirect_uri))
        print("2. Copy the ?code=... value from the redirect URL, then run:")
        print("   python run_enterprise_bot.py login --code <CODE>")
        return 0
    token = UpstoxClient.exchange_code_for_token(
        settings.upstox_api_key, settings.upstox_api_secret,
        settings.upstox_redirect_uri, auth_code,
    )
    print("Access token obtained. Add this line to your .env:")
    print(f"UPSTOX_ACCESS_TOKEN={token}")
    print("(Upstox tokens expire daily - re-run login each morning.)")
    return 0


def cmd_backtest(settings: Settings, synthetic: bool, days: int) -> int:
    strategies = default_strategies()
    bt = Backtester(settings, strategies)
    data: dict[str, dict[str, list]] = {}

    if synthetic:
        print(f"Running SYNTHETIC backtest: {days} days x {len(settings.watchlist)} symbols")
        base_prices = {sym: 500.0 + (hash(sym) % 3000) for sym in settings.watchlist}
        start = datetime.now(IST).date() - timedelta(days=days)
        d = start
        added = 0
        while added < days:
            if d.weekday() < 5:
                ds = d.strftime("%Y-%m-%d")
                data[ds] = {
                    sym: synthetic_day(sym, base_prices[sym], ds)
                    for sym in settings.watchlist
                }
                added += 1
            d += timedelta(days=1)
    else:
        if not settings.upstox_access_token:
            print("Historical backtest needs UPSTOX_ACCESS_TOKEN; "
                  "use --synthetic for an offline dry run.")
            return 1
        client = UpstoxClient(settings.upstox_access_token)
        master = InstrumentMaster()
        master.load(settings.exchange)
        instruments, missing = master.resolve(settings.watchlist)
        if missing:
            print(f"Unknown symbols skipped: {missing}")
        to_date = datetime.now(IST).date()
        from_date = to_date - timedelta(days=days * 2)
        print(f"Fetching 1-minute history for {len(instruments)} symbols...")
        for sym, inst in instruments.items():
            candles = client.historical_candles(
                inst.instrument_key, "1minute",
                from_date.strftime("%Y-%m-%d"), to_date.strftime("%Y-%m-%d"),
            )
            for c in candles:
                ds = c.ts.strftime("%Y-%m-%d")
                data.setdefault(ds, {}).setdefault(sym, []).append(c)
        # keep only the requested number of most recent days
        for ds in sorted(data)[:-days]:
            del data[ds]

    result = bt.run(data)
    print()
    print(result.summary(settings.capital))
    print(DISCLAIMER)
    return 0


def cmd_run(settings: Settings) -> int:
    problems = settings.validate()
    if problems:
        for p in problems:
            print(f"CONFIG ERROR: {p}")
        return 1
    if not settings.upstox_access_token:
        print("Paper and live modes both need UPSTOX_ACCESS_TOKEN for market data.")
        print("Run: python run_enterprise_bot.py login")
        return 1

    print(DISCLAIMER)
    client = UpstoxClient(settings.upstox_access_token)
    master = InstrumentMaster()
    master.load(settings.exchange)
    instruments, missing = master.resolve(settings.watchlist)
    if missing:
        print(f"Unknown symbols skipped: {missing}")
    if not instruments:
        print("No tradeable symbols resolved - check WATCHLIST/EXCHANGE.")
        return 1

    if settings.is_live:
        print(">>> LIVE MODE - real orders will be placed on your Upstox account <<<")
        broker = UpstoxBroker(client)
    else:
        if settings.mode == "live":
            print("Live mode not confirmed - falling back to PAPER mode.")
        broker = PaperBroker(price_source=client.ltp, capital=settings.capital)

    engine = TradingEngine(
        settings=settings,
        broker=broker,
        data_client=client,
        instruments=instruments,
        strategies=default_strategies(),
        store=Store(settings.db_path),
        notifier=Notifier(settings.telegram_bot_token, settings.telegram_chat_id),
    )
    engine.run()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Enterprise NSE/BSE algo trading bot")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="validate configuration")
    login = sub.add_parser("login", help="Upstox OAuth login flow")
    login.add_argument("--code", help="authorization code from the redirect URL")
    bt = sub.add_parser("backtest", help="backtest strategies")
    bt.add_argument("--synthetic", action="store_true",
                    help="use generated data (no token needed)")
    bt.add_argument("--days", type=int, default=10, help="number of trading days")
    sub.add_parser("run", help="start the engine (paper unless live is confirmed)")
    args = parser.parse_args()

    settings = Settings()
    setup_logging(settings.log_level)

    if args.command == "check":
        return cmd_check(settings)
    if args.command == "login":
        return cmd_login(settings, args.code)
    if args.command == "backtest":
        return cmd_backtest(settings, args.synthetic, args.days)
    if args.command == "run":
        return cmd_run(settings)
    return 1


if __name__ == "__main__":
    sys.exit(main())
