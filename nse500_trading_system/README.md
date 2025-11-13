# NSE500 TRADING SYSTEM

## System Overview
- Main Trading Bot: `nse500_signal_generator.py`
- Emergency Mode: Enabled
- Last Updated: 2025-08-27
- Author: SOUROYAL123

## Directory Structure
- `main/` - Main trading bot executable
- `reports/` - Latest trading reports
- `backups/` - Historical backups and reports
- `tools/` - Utility scripts and tools
- `logs/` - Trading logs
- `data/` - Trading data and symbols

## Quick Start
1. Change to the main directory: `cd nse500_trading_system`
2. Run the trading bot: `python main/nse500_signal_generator.py --mock`
3. View your portfolio: `python tools/portfolio_viewer.py`
4. Monitor positions: `python tools/position_monitor.py`

## Emergency Mode
This system includes emergency capital preservation features that activate
automatically during high volatility or excessive losses.
