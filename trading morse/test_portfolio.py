#!/usr/bin/env python3
print("✅ PORTFOLIO VIEWER TEST")
print("🔍 Checking database...")

import os
import sqlite3
from datetime import datetime

# Check if database exists
db_files = ['live_trading_bot.db', 'trading_data.db']
db_found = False

for db_file in db_files:
    if os.path.exists(db_file):
        print(f"✅ Found database: {db_file}")
        db_found = True
        
        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            
            # Check positions
            cursor.execute("SELECT COUNT(*) FROM positions WHERE quantity != 0")
            positions_count = cursor.fetchone()[0]
            print(f"📊 Open positions: {positions_count}")
            
            # Check trades
            cursor.execute("SELECT COUNT(*) FROM live_trades")
            trades_count = cursor.fetchone()[0]
            print(f"📋 Total trades: {trades_count}")
            
            # Check today's trades
            cursor.execute("SELECT COUNT(*) FROM live_trades WHERE date(timestamp) = date('now')")
            today_trades = cursor.fetchone()[0]
            print(f"📅 Today's trades: {today_trades}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Database error: {e}")
        
        break

if not db_found:
    print("❌ No database found!")
    print("💡 Make sure the trading bot is running")

print("\n🔍 Checking .env configuration...")
try:
    from dotenv import load_dotenv
    load_dotenv()
    
    trading_mode = os.getenv('TRADING_MODE', 'unknown')
    capital = os.getenv('CAPITAL_AMOUNT', 'unknown')
    print(f"🤖 Trading mode: {trading_mode}")
    print(f"💰 Capital: ₹{capital}")
    
except Exception as e:
    print(f"❌ .env error: {e}")

print("\n✅ Portfolio viewer test complete!")
