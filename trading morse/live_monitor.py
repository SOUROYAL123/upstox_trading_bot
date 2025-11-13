#!/usr/bin/env python3
"""
LIVE PORTFOLIO MONITOR - Real-time portfolio tracking
Displays live updates while the bot is running
"""

import time
import os
import sys
from datetime import datetime

def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def show_live_portfolio():
    """Show live portfolio updates"""
    clear_screen()
    
    print("🔴 LIVE PORTFOLIO MONITOR - ₹50,000 TRADING BOT")
    print("=" * 60)
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Press Ctrl+C to stop monitoring")
    print("=" * 60)
    
    cycle_count = 0
    
    try:
        while True:
            cycle_count += 1
            current_time = datetime.now().strftime('%H:%M:%S')
            
            print(f"\n🔄 CYCLE {cycle_count} - {current_time}")
            print("-" * 40)
            
            # Check if trading database exists
            db_files = ['live_trading_bot.db', 'trading_data.db']
            db_found = None
            for db_file in db_files:
                if os.path.exists(db_file):
                    db_found = db_file
                    break
            
            if db_found:
                print(f"💾 Trading database: ✅ Active ({db_found})")
                
                # Try to read basic stats from database
                try:
                    import sqlite3
                    conn = sqlite3.connect(db_found)
                    cursor = conn.cursor()
                    
                    # Get position count (positions with non-zero quantity)
                    cursor.execute("SELECT COUNT(*) FROM positions WHERE quantity != 0")
                    open_positions = cursor.fetchone()[0]
                    
                    # Get today's trades count
                    cursor.execute("SELECT COUNT(*) FROM live_trades WHERE date(timestamp) = date('now')")
                    todays_trades = cursor.fetchone()[0]
                    
                    # Get total trades
                    cursor.execute("SELECT COUNT(*) FROM live_trades")
                    total_trades = cursor.fetchone()[0]
                    
                    print(f"📊 Open Positions: {open_positions}")
                    print(f"📋 Today's Trades: {todays_trades}")
                    print(f"📈 Total Trades: {total_trades}")
                    
                    conn.close()
                except Exception as e:
                    print(f"⚠️  Database read error: {e}")
            else:
                print("💾 Trading database: ❌ Not found")
                print("   Make sure the trading bot is running")
            
            # Check if logs exist (multiple possible locations)
            log_locations = ['logs/', './', 'live_trading.log']
            logs_found = []
            
            # Check for logs directory
            if os.path.exists('logs'):
                try:
                    log_files = [f for f in os.listdir('logs') if f.endswith('.log')]
                    if log_files:
                        logs_found.extend([f"logs/{f}" for f in log_files])
                except:
                    pass
            
            # Check for log files in current directory
            current_logs = [f for f in os.listdir('.') if f.endswith('.log')]
            logs_found.extend(current_logs)
            
            if logs_found:
                print(f"📄 Log files: ✅ Found {len(logs_found)} files")
                # Show the most recent log file
                try:
                    latest_log = max(logs_found, key=lambda x: os.path.getmtime(x) if os.path.exists(x) else 0)
                    if os.path.exists(latest_log) and os.path.getsize(latest_log) > 0:
                        print(f"📝 Latest log: {latest_log}")
                        # Show last few lines if file has content
                        with open(latest_log, 'r') as f:
                            lines = f.readlines()
                            if lines:
                                last_line = lines[-1].strip()
                                print(f"📋 Last activity: {last_line[:60]}...")
                    else:
                        print(f"📝 Latest log: {latest_log} (empty)")
                except Exception as e:
                    print(f"📝 Log access error: {e}")
            else:
                print("📄 Log files: ❌ Not found")
            
            print(f"⏰ Next update in 30 seconds...")
            print("=" * 40)
            
            # Wait 30 seconds before next update
            time.sleep(30)
            
    except KeyboardInterrupt:
        print(f"\n\n🛑 Live monitoring stopped at {datetime.now().strftime('%H:%M:%S')}")
        print("💡 To check portfolio status: py portfolio_viewer.py")

def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        print("📊 LIVE PORTFOLIO MONITOR")
        print("Usage: py live_monitor.py")
        print("\nThis script shows real-time updates of your trading bot activity.")
        print("It updates every 30 seconds and shows:")
        print("  • Database status")
        print("  • Position count") 
        print("  • Order activity")
        print("  • Log file status")
        print("\nPress Ctrl+C to stop monitoring")
        return
    
    show_live_portfolio()

if __name__ == "__main__":
    main()
