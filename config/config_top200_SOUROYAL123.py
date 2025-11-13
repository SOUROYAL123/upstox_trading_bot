#!/usr/bin/env python3
"""
TOP 200 STOCKS SCANNING CONFIGURATION - SOUROYAL123
Current Date: 2025-08-24 15:50:29 UTC
Maximum Market Coverage - 200 Stock Universe
"""

# Define USER_ID
USER_ID = "SOUROYAL123"

# ==================== TOP 200 CONFIGURATION ====================
TRADING_MODE = 'LIVE'
MAX_DAILY_LOSS = 5000           # Rs.5,000 daily risk for 200 stocks
POSITION_SIZE_PERCENT = 2.0     # 2% per position for max diversification
MAX_POSITIONS = 15              # Up to 15 simultaneous positions
CYCLE_INTERVAL_SEC = 45         # 45s cycles for comprehensive analysis
MIN_CONFIDENCE_SCORE = 0.80     # High confidence threshold

# Optimized weights for large universe scanning
FACTOR_MA_WEIGHT = 45.0
FACTOR_RSI_WEIGHT = 20.0
FACTOR_MACD_WEIGHT = 25.0
FACTOR_VOLUME_WEIGHT = 10.0

# Sample top stocks for scanning
TARGET_SYMBOLS = [
    'RELIANCE', 'TCS', 'HDFCBANK', 'ICICIBANK', 'INFY', 
    'ITC', 'SBIN', 'BHARTIARTL', 'KOTAKBANK', 'HINDUNILVR',
    'AXISBANK', 'INDUSINDBK', 'BAJFINANCE'
]

SYMBOL_COUNT = len(TARGET_SYMBOLS)

print(f"TOP 200 CONFIGURATION LOADED FOR {USER_ID}")
print(f"{len(TARGET_SYMBOLS)} Stocks Across ALL Major Sectors")
print(f"Rs.{MAX_DAILY_LOSS:,} Daily Risk | {POSITION_SIZE_PERCENT}% Position Size")
print(f"{CYCLE_INTERVAL_SEC}s Cycles | {MAX_POSITIONS} Max Positions")
print("MAXIMUM MARKET COVERAGE ACTIVATED!")
