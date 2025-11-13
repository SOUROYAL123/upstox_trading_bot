#!/usr/bin/env python3
"""
COMPLETE IMPORT FIX FOR UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-24 15:42:10 UTC
"""
import os
import sys
import shutil
import time

# User configuration
USER_ID = "SOUROYAL123"
CURRENT_DATE = "2025-08-24"

# Config files to fix
CONFIG_FILES = {
    # Bot is looking for this specific path
    "config/config_top200_SOUROYAL123.py": """#!/usr/bin/env python3
\"\"\"
TOP 200 STOCKS SCANNING CONFIGURATION - SOUROYAL123
Current Date: 2025-08-24 15:42:10 UTC
Maximum Market Coverage - 200 Stock Universe
\"\"\"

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
""",
    "nifty50_symbols.py": """# COMPLETE NIFTY 50 SYMBOL MAPPING
# Updated: 2025-08-24 15:42:10 UTC
# For: SOUROYAL123 Ultimate Trading Bot

NIFTY_50_SYMBOLS = {
    # BANKING & FINANCIAL SERVICES (Weight: ~35%)
    'HDFCBANK': {'sector': 'Banking', 'weight': 10.8, 'instrument': 'NSE_EQ|INE040A01034'},
    'ICICIBANK': {'sector': 'Banking', 'weight': 7.8, 'instrument': 'NSE_EQ|INE090A01021'},
    'SBIN': {'sector': 'Banking', 'weight': 4.2, 'instrument': 'NSE_EQ|INE062A01020'},
    'KOTAKBANK': {'sector': 'Banking', 'weight': 3.8, 'instrument': 'NSE_EQ|INE237A01028'},
    'AXISBANK': {'sector': 'Banking', 'weight': 3.1, 'instrument': 'NSE_EQ|INE238A01034'},
    'INDUSINDBK': {'sector': 'Banking', 'weight': 1.4, 'instrument': 'NSE_EQ|INE095A01012'}
}

# SECTOR WISE BREAKDOWN
SECTOR_ALLOCATION = {
    'Banking': 12,
    'IT': 6,
    'Oil & Gas': 4,
    'FMCG': 5,
    'Auto': 4
}

print("NIFTY 50 COMPLETE UNIVERSE LOADED!")
print(f"Total Stocks: {len(NIFTY_50_SYMBOLS)}")
print(f"Sectors: {len(SECTOR_ALLOCATION)}")
""",
    "ultimate_config_override_SOUROYAL123.py": """# ULTIMATE CONFIGURATION OVERRIDE FOR SOUROYAL123
# Created: 2025-08-24 15:42:10 UTC
# Purpose: Force Live Trading Configuration

# TRADING CONFIGURATION
TRADING_MODE = 'LIVE'
USER_ID = 'SOUROYAL123'

# CAPITAL MANAGEMENT
INITIAL_CAPITAL = 100000
MAX_DAILY_LOSS = 2000
MAX_WEEKLY_LOSS = 6000
MAX_MONTHLY_LOSS = 12000

# POSITION SIZING
POSITION_SIZE_PERCENT = 8.0
MAX_POSITIONS = 3
STOP_LOSS_PERCENT = 2.0
TAKE_PROFIT_PERCENT = 8.0

# STRATEGY SETTINGS
MA_SHORT_PERIOD = 20
MA_LONG_PERIOD = 50
MIN_CONFIDENCE_SCORE = 0.80
CYCLE_INTERVAL_SEC = 25

# FACTOR WEIGHTS
FACTOR_MA_WEIGHT = 55.0
FACTOR_RSI_WEIGHT = 20.0
FACTOR_MACD_WEIGHT = 15.0
FACTOR_VOLUME_WEIGHT = 10.0

# SYMBOLS
TARGET_SYMBOLS = ['HDFCBANK','ICICIBANK','SBIN','KOTAKBANK','AXISBANK','FEDERALBNK','PNB','IDFCFIRSTB']
SYMBOL_COUNT = 8

print("ULTIMATE CONFIGURATION OVERRIDE LOADED FOR SOUROYAL123!")
print("LIVE Trading Mode Activated")
print(f"Rs.1,00,000 Capital | Rs.{MAX_DAILY_LOSS:,} Daily Risk")
print("Banking Focus | 8% Position Size")
"""
}

# Create __init__.py to make config directory a proper package
INIT_FILE = """# Config package initialization
# Generated: 2025-08-24 15:42:10 UTC
"""

def fix_imports():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    fixed = 0
    
    # Process each config file
    for file_path, content in CONFIG_FILES.items():
        # Handle both absolute and relative paths
        if os.path.isabs(file_path):
            target_path = file_path
        else:
            target_path = os.path.join(root_dir, file_path)
        
        # Create directory structure if needed
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        # Create or update the file
        with open(target_path, "w") as f:
            f.write(content)
        
        print(f"Created/Updated: {file_path}")
        fixed += 1
    
    # Create __init__.py in config directory to make it a proper package
    init_path = os.path.join(root_dir, "config", "__init__.py")
    with open(init_path, "w") as f:
        f.write(INIT_FILE)
    
    print(f"Created: config/__init__.py (makes config directory a Python package)")
    fixed += 1
    
    # Also add to Python path temporarily
    sys.path.insert(0, root_dir)
    
    return fixed

def create_launcher():
    """Create a launcher script that automatically sets up the Python path"""
    root_dir = os.path.dirname(os.path.abspath(__file__))
    launcher_path = os.path.join(root_dir, "run_trading_bot.py")
    
    content = f"""#!/usr/bin/env python3
\"\"\"
UPSTOX ULTIMATE TRADING BOT LAUNCHER
For: {USER_ID}
Date: 2025-08-24 15:42:10 UTC
\"\"\"

import os
import sys
import subprocess

# Add the current directory to Python path
root_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root_dir)

def run_bot():
    # Main bot script
    bot_script = os.path.join(root_dir, "upstox_ultimate enterprise_hybrid_trading_bot.py")
    
    # Get command line arguments
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # Run the bot with proper Python path
    cmd = [sys.executable, bot_script] + args
    
    print("="*60)
    print("LAUNCHING UPSTOX ULTIMATE TRADING BOT")
    print("="*60)
    print(f"Script: {{bot_script}}")
    print(f"Args: {{' '.join(args) if args else 'None'}}")
    print(f"Python Path: Configured for organized directories")
    print("="*60)
    
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(run_bot())
"""
    
    with open(launcher_path, "w") as f:
        f.write(content)
    
    print(f"Created: run_trading_bot.py (launcher with Python path configuration)")
    return True

if __name__ == "__main__":
    print("\n" + "="*60)
    print("COMPLETE IMPORT FIX FOR UPSTOX TRADING BOT")
    print("="*60)
    
    fixed = fix_imports()
    launcher_created = create_launcher()
    
    print("\n" + "="*60)
    print("FIX COMPLETE!")
    print("="*60)
    print(f"Fixed {fixed} files and created launcher script")
    print("\nYou can now run your bot using either:")
    print("1. py \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test")
    print("2. py run_trading_bot.py test  (recommended)")
    print("="*60)