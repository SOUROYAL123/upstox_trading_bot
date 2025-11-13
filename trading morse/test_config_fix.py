#!/usr/bin/env python3
"""
Test if MIN_CONFIDENCE fix is working
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

# Load environment
load_dotenv()

print("🔍 TESTING CONFIGURATION FIX")
print("=" * 50)

try:
    from nse500_live_trading_production import LiveTradingConfig
    
    print("1. Loading from .env file...")
    config = LiveTradingConfig.from_env()
    
    print(f"✅ MIN_CONFIDENCE loaded: {config.min_confidence}")
    print(f"✅ RISK_PER_TRADE: {config.risk_per_trade}")
    print(f"✅ RISK_TOLERANCE: {config.risk_tolerance}")
    
    # Test the actual .env values
    direct_min_conf = float(os.getenv("MIN_CONFIDENCE", "not found"))
    print(f"✅ Direct .env MIN_CONFIDENCE: {direct_min_conf}")
    
    if config.min_confidence == direct_min_conf:
        print("🎯 SUCCESS: Configuration is loading .env correctly!")
    else:
        print("❌ PROBLEM: Configuration not matching .env")
        
    print()
    print("2. Testing signal threshold...")
    
    # Test if signal generation will use the correct threshold
    if config.min_confidence <= 0.55:
        print("🔥 ULTRA-AGGRESSIVE: Should generate many signals!")
    elif config.min_confidence <= 0.60:
        print("⚡ VERY AGGRESSIVE: Should generate signals!")
    elif config.min_confidence <= 0.65:
        print("🎯 AGGRESSIVE: Should generate some signals")
    else:
        print("⚠️  STILL CONSERVATIVE: May generate few signals")
    
except Exception as e:
    print(f"❌ Error: {e}")

print()
print("💡 EXPECTED RESULT:")
print("After fixing the hardcoded confidence threshold,")
print("the bot should now use MIN_CONFIDENCE=0.55 from .env")
print("and generate trading signals!")
