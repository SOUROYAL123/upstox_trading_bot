"""Enterprise-grade NSE/BSE algorithmic trading bot for Upstox.

Modules:
    config       - environment-driven configuration with safe defaults
    instruments  - NSE/BSE instrument master (symbol -> instrument_key)
    indicators   - pure-python technical indicators
    strategies   - pluggable signal generators
    risk         - position sizing, daily loss/profit guardrails, kill switch
    portfolio    - open-position and P&L tracking
    broker       - Upstox live client + paper-trading simulator
    engine       - the intraday trading loop
    backtest     - historical strategy evaluation
    store        - sqlite persistence for trades / equity curve
"""

__version__ = "1.0.0"
