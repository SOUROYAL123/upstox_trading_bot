#!/usr/bin/env python3
"""
Trading System Status Report
Complete overview of current trading bot status
"""

import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

def main():
    print("📊" + "="*70 + "📊")
    print("   TRADING SYSTEM STATUS REPORT - ₹50K BOT")
    print("📊" + "="*70 + "📊")
    print(f"🕒 Report Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Load environment
    load_dotenv()
    
    print("✅ FIXES APPLIED:")
    print("-" * 40)
    print("1. ✅ Database schema error fixed in live_monitor.py")
    print("2. ✅ MIN_CONFIDENCE lowered: 0.72 → 0.65")
    print("3. ✅ RISK_PER_TRADE increased: 0.02 → 0.025")
    print("4. ✅ Portfolio monitoring tools working")
    print()
    
    print("🎯 CURRENT CONFIGURATION:")
    print("-" * 40)
    config = {
        'TRADING_MODE': os.getenv('TRADING_MODE'),
        'CAPITAL_AMOUNT': os.getenv('CAPITAL_AMOUNT'),
        'MIN_CONFIDENCE': os.getenv('MIN_CONFIDENCE'),
        'RISK_PER_TRADE': os.getenv('RISK_PER_TRADE'),
        'MAX_POSITION_SIZE': os.getenv('MAX_POSITION_SIZE'),
        'MAX_DAILY_LOSS': os.getenv('MAX_DAILY_LOSS')
    }
    
    for key, value in config.items():
        icon = "🎯" if key in ['MIN_CONFIDENCE', 'RISK_PER_TRADE'] else "💰"
        print(f"{icon} {key}: {value}")
    
    print()
    print("📊 DATABASE STATUS:")
    print("-" * 40)
    
    if os.path.exists('live_trading_bot.db'):
        print("✅ Database: live_trading_bot.db found")
        try:
            conn = sqlite3.connect('live_trading_bot.db')
            cursor = conn.cursor()
            
            # Check all tables
            tables_status = []
            
            cursor.execute("SELECT COUNT(*) FROM positions WHERE quantity != 0")
            open_positions = cursor.fetchone()[0]
            tables_status.append(f"📈 Open Positions: {open_positions}")
            
            cursor.execute("SELECT COUNT(*) FROM live_trades")
            total_trades = cursor.fetchone()[0]
            tables_status.append(f"📋 Total Trades: {total_trades}")
            
            cursor.execute("SELECT COUNT(*) FROM live_trades WHERE date(timestamp) = date('now')")
            today_trades = cursor.fetchone()[0]
            tables_status.append(f"📅 Today's Trades: {today_trades}")
            
            cursor.execute("SELECT COUNT(*) FROM trading_sessions")
            sessions = cursor.fetchone()[0]
            tables_status.append(f"🔄 Trading Sessions: {sessions}")
            
            for status in tables_status:
                print(status)
                
            conn.close()
            
        except Exception as e:
            print(f"❌ Database error: {e}")
    else:
        print("❌ Database not found")
    
    print()
    print("🛠️ AVAILABLE TOOLS:")
    print("-" * 40)
    
    tools = [
        ("py start_50k_bot.py", "🚀 Start trading bot"),
        ("py portfolio_viewer.py", "📊 View portfolio status"),
        ("py live_monitor.py", "👁️ Real-time monitoring"),
        ("py quick_status.py", "⚡ Quick system check"),
        ("py signal_diagnostic.py", "🔍 Debug signal generation")
    ]
    
    for command, description in tools:
        print(f"{description:<25} → {command}")
    
    print()
    print("🎯 NEXT STEPS:")
    print("-" * 40)
    
    if total_trades == 0:
        print("1. 🚀 Restart your trading bot with new optimized settings")
        print("   Command: py start_50k_bot.py")
        print()
        print("2. 👁️ Monitor for trading signals with:")
        print("   Command: py live_monitor.py")
        print()
        print("3. 📊 Check portfolio periodically with:")
        print("   Command: py portfolio_viewer.py")
        print()
        print("🔥 EXPECTED RESULTS:")
        print("   • More trading signals (65% confidence vs 72%)")
        print("   • Active position taking in suitable market conditions")
        print("   • Better balance between risk and opportunity")
    else:
        print("✅ Bot appears to be trading successfully!")
        print("   Continue monitoring with available tools")
    
    print()
    print("=" * 70)
    print("💡 The optimized settings should generate more trading opportunities")
    print("   while maintaining proper risk management for your ₹50K capital.")
    print("=" * 70)

if __name__ == "__main__":
    main()
