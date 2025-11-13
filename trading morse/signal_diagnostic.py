#!/usr/bin/env python3
"""
Trading Signal Diagnostic Tool
Analyzes why the bot isn't generating trading signals
"""

import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

def main():
    print("🔍" + "="*60 + "🔍")
    print("   TRADING SIGNAL DIAGNOSTIC TOOL")
    print("🔍" + "="*60 + "🔍")
    print()
    
    # Load configuration
    load_dotenv()
    
    print("📊 CURRENT CONFIGURATION:")
    print("-" * 40)
    config = {
        'TRADING_MODE': os.getenv('TRADING_MODE', 'unknown'),
        'CAPITAL_AMOUNT': os.getenv('CAPITAL_AMOUNT', '50000'),
        'MIN_CONFIDENCE': os.getenv('MIN_CONFIDENCE', '0.72'),
        'RISK_PER_TRADE': os.getenv('RISK_PER_TRADE', '0.02'),
        'RISK_TOLERANCE': os.getenv('RISK_TOLERANCE', '0.03'),
        'MAX_POSITION_SIZE': os.getenv('MAX_POSITION_SIZE', '8000'),
        'MAX_POSITIONS': os.getenv('MAX_POSITIONS', '6'),
        'CYCLE_INTERVAL_SEC': os.getenv('CYCLE_INTERVAL_SEC', '150')
    }
    
    for key, value in config.items():
        print(f"{key}: {value}")
    
    print()
    print("🎯 SIGNAL GENERATION ANALYSIS:")
    print("-" * 40)
    
    min_confidence = float(config['MIN_CONFIDENCE'])
    if min_confidence >= 0.70:
        print(f"⚠️  MIN_CONFIDENCE is very high: {min_confidence}")
        print("   This means bot only trades with 70%+ certainty")
        print("   Consider lowering to 0.65 for more opportunities")
    else:
        print(f"✅ MIN_CONFIDENCE looks reasonable: {min_confidence}")
    
    risk_per_trade = float(config['RISK_PER_TRADE'])
    if risk_per_trade <= 0.015:
        print(f"⚠️  RISK_PER_TRADE is very conservative: {risk_per_trade}")
        print("   Very low risk might reduce signal opportunities")
        print("   Consider increasing to 0.025 for more trades")
    else:
        print(f"✅ RISK_PER_TRADE looks reasonable: {risk_per_trade}")
    
    print()
    print("📈 MARKET CONDITIONS ANALYSIS:")
    print("-" * 40)
    
    # Check if we can access any recent market data
    if os.path.exists('live_trading_bot.db'):
        try:
            conn = sqlite3.connect('live_trading_bot.db')
            cursor = conn.cursor()
            
            # Check for any stored analysis data
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            print(f"📊 Database tables available: {', '.join(tables)}")
            
            # Check for any signal generation attempts
            if 'trading_sessions' in tables:
                cursor.execute("SELECT COUNT(*) FROM trading_sessions")
                sessions = cursor.fetchone()[0]
                print(f"🔄 Trading sessions recorded: {sessions}")
            
            if 'risk_events' in tables:
                cursor.execute("SELECT COUNT(*) FROM risk_events")
                risk_events = cursor.fetchone()[0]
                print(f"⚠️  Risk events recorded: {risk_events}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Database error: {e}")
    
    print()
    print("💡 RECOMMENDATIONS:")
    print("-" * 40)
    
    recommendations = []
    
    if float(config['MIN_CONFIDENCE']) >= 0.70:
        recommendations.append("Lower MIN_CONFIDENCE from 0.72 to 0.65")
    
    if float(config['RISK_PER_TRADE']) <= 0.015:
        recommendations.append("Increase RISK_PER_TRADE from 0.02 to 0.025")
    
    recommendations.extend([
        "Check if market volatility is sufficient for signals",
        "Monitor bot logs for specific signal generation details",
        "Consider testing with paper trading mode first",
        "Verify all market data feeds are working correctly"
    ])
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    print()
    print("🚀 QUICK FIXES TO TRY:")
    print("-" * 40)
    print("1. Lower confidence threshold:")
    print("   Edit .env: MIN_CONFIDENCE=0.65")
    print()
    print("2. Check current market activity:")
    print("   py quick_status.py")
    print()
    print("3. Monitor live logs:")
    print("   type live_trading.log")
    print()
    print("4. Restart bot with new settings:")
    print("   py start_50k_bot.py")
    
    print()
    print("="*60)
    print("💡 TIP: The bot may be waiting for ideal market conditions.")
    print("   This is actually good risk management with your ₹50K capital!")
    print("="*60)

if __name__ == "__main__":
    main()
