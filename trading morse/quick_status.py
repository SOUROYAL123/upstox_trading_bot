#!/usr/bin/env python3
"""
Simple Trading Bot Status Check
"""

import os
import sqlite3
from datetime import datetime

def main():
    print("=" * 50)
    print("🚀 TRADING BOT STATUS")
    print(f"🕒 {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 50)
    
    # Environment check
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        trading_mode = os.getenv('TRADING_MODE', 'unknown')
        capital = os.getenv('CAPITAL_AMOUNT', 'unknown')
        
        print(f"🤖 Mode: {trading_mode}")
        print(f"💰 Capital: ₹{capital}")
    except Exception as e:
        print(f"❌ .env error: {e}")
    
    # Database check
    print("\n📊 DATABASE STATUS:")
    if os.path.exists('live_trading_bot.db'):
        size = os.path.getsize('live_trading_bot.db')
        print(f"✅ Database found ({size:,} bytes)")
        
        try:
            conn = sqlite3.connect('live_trading_bot.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM positions WHERE quantity != 0")
            positions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM live_trades")
            trades = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM live_trades WHERE date(timestamp) = date('now')")
            today_trades = cursor.fetchone()[0]
            
            print(f"📈 Open positions: {positions}")
            print(f"📋 Total trades: {trades}")
            print(f"📅 Today's trades: {today_trades}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Database error: {e}")
    else:
        print("❌ Database not found!")
    
    # Log check
    print("\n📄 LOG STATUS:")
    if os.path.exists('live_trading.log'):
        size = os.path.getsize('live_trading.log')
        mod_time = datetime.fromtimestamp(os.path.getmtime('live_trading.log'))
        print(f"📝 Log file: {size:,} bytes (updated {mod_time.strftime('%H:%M:%S')})")
    else:
        print("❌ No log file found")
    
    # Market hours
    print("\n⏰ MARKET CHECK:")
    now = datetime.now()
    current_time = now.time()
    weekday = now.weekday()
    
    market_open = current_time >= datetime.strptime('09:15', '%H:%M').time()
    market_close = current_time <= datetime.strptime('15:30', '%H:%M').time()
    is_weekday = weekday < 5
    
    if is_weekday and market_open and market_close:
        print("🟢 Market is OPEN")
    else:
        print("🔴 Market is CLOSED")
    
    print("\n" + "=" * 50)
    
    # Status summary
    bot_files = ['start_50k_bot.py', 'launch_live_bot.py']
    bot_exists = any(os.path.exists(f) for f in bot_files)
    
    if not bot_exists:
        print("❌ No trading bot file found!")
    elif not os.path.exists('live_trading_bot.db'):
        print("⚠️  Bot file exists but database missing")
        print("💡 Start bot with: py start_50k_bot.py")
    elif os.path.getsize('live_trading_bot.db') <= 8192:
        print("🤖 Bot configured but no trading data yet")
        print("💡 Start bot with: py start_50k_bot.py")
    else:
        print("✅ System appears ready")

if __name__ == "__main__":
    main()
