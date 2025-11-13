#!/usr/bin/env python3
"""
PORTFOLIO VIEWER FOR ₹50,000 TRADING BOT
Real-time portfolio and performance monitoring
"""

import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

def get_portfolio_status():
    """Get current portfolio status from the trading database"""
    try:
        # Connect to the trading database
        db_files = ['live_trading_bot.db', 'trading_data.db']
        db_path = None
        
        for db_file in db_files:
            if os.path.exists(db_file):
                db_path = db_file
                break
        
        if not db_path:
            print("❌ Trading database not found. Make sure the bot is running.")
            return
        
        print(f"✅ Connected to database: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊" + "="*60 + "📊")
        print("   PORTFOLIO STATUS - ₹50,000 TRADING BOT")
        print("📊" + "="*60 + "📊")
        print(f"🕒 Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Get current positions
        cursor.execute("""
            SELECT symbol, quantity, average_price, current_price, 
                   unrealized_pnl, timestamp
            FROM positions 
            WHERE quantity != 0
            ORDER BY timestamp DESC
        """)
        positions = cursor.fetchall()
        
        if positions:
            print("📈 OPEN POSITIONS:")
            print("-" * 80)
            print(f"{'Symbol':<12} {'Qty':<6} {'Entry ₹':<10} {'Current ₹':<12} {'P&L ₹':<10} {'Entry Time'}")
            print("-" * 80)
            
            total_invested = 0
            total_current_value = 0
            total_pnl = 0
            
            for pos in positions:
                symbol, qty, entry_price, current_price, pnl, entry_time = pos
                invested = qty * entry_price
                current_value = qty * current_price
                
                total_invested += invested
                total_current_value += current_value
                total_pnl += pnl
                
                # Format entry time
                try:
                    if isinstance(entry_time, str):
                        entry_dt = datetime.fromisoformat(entry_time.replace('Z', '+00:00'))
                        time_str = entry_dt.strftime('%H:%M')
                    else:
                        time_str = datetime.fromtimestamp(entry_time).strftime('%H:%M')
                except:
                    time_str = "N/A"
                
                # Color code P&L
                pnl_color = "🟢" if pnl >= 0 else "🔴"
                print(f"{symbol:<12} {qty:<6} {entry_price:<10.2f} {current_price:<12.2f} {pnl_color}{pnl:<9.2f} {time_str}")
            
            print("-" * 80)
            print(f"{'TOTAL':<12} {'':<6} {total_invested:<10.2f} {total_current_value:<12.2f} {total_pnl:<10.2f}")
            
            # Portfolio metrics
            if total_invested > 0:
                portfolio_return = (total_pnl / total_invested) * 100
                print(f"\n📊 PORTFOLIO METRICS:")
                print(f"   💰 Total Invested: ₹{total_invested:,.2f}")
                print(f"   💎 Current Value: ₹{total_current_value:,.2f}")
                print(f"   📈 Total P&L: ₹{total_pnl:,.2f} ({portfolio_return:+.2f}%)")
        else:
            print("📈 NO OPEN POSITIONS")
            print("   Portfolio is currently cash. Bot is analyzing market for opportunities.")
        
        print()
        
        # Get today's trading activity
        cursor.execute("""
            SELECT symbol, action, quantity, entry_price, timestamp, status
            FROM live_trades 
            WHERE date(timestamp) = date('now')
            ORDER BY timestamp DESC
            LIMIT 10
        """)
        orders = cursor.fetchall()
        
        if orders:
            print("📋 TODAY'S TRADING ACTIVITY:")
            print("-" * 70)
            print(f"{'Time':<8} {'Action':<6} {'Symbol':<12} {'Qty':<6} {'Price ₹':<10} {'Status'}")
            print("-" * 70)
            
            for order in orders:
                symbol, action, qty, price, timestamp, status = order
                try:
                    if isinstance(timestamp, str):
                        time_dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        time_str = time_dt.strftime('%H:%M')
                    else:
                        time_str = datetime.fromtimestamp(timestamp).strftime('%H:%M')
                except:
                    time_str = "N/A"
                    
                status_color = "✅" if status == "COMPLETED" else "⏳" if status == "PENDING" else "❌"
                print(f"{time_str:<8} {action:<6} {symbol:<12} {qty:<6} {price:<10.2f} {status_color}{status}")
        else:
            print("📋 NO TRADING ACTIVITY TODAY")
            print("   Bot is in analysis mode, waiting for trading opportunities.")
        
        print()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error reading portfolio data: {e}")
        print("💡 Make sure the trading bot is running and has created the database.")

def show_performance_stats():
    """Show detailed performance statistics"""
    try:
        db_files = ['live_trading_bot.db', 'trading_data.db']
        db_path = None
        
        for db_file in db_files:
            if os.path.exists(db_file):
                db_path = db_file
                break
        
        if not db_path:
            print("❌ Trading database not found.")
            return
            
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n📊 PERFORMANCE STATISTICS:")
        print("-" * 50)
        
        # Get total trades
        cursor.execute("SELECT COUNT(*) FROM live_trades")
        total_trades = cursor.fetchone()[0]
        
        # Get completed trades
        cursor.execute("SELECT COUNT(*) FROM live_trades WHERE status = 'COMPLETED'")
        completed_trades = cursor.fetchone()[0]
        
        # Get today's stats
        cursor.execute("""
            SELECT COUNT(*), 
                   COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END)
            FROM live_trades 
            WHERE date(timestamp) = date('now')
        """)
        today_total, today_completed = cursor.fetchone()
        
        # Get session info
        cursor.execute("SELECT COUNT(*), AVG(total_pnl) FROM trading_sessions")
        sessions_count, avg_pnl = cursor.fetchone()
        
        print(f"📊 Total Trades: {total_trades}")
        print(f"✅ Completed Trades: {completed_trades}")
        print(f"📅 Today's Trades: {today_total} ({today_completed} completed)")
        print(f"🎯 Trading Sessions: {sessions_count or 0}")
        if avg_pnl:
            print(f"📈 Average Session P&L: ₹{avg_pnl:.2f}")
        
        # Get risk events
        cursor.execute("SELECT COUNT(*) FROM risk_events")
        risk_events = cursor.fetchone()[0]
        if risk_events > 0:
            print(f"⚠️  Risk Events: {risk_events}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error reading performance data: {e}")

def show_account_summary():
    """Show account balance and limits"""
    try:
        load_dotenv()
        
        print("\n💰 ACCOUNT CONFIGURATION:")
        print("-" * 40)
        
        capital = os.getenv('CAPITAL_AMOUNT', '50000')
        max_loss = os.getenv('MAX_DAILY_LOSS', '2500')
        max_profit = os.getenv('MAX_DAILY_PROFIT', '5000')
        max_position = os.getenv('MAX_POSITION_SIZE', '8000')
        max_positions = os.getenv('MAX_POSITIONS', '6')
        trading_mode = os.getenv('TRADING_MODE', 'paper')
        
        print(f"💎 Capital Amount: ₹{float(capital):,.0f}")
        print(f"🛡️  Max Daily Loss: ₹{float(max_loss):,.0f} ({float(max_loss)/float(capital)*100:.1f}%)")
        print(f"🎯 Max Daily Profit: ₹{float(max_profit):,.0f} ({float(max_profit)/float(capital)*100:.1f}%)")
        print(f"📊 Max Position Size: ₹{float(max_position):,.0f} ({float(max_position)/float(capital)*100:.1f}%)")
        print(f"🔢 Max Positions: {max_positions}")
        print(f"🤖 Trading Mode: {trading_mode.upper()}")
        
        # Calculate risk metrics
        risk_per_position = (float(max_position) / float(capital)) * 100
        total_risk_exposure = (float(max_positions) * float(max_position) / float(capital)) * 100
        
        print(f"\n🎲 RISK ANALYSIS:")
        print(f"   Risk per position: {risk_per_position:.1f}% of capital")
        print(f"   Max exposure: {total_risk_exposure:.1f}% of capital")
        print(f"   Safety buffer: {100 - total_risk_exposure:.1f}% of capital")
        
    except Exception as e:
        print(f"❌ Error reading account info: {e}")

def main():
    """Main function to display all portfolio information"""
    print("🔍 Fetching portfolio status...")
    get_portfolio_status()
    show_performance_stats()
    show_account_summary()
    
    print("\n" + "="*60)
    print("💡 TIP: Run this script anytime to check your portfolio:")
    print("   py portfolio_viewer.py")
    print("="*60)

if __name__ == "__main__":
    main()
