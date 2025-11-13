#!/usr/bin/env python3
"""
🚀 ENHANCED PORTFOLIO VIEWER WITH NIFTY 500 TRACKING
Advanced portfolio monitoring with comprehensive market overview
"""

import os
import sys
import sqlite3
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
from dotenv import load_dotenv

class EnhancedPortfolioViewer:
    def __init__(self):
        """Initialize enhanced portfolio viewer"""
        load_dotenv()
        
        # API Configuration
        self.api_key = os.getenv('UPSTOX_API_KEY', '')
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.base_url = "https://api.upstox.com/v2"
        
        # Database paths
        self.trading_db = "live_trading_bot.db"
        self.nifty_db = "nifty500_tracker.db"
        
        # Initialize tracking database
        self.init_market_database()
        
        print("🚀 Enhanced Portfolio Viewer with Nifty 500 tracking initialized")

    def init_market_database(self):
        """Initialize market tracking database"""
        try:
            conn = sqlite3.connect(self.nifty_db)
            cursor = conn.cursor()
            
            # Market overview table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS market_overview (
                    date DATE PRIMARY KEY,
                    nifty_50 REAL,
                    nifty_500 REAL,
                    total_volume REAL,
                    advances INTEGER,
                    declines INTEGER,
                    unchanged INTEGER,
                    market_sentiment TEXT,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Sector performance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sector_performance (
                    sector TEXT,
                    date DATE,
                    avg_change REAL,
                    volume REAL,
                    stock_count INTEGER,
                    PRIMARY KEY (sector, date)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"⚠️ Market database setup error: {e}")

    def get_portfolio_summary(self) -> Dict:
        """Get current portfolio summary from trading database"""
        try:
            if not os.path.exists(self.trading_db):
                return {"error": "Trading database not found"}
            
            conn = sqlite3.connect(self.trading_db)
            cursor = conn.cursor()
            
            # Get current positions
            cursor.execute("""
                SELECT symbol, quantity, entry_price, current_price, 
                       (current_price - entry_price) * quantity as pnl,
                       ((current_price - entry_price) / entry_price * 100) as pnl_percent
                FROM positions 
                WHERE quantity != 0
                ORDER BY pnl DESC
            """)
            
            positions = cursor.fetchall()
            
            # Get account balance
            cursor.execute("SELECT balance FROM account_balance ORDER BY timestamp DESC LIMIT 1")
            balance_row = cursor.fetchone()
            balance = balance_row[0] if balance_row else 0.0
            
            # Get today's trading activity
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT COUNT(*) as trades, SUM(pnl) as day_pnl
                FROM live_trades 
                WHERE DATE(timestamp) = ?
            """, (today,))
            
            trading_activity = cursor.fetchone()
            
            conn.close()
            
            # Calculate portfolio metrics
            total_invested = sum(pos[1] * pos[2] for pos in positions)  # quantity * entry_price
            total_current = sum(pos[1] * pos[3] for pos in positions)   # quantity * current_price
            total_pnl = sum(pos[4] for pos in positions)
            total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
            
            return {
                "balance": balance,
                "positions": positions,
                "total_invested": total_invested,
                "total_current": total_current,
                "total_pnl": total_pnl,
                "total_pnl_percent": total_pnl_percent,
                "day_trades": trading_activity[0] if trading_activity else 0,
                "day_pnl": trading_activity[1] if trading_activity and trading_activity[1] else 0
            }
            
        except Exception as e:
            print(f"❌ Error getting portfolio summary: {e}")
            return {"error": str(e)}

    def get_market_data(self, symbols: List[str]) -> Dict:
        """Fetch real-time market data"""
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            # Convert to Upstox format
            instrument_keys = [f"NSE_EQ|INE_{symbol}" for symbol in symbols[:50]]  # Limit batch size
            
            url = f"{self.base_url}/market-quote/quotes"
            response = requests.post(url, headers=headers, json={"instrument_keys": instrument_keys})
            
            if response.status_code == 200:
                return response.json().get('data', {})
            else:
                print(f"⚠️ API Error: {response.status_code}")
                return {}
                
        except Exception as e:
            print(f"❌ Market data error: {e}")
            return {}

    def get_nifty_500_overview(self) -> Dict:
        """Get Nifty 500 market overview"""
        try:
            # Get sample of Nifty 500 stocks for quick overview
            sample_stocks = [
                'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'HINDUNILVR', 'ICICIBANK', 'SBIN', 'BHARTIARTL',
                'ITC', 'KOTAKBANK', 'LT', 'HCLTECH', 'ASIANPAINT', 'AXISBANK', 'MARUTI', 'SUNPHARMA',
                'ULTRACEMCO', 'TITAN', 'NESTLEIND', 'BAJFINANCE', 'WIPRO', 'ONGC', 'NTPC', 'TECHM',
                'POWERGRID', 'TATAMOTORS', 'M&M', 'JSWSTEEL', 'INDUSINDBK', 'HDFCLIFE'
            ]
            
            market_data = self.get_market_data(sample_stocks)
            
            if not market_data:
                return {"error": "No market data available"}
            
            # Calculate market statistics
            advances = 0
            declines = 0
            unchanged = 0
            total_volume = 0
            total_change = 0
            count = 0
            
            for key, data in market_data.items():
                try:
                    change = data.get('net_change', 0)
                    volume = data.get('volume', 0)
                    
                    if change > 0:
                        advances += 1
                    elif change < 0:
                        declines += 1
                    else:
                        unchanged += 1
                    
                    total_volume += volume
                    total_change += change
                    count += 1
                    
                except Exception as e:
                    continue
            
            # Determine market sentiment
            advance_decline_ratio = advances / max(declines, 1)
            if advance_decline_ratio > 1.5:
                sentiment = "BULLISH"
            elif advance_decline_ratio < 0.67:
                sentiment = "BEARISH"  
            else:
                sentiment = "NEUTRAL"
            
            return {
                "advances": advances,
                "declines": declines,
                "unchanged": unchanged,
                "total_volume": total_volume,
                "avg_change": total_change / count if count > 0 else 0,
                "sentiment": sentiment,
                "sample_size": count
            }
            
        except Exception as e:
            print(f"❌ Error getting market overview: {e}")
            return {"error": str(e)}

    def get_sector_analysis(self) -> Dict:
        """Analyze sector performance"""
        sectors = {
            'Banking': ['HDFCBANK', 'ICICIBANK', 'SBIN', 'AXISBANK', 'KOTAKBANK', 'INDUSINDBK'],
            'IT': ['TCS', 'INFY', 'HCLTECH', 'WIPRO', 'TECHM', 'LTIM'],
            'Auto': ['MARUTI', 'TATAMOTORS', 'M&M', 'BAJAJ-AUTO', 'EICHERMOT', 'HEROMOTOCO'],
            'Pharma': ['SUNPHARMA', 'DRREDDY', 'CIPLA', 'DIVISLAB', 'LUPIN', 'AUROPHARMA'],
            'FMCG': ['HINDUNILVR', 'ITC', 'BRITANNIA', 'DABUR', 'MARICO', 'GODREJCP'],
            'Energy': ['RELIANCE', 'ONGC', 'BPCL', 'IOC', 'GAIL', 'HINDPETRO']
        }
        
        sector_performance = {}
        
        for sector_name, sector_stocks in sectors.items():
            try:
                market_data = self.get_market_data(sector_stocks[:10])  # Limit to avoid API issues
                
                if market_data:
                    changes = []
                    for key, data in market_data.items():
                        change = data.get('net_change', 0)
                        if change != 0:
                            changes.append(change)
                    
                    if changes:
                        avg_change = sum(changes) / len(changes)
                        sector_performance[sector_name] = {
                            'avg_change': avg_change,
                            'stock_count': len(changes)
                        }
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"⚠️ Error analyzing sector {sector_name}: {e}")
        
        return sector_performance

    def display_comprehensive_dashboard(self):
        """Display comprehensive trading and market dashboard"""
        print("\n🚀" + "="*100 + "🚀")
        print("                    ENHANCED PORTFOLIO & NIFTY 500 MARKET DASHBOARD")
        print("🚀" + "="*100 + "🚀")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 💰 ₹50,000 Trading Account")
        print()
        
        # Portfolio Summary
        print("💼 PORTFOLIO SUMMARY:")
        print("-" * 100)
        portfolio = self.get_portfolio_summary()
        
        if "error" not in portfolio:
            print(f"💰 Available Balance: ₹{portfolio['balance']:,.2f}")
            print(f"📊 Total Invested: ₹{portfolio['total_invested']:,.2f}")
            print(f"💵 Current Value: ₹{portfolio['total_current']:,.2f}")
            print(f"📈 Total P&L: ₹{portfolio['total_pnl']:,.2f} ({portfolio['total_pnl_percent']:+.2f}%)")
            print(f"🔄 Today's Trades: {portfolio['day_trades']} | Day P&L: ₹{portfolio['day_pnl']:,.2f}")
            
            # Current positions
            if portfolio['positions']:
                print(f"\n📋 CURRENT POSITIONS ({len(portfolio['positions'])}):")
                print("-" * 100)
                for pos in portfolio['positions'][:10]:  # Show top 10
                    symbol, qty, entry, current, pnl, pnl_pct = pos
                    print(f"{symbol:12} Qty: {qty:5.0f} Entry: ₹{entry:8.2f} Current: ₹{current:8.2f} P&L: ₹{pnl:8.2f} ({pnl_pct:+6.2f}%)")
        else:
            print(f"❌ {portfolio.get('error', 'Unknown error')}")
        
        print()
        
        # Market Overview
        print("📊 NIFTY 500 MARKET OVERVIEW:")
        print("-" * 100)
        market_overview = self.get_nifty_500_overview()
        
        if "error" not in market_overview:
            print(f"📈 Advances: {market_overview['advances']:3d} | 📉 Declines: {market_overview['declines']:3d} | ➡️ Unchanged: {market_overview['unchanged']:3d}")
            print(f"📊 Market Sentiment: {market_overview['sentiment']:8} | Avg Change: {market_overview['avg_change']:+.2f}%")
            print(f"💹 Total Volume: {market_overview['total_volume']:,.0f} | Sample Size: {market_overview['sample_size']} stocks")
        else:
            print(f"❌ {market_overview.get('error', 'Market data unavailable')}")
        
        print()
        
        # Sector Analysis
        print("🏭 SECTOR PERFORMANCE:")
        print("-" * 100)
        sector_data = self.get_sector_analysis()
        
        if sector_data:
            # Sort sectors by performance
            sorted_sectors = sorted(sector_data.items(), key=lambda x: x[1]['avg_change'], reverse=True)
            
            for sector, data in sorted_sectors:
                change = data['avg_change']
                count = data['stock_count']
                status = "🟢" if change > 0 else "🔴" if change < 0 else "🟡"
                print(f"{status} {sector:12}: {change:+6.2f}% (based on {count} stocks)")
        else:
            print("❌ Sector analysis unavailable")
        
        print()
        print("🔄 Dashboard auto-refreshed | Use Ctrl+C to exit")
        print("="*100)

    def real_time_monitor(self, refresh_interval: int = 30):
        """Run real-time monitoring dashboard"""
        print("🚀 Starting real-time monitoring...")
        print(f"⏰ Refresh interval: {refresh_interval} seconds")
        print("🔄 Press Ctrl+C to stop")
        
        try:
            while True:
                os.system('cls' if os.name == 'nt' else 'clear')  # Clear screen
                self.display_comprehensive_dashboard()
                
                # Countdown
                for i in range(refresh_interval, 0, -1):
                    print(f"\r⏳ Next refresh in {i:2d} seconds...", end="")
                    time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\n👋 Real-time monitoring stopped")

    def export_market_report(self):
        """Export comprehensive market report"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"market_report_{timestamp}.txt"
        
        try:
            with open(filename, 'w') as f:
                f.write("NIFTY 500 MARKET REPORT\n")
                f.write("="*50 + "\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Portfolio summary
                portfolio = self.get_portfolio_summary()
                if "error" not in portfolio:
                    f.write("PORTFOLIO SUMMARY:\n")
                    f.write("-"*30 + "\n")
                    f.write(f"Balance: ₹{portfolio['balance']:,.2f}\n")
                    f.write(f"Total P&L: ₹{portfolio['total_pnl']:,.2f} ({portfolio['total_pnl_percent']:+.2f}%)\n")
                    f.write(f"Day Trades: {portfolio['day_trades']} | Day P&L: ₹{portfolio['day_pnl']:,.2f}\n\n")
                
                # Market overview
                market_overview = self.get_nifty_500_overview()
                if "error" not in market_overview:
                    f.write("MARKET OVERVIEW:\n")
                    f.write("-"*30 + "\n")
                    f.write(f"Advances: {market_overview['advances']}\n")
                    f.write(f"Declines: {market_overview['declines']}\n")
                    f.write(f"Sentiment: {market_overview['sentiment']}\n\n")
                
                # Sector performance
                sector_data = self.get_sector_analysis()
                if sector_data:
                    f.write("SECTOR PERFORMANCE:\n")
                    f.write("-"*30 + "\n")
                    for sector, data in sector_data.items():
                        f.write(f"{sector}: {data['avg_change']:+.2f}%\n")
            
            print(f"✅ Market report exported to {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Export error: {e}")
            return None

def main():
    """Main function with command line options"""
    print("🚀 Enhanced Portfolio Viewer with Nifty 500 Tracking")
    
    # Check environment
    load_dotenv()
    if not os.getenv('UPSTOX_ACCESS_TOKEN'):
        print("❌ UPSTOX_ACCESS_TOKEN not found. Please check .env file")
        return
    
    try:
        viewer = EnhancedPortfolioViewer()
        
        if len(sys.argv) > 1:
            if sys.argv[1] == '--monitor':
                interval = int(sys.argv[2]) if len(sys.argv) > 2 else 30
                viewer.real_time_monitor(interval)
            elif sys.argv[1] == '--report':
                viewer.export_market_report()
            elif sys.argv[1] == '--dashboard':
                viewer.display_comprehensive_dashboard()
            else:
                print("Usage: python enhanced_portfolio_viewer.py [--monitor [interval]|--report|--dashboard]")
        else:
            # Interactive mode
            while True:
                print("\n📊 ENHANCED PORTFOLIO VIEWER")
                print("1. 📋 Show Dashboard")
                print("2. 🔄 Real-time Monitor")
                print("3. 📄 Export Report")
                print("4. 🚪 Exit")
                
                choice = input("\nSelect option (1-4): ").strip()
                
                if choice == '1':
                    viewer.display_comprehensive_dashboard()
                elif choice == '2':
                    interval = input("Refresh interval in seconds (default 30): ").strip()
                    interval = int(interval) if interval.isdigit() else 30
                    viewer.real_time_monitor(interval)
                elif choice == '3':
                    viewer.export_market_report()
                elif choice == '4':
                    print("👋 Goodbye!")
                    break
                else:
                    print("❌ Invalid choice")
        
    except KeyboardInterrupt:
        print("\n👋 Exiting...")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
