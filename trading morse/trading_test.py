#!/usr/bin/env python3
"""
Quick Trading Test - Check if bot can generate signals
"""

import os
from dotenv import load_dotenv

def test_trading_readiness():
    print("🔬 TRADING READINESS TEST")
    print("=" * 50)
    
    load_dotenv()
    
    # Check critical settings
    settings = {
        'MIN_CONFIDENCE': os.getenv('MIN_CONFIDENCE'),
        'RISK_PER_TRADE': os.getenv('RISK_PER_TRADE'),
        'RISK_TOLERANCE': os.getenv('RISK_TOLERANCE'),
        'TRADING_MODE': os.getenv('TRADING_MODE')
    }
    
    print("📊 UPDATED SETTINGS:")
    for key, value in settings.items():
        print(f"   {key}: {value}")
    
    print()
    print("🎯 AGGRESSIVENESS LEVEL:")
    
    min_conf = float(settings['MIN_CONFIDENCE'])
    risk_tol = float(settings['RISK_TOLERANCE'])
    
    if min_conf <= 0.60:
        print("   ✅ MIN_CONFIDENCE: Very aggressive (good for signals)")
    elif min_conf <= 0.65:
        print("   ⚡ MIN_CONFIDENCE: Moderately aggressive")
    else:
        print("   ⚠️  MIN_CONFIDENCE: Still conservative")
    
    if risk_tol >= 0.04:
        print("   ✅ RISK_TOLERANCE: High (more opportunities)")
    elif risk_tol >= 0.03:
        print("   ⚡ RISK_TOLERANCE: Moderate")
    else:
        print("   ⚠️  RISK_TOLERANCE: Conservative")
    
    print()
    print("🚀 RESTART INSTRUCTIONS:")
    print("1. Stop current bot (Ctrl+C)")
    print("2. Restart: py start_50k_bot.py")
    print("3. Monitor: py live_monitor.py")
    print()
    print("💡 With MIN_CONFIDENCE=0.60, you should see more signals!")

if __name__ == "__main__":
    test_trading_readiness()
