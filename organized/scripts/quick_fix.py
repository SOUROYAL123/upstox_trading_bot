#!/usr/bin/env python3
"""
QUICK IMPORT FIX
For: SOUROYAL123
Date: 2025-08-24 15:38:46 UTC
"""
import os
import shutil

# User ID 
USER_ID = "SOUROYAL123"

# Files to check/fix
CONFIG_FILES = [
    "config_top200_SOUROYAL123.py",
    "nifty50_symbols.py",
    "ultimate_config_override_SOUROYAL123.py"
]

def fix_imports():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    config_dir = os.path.join(root_dir, "config")
    fixed = 0
    
    # Create directory if missing
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
        print(f"Created config directory")
    
    for file in CONFIG_FILES:
        source = os.path.join(config_dir, file)
        target = os.path.join(root_dir, file)
        
        # If file exists in config but not in root, copy it
        if os.path.exists(source) and not os.path.exists(target):
            shutil.copy2(source, target)
            print(f"Fixed: {file} (copied to root)")
            fixed += 1
            continue
            
        # If missing from both places, create a basic version in both
        if not os.path.exists(source) and not os.path.exists(target):
            with open(target, "w") as f:
                f.write(f"""#!/usr/bin/env python3
\"\"\"
GENERATED CONFIG FILE - {file}
For: {USER_ID}
Date: 2025-08-24 15:38:46 UTC
\"\"\"

# Default settings
TRADING_MODE = 'LIVE'
USER_ID = '{USER_ID}'
MAX_DAILY_LOSS = 3000
POSITION_SIZE_PERCENT = 4.0
MAX_POSITIONS = 8
CYCLE_INTERVAL_SEC = 30
SYMBOL_COUNT = 10

# Basic target symbols
TARGET_SYMBOLS = ['HDFCBANK','ICICIBANK','SBIN','KOTAKBANK','AXISBANK','FEDERALBNK','PNB','IDFCFIRSTB']

print(f"BASIC CONFIG LOADED FOR {{USER_ID}}")
""")
            # Also copy to config directory
            if not os.path.exists(source):
                shutil.copy2(target, source)
            
            print(f"Created: {file} (in both root and config/)")
            fixed += 1
    
    return fixed

if __name__ == "__main__":
    print("\n" + "="*60)
    print("QUICK IMPORT FIX FOR UPSTOX TRADING BOT")
    print("="*60)
    
    fixed = fix_imports()
    
    if fixed > 0:
        print(f"\nSuccess! Fixed {fixed} import issues.")
        print("You can now run your bot with: py \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test")
    else:
        print("\nNo issues to fix!")
    
    print("="*60)