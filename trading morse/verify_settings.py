#!/usr/bin/env python3
"""
Settings Verification - Check current trading settings
"""

import os
from dotenv import load_dotenv

def main():
    print("🔍 CURRENT TRADING SETTINGS VERIFICATION")
    print("=" * 50)
    
    load_dotenv()
    
    critical_settings = {
        'TRADING_MODE': os.getenv('TRADING_MODE'),
        'MIN_CONFIDENCE': os.getenv('MIN_CONFIDENCE'),
        'RISK_PER_TRADE': os.getenv('RISK_PER_TRADE'), 
        'RISK_TOLERANCE': os.getenv('RISK_TOLERANCE'),
        'CAPITAL_AMOUNT': os.getenv('CAPITAL_AMOUNT'),
        'MAX_POSITION_SIZE': os.getenv('MAX_POSITION_SIZE')
    }
    
    print("📊 CORE SETTINGS:")
    for key, value in critical_settings.items():
        icon = "🔥" if key in ['MIN_CONFIDENCE', 'RISK_PER_TRADE', 'RISK_TOLERANCE'] else "💰"
        print(f"{icon} {key}: {value}")
    
    # Check aggressiveness level
    print("\n🎯 AGGRESSIVENESS ANALYSIS:")
    
    try:
        min_conf = float(critical_settings['MIN_CONFIDENCE'] or '0.65')
        risk_per_trade = float(critical_settings['RISK_PER_TRADE'] or '0.02')
        risk_tol = float(critical_settings['RISK_TOLERANCE'] or '0.03')
        
        print(f"MIN_CONFIDENCE: {min_conf:.2f}", end="")
        if min_conf <= 0.55:
            print(" 🔥 ULTRA AGGRESSIVE")
        elif min_conf <= 0.60:
            print(" ⚡ VERY AGGRESSIVE") 
        elif min_conf <= 0.65:
            print(" 🎯 AGGRESSIVE")
        else:
            print(" ⚠️  STILL CONSERVATIVE")
        
        print(f"RISK_PER_TRADE: {risk_per_trade:.3f}", end="")
        if risk_per_trade >= 0.03:
            print(" 🔥 HIGH RISK")
        elif risk_per_trade >= 0.025:
            print(" ⚡ MEDIUM-HIGH RISK")
        else:
            print(" 🛡️ CONSERVATIVE RISK")
            
        print(f"RISK_TOLERANCE: {risk_tol:.3f}", end="")
        if risk_tol >= 0.05:
            print(" 🔥 VERY HIGH")
        elif risk_tol >= 0.04:
            print(" ⚡ HIGH")
        else:
            print(" 🛡️ MODERATE")
        
    except (TypeError, ValueError) as e:
        print(f"❌ Error parsing settings: {e}")
    
    print("\n🚨 EMERGENCY STATUS:")
    emergency_settings = [
        'ENABLE_AGGRESSIVE_MODE',
        'FORCE_SIGNAL_GENERATION', 
        'EMERGENCY_TRADING_MODE'
    ]
    
    for setting in emergency_settings:
        value = os.getenv(setting, 'false')
        status = "✅ ENABLED" if value.lower() == 'true' else "❌ DISABLED"
        print(f"🔧 {setting}: {status}")
    
    print("\n" + "=" * 50)
    print("🚀 RESTART COMMAND: py start_50k_bot.py")
    print("👁️ MONITOR COMMAND: py live_monitor.py") 
    print("=" * 50)
    
    # Prediction
    if min_conf <= 0.55 and risk_per_trade >= 0.03:
        print("💥 PREDICTION: High chance of trades with these settings!")
    elif min_conf <= 0.60:
        print("⚡ PREDICTION: Should generate some trades")
    else:
        print("⚠️  PREDICTION: May still be too conservative")

if __name__ == "__main__":
    main()
