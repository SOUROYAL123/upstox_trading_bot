#!/usr/bin/env python3
"""
EMERGENCY TRADING ENABLER
Forces more aggressive trading by overriding conservative filters
"""

import os
from dotenv import load_dotenv

def create_ultra_aggressive_settings():
    """Create ultra-aggressive settings to force trading"""
    
    print("🚨" + "="*60 + "🚨")
    print("   EMERGENCY TRADING ENABLER")
    print("   OVERRIDING CONSERVATIVE FILTERS")
    print("🚨" + "="*60 + "🚨")
    print()
    
    # Read current .env
    load_dotenv()
    
    # Ultra-aggressive settings
    ultra_settings = {
        'MIN_CONFIDENCE': '0.55',  # Even lower - 55%
        'RISK_PER_TRADE': '0.03',   # Higher risk = more opportunities
        'RISK_TOLERANCE': '0.05',   # Much higher tolerance
        'MIN_VOLATILITY': '0.01',   # Accept very low volatility
        'MIN_VOLUME': '1000',       # Lower volume requirements
        'MIN_PRICE_CHANGE': '0.005', # Accept 0.5% price changes
        'MAX_CORRELATION': '0.95',  # Allow highly correlated trades
        'ENABLE_AGGRESSIVE_MODE': 'true',  # Force aggressive mode
        'BYPASS_RISK_FILTERS': 'true',     # Bypass additional filters
        'FORCE_TRADING': 'true'            # Emergency override
    }
    
    print("🔥 ULTRA-AGGRESSIVE SETTINGS:")
    print("-" * 40)
    
    # Read existing .env content
    env_path = '.env'
    env_lines = []
    
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            env_lines = f.readlines()
    
    # Update or add settings
    updated_lines = []
    settings_added = set()
    
    for line in env_lines:
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            key = line.split('=')[0].strip()
            if key in ultra_settings:
                updated_lines.append(f"{key}={ultra_settings[key]}")
                settings_added.add(key)
                print(f"✅ Updated: {key}={ultra_settings[key]}")
            else:
                updated_lines.append(line)
        else:
            updated_lines.append(line)
    
    # Add new settings that weren't in the file
    updated_lines.append("\n# EMERGENCY TRADING OVERRIDES")
    for key, value in ultra_settings.items():
        if key not in settings_added:
            updated_lines.append(f"{key}={value}")
            print(f"🆕 Added: {key}={value}")
    
    # Write back to .env
    with open(env_path, 'w') as f:
        f.write('\n'.join(updated_lines))
    
    print()
    print("✅ Ultra-aggressive settings applied!")
    
    return ultra_settings

def main():
    settings = create_ultra_aggressive_settings()
    
    print("\n🎯 WHAT THESE SETTINGS DO:")
    print("-" * 40)
    print("• MIN_CONFIDENCE=0.55 → Accept 55% confidence trades")
    print("• RISK_PER_TRADE=0.03 → Take 3% risk per trade")
    print("• RISK_TOLERANCE=0.05 → Accept 5% portfolio risk")
    print("• MIN_VOLATILITY=0.01 → Trade in low volatility")
    print("• FORCE_TRADING=true → Override safety mechanisms")
    
    print("\n🚀 RESTART INSTRUCTIONS:")
    print("-" * 40)
    print("1. Stop current bot: Press Ctrl+C")
    print("2. Restart: py start_50k_bot.py")
    print("3. Monitor: py live_monitor.py")
    
    print("\n⚠️  WARNING:")
    print("-" * 40)
    print("These are VERY aggressive settings!")
    print("The bot WILL trade with these parameters.")
    print("Monitor closely for the first few trades.")
    
    print("\n💡 EXPECTED RESULT:")
    print("With 55% confidence threshold and bypassed filters,")
    print("you should see trades within 1-2 cycles!")

if __name__ == "__main__":
    main()
