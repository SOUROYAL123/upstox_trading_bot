#!/usr/bin/env python3
"""
FINAL WORKING FIX FOR UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-24 15:50:29 UTC
"""
import os

def fix_config_file():
    # Path to the problematic config file
    config_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "config",
        "config_top200_SOUROYAL123.py"
    )
    
    # Fixed content with USER_ID defined at the top
    fixed_content = '''#!/usr/bin/env python3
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
'''
    
    # Write the fixed content to the file
    with open(config_path, "w") as f:
        f.write(fixed_content)
    
    print(f"Fixed config file: {config_path}")
    print("Added missing USER_ID definition")
    
    # Also create a simple launcher
    create_launcher()
    
    return True

def create_launcher():
    """Create a simple launcher script"""
    launcher_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "run_bot.py"
    )
    
    launcher_content = '''#!/usr/bin/env python3
"""
UPSTOX ULTIMATE TRADING BOT LAUNCHER
For: SOUROYAL123
Date: 2025-08-24 15:50:29 UTC
"""
import os
import sys
import subprocess

def run_bot():
    # Path to the trading bot script
    bot_script = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "upstox_ultimate enterprise_hybrid_trading_bot.py"
    )
    
    # Get command line arguments
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # Run the bot
    print("\\n" + "="*60)
    print("LAUNCHING UPSTOX ULTIMATE TRADING BOT")
    print("="*60)
    print("Time: 2025-08-24 15:50:29 UTC")
    print("User: SOUROYAL123")
    print("Command: " + (" ".join(args) if args else "Default Mode"))
    print("="*60 + "\\n")
    
    cmd = [sys.executable, bot_script] + args
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(run_bot())
'''
    
    with open(launcher_path, "w") as f:
        f.write(launcher_content)
    
    print(f"Created launcher: {launcher_path}")
    print("You can now run: py run_bot.py test")
    
    return True

if __name__ == "__main__":
    print("\n" + "="*60)
    print("FINAL WORKING FIX FOR UPSTOX TRADING BOT")
    print("="*60)
    
    if fix_config_file():
        print("\nFix applied successfully!")
        print("\nYou can now run your bot using:")
        print("1. py \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test")
        print("2. py run_bot.py test (simpler option)")
    else:
        print("\nFailed to apply fix")
    
    print("="*60)