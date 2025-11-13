#!/usr/bin/env python3
"""
Trading Bot Status Dashboard
Shows current status of the ₹50K NSE trading bot
"""

import os
import sqlite3
import psutil
from datetime import datetime
import time

def check_bot_process():
    """Check if trading bot is running"""
    print("🔍 CHECKING TRADING BOT PROCESS...")
    
    bot_running = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if 'live_trading_bot.py' in cmdline or 'trading_bot.py' in cmdline:
                print(f"✅ Trading bot found: PID {proc.info['pid']}")
                print(f"   Command: {cmdline}")
                bot_running = True
                break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if not bot_running:
        print("❌ Trading bot not running!")
        print("💡 Start with: py live_trading_bot.py")
    
    return bot_running

def check_database_status():
    """Check database content"""
    print("\n📊 DATABASE STATUS:")
    
    if not os.path.exists('live_trading_bot.db'):
        print("❌ Database not found!")
        return False
    
    try:
        conn = sqlite3.connect('live_trading_bot.db')
        cursor = conn.cursor()
        
        # Get database size
        db_size = os.path.getsize('live_trading_bot.db')
        print(f"💾 Database size: {db_size:,} bytes")
        
        # Check all tables
        tables = ['positions', 'live_trades', 'trading_sessions', 'risk_events']
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"📋 {table}: {count} records")
            except Exception as e:
                print(f"❌ {table}: Error - {e}")
        
        # Check last activity
        cursor.execute("""
            SELECT MAX(timestamp) FROM (
                SELECT timestamp FROM live_trades
                UNION ALL
                SELECT created_at as timestamp FROM trading_sessions
            )
        """)
        last_activity = cursor.fetchone()[0]
        
        if last_activity:
            print(f"🕒 Last activity: {last_activity}")
        else:
            print("🕒 No trading activity recorded")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_log_files():
    """Check log file status"""
    print("\n📄 LOG FILES:")
    
    log_files = ['live_trading.log', 'trading_bot.log', 'upstox_api.log']
    
    for log_file in log_files:
        if os.path.exists(log_file):
            size = os.path.getsize(log_file)
            mod_time = datetime.fromtimestamp(os.path.getmtime(log_file))
            print(f"📝 {log_file}: {size:,} bytes (modified: {mod_time.strftime('%H:%M:%S')})")
            
            # Show last few lines if file has content
            if size > 0:
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()[-3:]  # Last 3 lines
                        for line in lines:
                            print(f"   {line.strip()}")
                except Exception as e:
                    print(f"   Error reading: {e}")
        else:
            print(f"❌ {log_file}: Not found")

def check_market_hours():
    """Check if market is open"""
    print("\n⏰ MARKET STATUS:")
    
    now = datetime.now()
    current_time = now.time()
    weekday = now.weekday()  # 0=Monday, 6=Sunday
    
    # NSE timing: 9:15 AM to 3:30 PM, Monday to Friday
    market_open = current_time >= datetime.strptime('09:15', '%H:%M').time()
    market_close = current_time <= datetime.strptime('15:30', '%H:%M').time()
    is_weekday = weekday < 5  # Monday to Friday
    
    if is_weekday and market_open and market_close:
        print("🟢 Market is OPEN")
        # Calculate time until market close
        close_time = datetime.combine(now.date(), datetime.strptime('15:30', '%H:%M').time())
        time_left = close_time - now
        print(f"⏳ Time until close: {time_left}")
    else:
        print("🔴 Market is CLOSED")
        if not is_weekday:
            print("📅 Weekend - Market closed")
        elif current_time < datetime.strptime('09:15', '%H:%M').time():
            print("🌅 Before market open (opens at 9:15 AM)")
        else:
            print("🌅 After market close (closed at 3:30 PM)")

def main():
    print("=" * 60)
    print("🚀 TRADING BOT STATUS DASHBOARD")
    print(f"🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Check environment
    from dotenv import load_dotenv
    load_dotenv()
    
    trading_mode = os.getenv('TRADING_MODE', 'unknown')
    capital = os.getenv('CAPITAL_AMOUNT', 'unknown')
    
    print(f"🤖 Trading Mode: {trading_mode}")
    print(f"💰 Capital: ₹{capital}")
    
    # Run all checks
    bot_running = check_bot_process()
    db_ok = check_database_status()
    check_log_files()
    check_market_hours()
    
    print("\n" + "=" * 60)
    
    if not bot_running:
        print("🚨 ACTION NEEDED: Start the trading bot!")
        print("   Command: py live_trading_bot.py")
    elif not db_ok:
        print("🚨 ACTION NEEDED: Database issues detected!")
    elif trading_mode != 'live':
        print("⚠️  WARNING: Not in live trading mode!")
    else:
        print("✅ All systems appear operational")
        if os.path.getsize('live_trading_bot.db') <= 8192:  # Small database
            print("💡 Bot is running but no trades yet - this is normal during startup")

if __name__ == "__main__":
    main()
