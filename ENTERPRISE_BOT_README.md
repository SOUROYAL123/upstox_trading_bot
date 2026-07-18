# Enterprise NSE/BSE Algo Trading Bot (`enterprise_bot/`)

A clean, production-grade intraday trading system for NSE/BSE equities via
the Upstox v2 API. It replaces the collection of legacy scripts in this repo
with one coherent, tested package.

## ⚠️ Read this first — about "1% daily profit"

**No bot, strategy, or fund can guarantee a fixed daily return.** 1% per day
compounds to roughly +1,100% per year; nothing legitimate does that
consistently. Anyone promising it is either lucky-so-far or lying.

What this bot implements instead is a **1%-a-day discipline**:

- it **stops trading the moment the day reaches +1%** of capital (locks in good days),
- it **kills the day at −1%** (caps bad days),
- every trade has a hard stop-loss, position sizes risk only 0.5% of capital,
- all positions are force-squared-off before close — no overnight risk.

Some days will end positive, some negative, some flat. The guardrails keep
each day inside a tight band; the strategies decide which side of zero you
land on, and only real backtesting + weeks of paper trading tell you whether
they have an edge in current market conditions.

## Architecture

```
enterprise_bot/
├── config.py          # env-driven Settings, live-mode double confirmation
├── instruments.py     # NSE/BSE instrument master (symbol -> instrument_key)
├── indicators.py      # pure-python EMA/RSI/ATR/Bollinger/VWAP/ROC
├── models.py          # Candle, Signal, Order, Position, TradeRecord
├── risk.py            # sizing + daily guardrails + kill switch
├── engine.py          # the intraday trading loop (paper & live)
├── backtest.py        # event-driven 1-min backtester with costs/slippage
├── store.py           # sqlite: trades, signals, daily summaries
├── notifier.py        # optional Telegram alerts
├── broker/
│   ├── upstox.py      # Upstox v2 REST client (auth, quotes, candles, orders)
│   └── paper.py       # simulated fills with slippage + costs
├── strategies/
│   ├── orb_momentum.py    # opening-range breakout + EMA/volume confirmation
│   ├── vwap_trend.py      # VWAP pullback trend-following
│   └── mean_reversion.py  # RSI + Bollinger reversal
└── tests/             # 22 unit tests (indicators, risk, paper, backtest)
```

Strategies are pluggable: subclass `strategies.base.Strategy`, implement
`evaluate(symbol, candles) -> Signal | None`, add it to
`strategies.default_strategies()`.

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env          # fill in your Upstox app credentials

# 1. offline dry run (no credentials needed)
python run_enterprise_bot.py backtest --synthetic --days 10

# 2. get a daily access token (Upstox tokens expire every day)
python run_enterprise_bot.py login          # prints the OAuth URL
python run_enterprise_bot.py login --code <CODE_FROM_REDIRECT>

# 3. validate config + connectivity
python run_enterprise_bot.py check

# 4. real-data backtest
python run_enterprise_bot.py backtest --days 20

# 5. paper trade (real market data, simulated orders) — DEFAULT mode
python run_enterprise_bot.py run
```

### Going live (only after weeks of profitable paper trading)

Set **both** in `.env` — this is deliberate friction:

```
TRADING_MODE=live
LIVE_TRADING_CONFIRM=I_UNDERSTAND_THE_RISKS
```

## Risk controls (all configurable via `.env`)

| Control | Default | Effect |
|---|---|---|
| `RISK_PER_TRADE` | 0.5% | fixed-fractional sizing off the stop distance |
| `DAILY_PROFIT_TARGET` | +1% | halts new trades, closes positions, locks the day |
| `DAILY_MAX_LOSS` | −1% | hard kill for the day |
| `MAX_OPEN_POSITIONS` | 5 | concurrency cap |
| `MAX_TRADES_PER_DAY` | 20 | overtrading cap |
| `MAX_SYMBOL_EXPOSURE` | 20% | single-name concentration cap |
| `MAX_CONSECUTIVE_LOSSES` | 3 | kill switch — something is off, stop for the day |
| `SQUAREOFF_TIME` | 15:12 IST | forced flat before the 15:30 close |
| `ENTRY_CUTOFF` | 14:45 IST | no fresh entries late in the day |

Trailing logic on every position: stop moves to breakeven at +1R and locks
+0.5R at +1.5R. Paper and backtest fills include slippage, ₹20/order
brokerage and 5bps/side costs so simulated results are not flattering.

## Operational notes

- **Tokens expire daily.** Run the `login` flow each morning before 9:15 IST.
- The engine polls 1-minute intraday candles every `SCAN_INTERVAL` (30s)
  and manages exits on live LTPs; everything is timezone-correct (IST).
- All trades, skipped signals and daily summaries persist to
  `enterprise_bot.db` (sqlite) for audit.
- Optional Telegram alerts on entries, exits, halts and the EOD summary.
- SEBI treats algo orders through broker APIs as your responsibility —
  check Upstox's current algo-trading policy for retail API orders.

## Tests

```bash
python -m unittest discover -s enterprise_bot/tests
```
