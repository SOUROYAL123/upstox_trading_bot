#!/usr/bin/env python3
"""
Deep Trading Analysis - Why No Trades Are Happening
Comprehensive analysis of trading bot behavior and market conditions
"""

import os
import sqlite3
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

def analyze_trading_inactivity():
    print("🔍" + "="*70 + "🔍")
    print("   DEEP TRADING ANALYSIS - WHY NO TRADES?")
    print("🔍" + "="*70 + "🔍")
    print()
    
    load_dotenv()
    
    print("1️⃣ BOT PROCESS STATUS:")
    print("-" * 40)
    
    # Check if bot is actually running
    import psutil
    bot_running = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if any(bot_name in cmdline for bot_name in ['start_50k_bot.py', 'launch_live_bot.py', 'trading_bot']):
                print(f"✅ Bot process found: PID {proc.info['pid']}")
                print(f"   Command: {cmdline}")
                bot_running = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if not bot_running:
        print("❌ NO TRADING BOT PROCESS RUNNING!")
        print("   This is the primary reason for no trades.")
        print("   🚀 Solution: Start the bot with: py start_50k_bot.py")
        return False
    
    print("2️⃣ CONFIGURATION ANALYSIS:")
    print("-" * 40)
    
    config = {
        'TRADING_MODE': os.getenv('TRADING_MODE'),
        'MIN_CONFIDENCE': float(os.getenv('MIN_CONFIDENCE', 0.65)),
        'RISK_PER_TRADE': float(os.getenv('RISK_PER_TRADE', 0.025)),
        'CAPITAL_AMOUNT': float(os.getenv('CAPITAL_AMOUNT', 50000)),
        'MAX_POSITION_SIZE': float(os.getenv('MAX_POSITION_SIZE', 8000))
    }
    
    for key, value in config.items():
        print(f"📊 {key}: {value}")
    
    # Analyze if settings are too conservative
    issues = []
    if config['MIN_CONFIDENCE'] > 0.70:
        issues.append("MIN_CONFIDENCE too high - consider 0.60-0.65")
    if config['RISK_PER_TRADE'] < 0.02:
        issues.append("RISK_PER_TRADE too low - consider 0.025-0.03")
    
    if issues:
        print("\n⚠️  POTENTIAL CONFIGURATION ISSUES:")
        for issue in issues:
            print(f"   • {issue}")
    else:
        print("\n✅ Configuration looks reasonable for trading")
    
    print("\n3️⃣ DATABASE ANALYSIS:")
    print("-" * 40)
    
    if not os.path.exists('live_trading_bot.db'):
        print("❌ Database not found! Bot hasn't been initialized.")
        return False
    
    conn = sqlite3.connect('live_trading_bot.db')
    cursor = conn.cursor()
    
    # Check for any trading activity
    cursor.execute("SELECT COUNT(*) FROM live_trades")
    total_trades = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM trading_sessions")
    sessions = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM positions WHERE quantity != 0")
    open_positions = cursor.fetchone()[0]
    
    print(f"📊 Total Trades: {total_trades}")
    print(f"📊 Trading Sessions: {sessions}")
    print(f"📊 Open Positions: {open_positions}")
    
    if total_trades == 0 and sessions == 0:
        print("\n❌ NO TRADING ACTIVITY RECORDED")
        print("   This suggests the bot either:")
        print("   • Hasn't been started yet")
        print("   • Is running but not finding trading opportunities")
        print("   • Has configuration issues preventing trades")
    
    conn.close()
    
    print("\n4️⃣ MARKET HOURS CHECK:")
    print("-" * 40)
    
    now = datetime.now()
    current_time = now.time()
    weekday = now.weekday()
    
    market_open = current_time >= datetime.strptime('09:15', '%H:%M').time()
    market_close = current_time <= datetime.strptime('15:30', '%H:%M').time()
    is_weekday = weekday < 5
    
    if is_weekday and market_open and market_close:
        print("✅ Market is OPEN - Perfect time for trading")
    else:
        print("❌ Market is CLOSED")
        if not is_weekday:
            print("   📅 Weekend - No trading possible")
        elif current_time < datetime.strptime('09:15', '%H:%M').time():
            print("   🌅 Before market open (9:15 AM)")
        else:
            print("   🌅 After market close (3:30 PM)")
        print("   ⏰ This explains why no trades are happening")
        return False
    
    print("\n5️⃣ LOG FILE ANALYSIS:")
    print("-" * 40)
    
    log_files = ['live_trading.log', 'trading_bot.log', 'bot.log']
    log_found = False
    
    for log_file in log_files:
        if os.path.exists(log_file):
            size = os.path.getsize(log_file)
            print(f"📝 {log_file}: {size:,} bytes")
            
            if size > 0:
                log_found = True
                print(f"   📋 Last modified: {datetime.fromtimestamp(os.path.getmtime(log_file))}")
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        if lines:
                            print(f"   📄 Last few lines:")
                            for line in lines[-3:]:
                                print(f"      {line.strip()}")
                except Exception as e:
                    print(f"   ❌ Error reading log: {e}")
            else:
                print(f"   📄 {log_file}: Empty file")
    
    if not log_found:
        print("❌ No log files with content found")
        print("   This suggests the bot hasn't been running")
    
    return True

def provide_solutions():
    print("\n🚀 SOLUTIONS TO GET TRADING:")
    print("-" * 70)
    
    print("IMMEDIATE ACTIONS:")
    print("1. 🚀 START THE BOT:")
    print("   py start_50k_bot.py")
    print()
    
    print("2. 👁️ MONITOR IN REAL-TIME:")
    print("   py live_monitor.py")
    print()
    
    print("3. 🔍 CHECK FOR SIGNALS:")
    print("   py signal_diagnostic.py")
    print()
    
    print("ALTERNATIVE APPROACH - MANUAL TESTING:")
    print("4. 📊 Check if signal generation works:")
    print("   py -c \"from start_50k_bot import *; print('Testing signal generation...')\"")
    print()
    
    print("5. 🎯 Create test trading scenario:")
    print("   Consider creating a test with simulated market data")
    print()
    
    print("TROUBLESHOOTING STEPS:")
    print("6. ✅ Verify API connections:")
    print("   Check Upstox API credentials and connectivity")
    print()
    
    print("7. 📈 Lower confidence threshold further:")
    print("   Edit .env: MIN_CONFIDENCE=0.60 (from current 0.65)")
    print()
    
    print("8. 🔧 Check bot startup errors:")
    print("   Run: py start_50k_bot.py and watch for error messages")

def main():
    analyze_trading_inactivity()
    provide_solutions()
    
    print("\n" + "="*70)
    print("💡 MOST LIKELY CAUSE: Bot is not running!")
    print("   Start with: py start_50k_bot.py")
    print("   Then monitor with: py live_monitor.py")
    print("="*70)

if __name__ == "__main__":
    main()
