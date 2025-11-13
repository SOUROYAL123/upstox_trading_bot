#!/usr/bin/env python3
"""
🚀 NIFTY 500 STOCK TRACKER
Advanced monitoring system for all Nifty 500 stocks with real-time data
"""

import os
import sys
import sqlite3
import requests
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd
from dotenv import load_dotenv

class Nifty500Tracker:
    def __init__(self):
        """Initialize the Nifty 500 tracker"""
        load_dotenv()
        
        # API Configuration
        self.api_key = os.getenv('UPSTOX_API_KEY', '')
        self.access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        self.base_url = "https://api.upstox.com/v2"
        
        # Database setup
        self.db_path = "nifty500_tracker.db"
        self.init_database()
        
        # Nifty 500 stocks list (comprehensive)
        self.nifty_500_symbols = [
            # Nifty 50 (Large Cap)
            'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'HINDUNILVR', 'ICICIBANK', 'SBIN', 'BHARTIARTL',
            'ITC', 'KOTAKBANK', 'LT', 'HCLTECH', 'ASIANPAINT', 'AXISBANK', 'MARUTI', 'SUNPHARMA',
            'ULTRACEMCO', 'TITAN', 'NESTLEIND', 'BAJFINANCE', 'WIPRO', 'ONGC', 'NTPC', 'TECHM',
            'POWERGRID', 'TATAMOTORS', 'M&M', 'JSWSTEEL', 'INDUSINDBK', 'HDFCLIFE', 'GRASIM',
            'COALINDIA', 'SBILIFE', 'BAJAJFINSV', 'ADANIPORTS', 'DRREDDY', 'BRITANNIA', 'CIPLA',
            'TATACONSUM', 'DIVISLAB', 'EICHERMOT', 'HEROMOTOCO', 'APOLLOHOSP', 'BAJAJ-AUTO',
            'ADANIENT', 'HINDALCO', 'VEDL', 'GODREJCP', 'SHREECEM', 'PIDILITIND',
            
            # Nifty Next 50 (Large Cap)
            'DABUR', 'BERGEPAINT', 'GAIL', 'COLPAL', 'MARICO', 'SIEMENS', 'DLF', 'INDIGO', 'BPCL',
            'IOC', 'TATASTEEL', 'BANDHANBNK', 'FEDERALBNK', 'MOTHERSUMI', 'BAJAJHLDNG', 'HAVELLS',
            'LUPIN', 'CONCOR', 'TORNTPHARM', 'PETRONET', 'MRF', 'CADILAHC', 'UPL', 'NAUKRI',
            'PAGEIND', 'BOSCHLTD', 'AMARAJABAT', 'BIOCON', 'MCDOWELL-N', 'VOLTAS', 'ALKEM',
            'ACC', 'RAMCOCEM', 'ESCORTS', 'JINDALSTEL', 'SAIL', 'NMDC', 'GMRINFRA', 'PEL',
            'LICHSGFIN', 'BANKBARODA', 'CANBK', 'PNB', 'UNIONBANK', 'IDFCFIRSTB', 'RECLTD',
            'PFC', 'MANAPPURAM', 'L&TFH', 'CHOLAFIN',
            
            # Mid Cap Stocks (101-250)
            'BATAINDIA', 'ASHOKLEY', 'TVSMOTOR', 'BALKRISIND', 'MGL', 'PETRONET', 'INDIAMART',
            'MINDTREE', 'MPHASIS', 'COFORGE', 'LTIM', 'PERSISTENT', 'FSL', 'AUROPHARMA',
            'ZYDUSLIFE', 'ABBOTINDIA', 'GLAXO', 'PFIZER', 'SANOFI', '3MINDIA', 'HONAUT',
            'CUMMINSIND', 'THERMAX', 'CROMPTON', 'WHIRLPOOL', 'GODREJIND', 'CERA', 'RELAXO',
            'VIPIND', 'METROPOLIS', 'LALPATHLAB', 'FORTIS', 'MAXHEALTH', 'NARAYANA', 'REDDYLAB',
            'JSWENERGY', 'TATAPOWER', 'NHPC', 'SJVN', 'PTC', 'IRCTC', 'RVNL', 'CONCOR',
            'CONTAINER', 'GTLINFRA', 'RAILTEL', 'HAL', 'BEL', 'BEML', 'BHEL', 'NBCC',
            'IRFC', 'RITES', 'GUJGASLTD', 'IGL', 'ATGL', 'CASTROLIND', 'MRPL', 'OIL',
            'ONGC', 'HINDPETRO', 'BPCL', 'IOC', 'GAIL', 'GSPL', 'AEGISLOG', 'BLUEDART',
            'DELHIVERY', 'TCI', 'MAHLOG', 'GATI', 'VTL', 'SYMPHONY', 'WHIRLPOOL', 'CROMPTON',
            'ORIENT', 'DIXON', 'AMBER', 'POLYCAB', 'KEI', 'FINOLEX', 'VGUARD', 'HAVELLS',
            'TECHM', 'LTTS', 'CYIENT', 'ROLTA', 'KPITTECH', 'HEXAWARE', 'NIITLTD', 'ZENSAR',
            'OFSS', 'SONATSOFTW', 'MINDTREE', 'LTIM', 'COFORGE', 'PERSISTENT', 'MPHASIS',
            
            # Small Cap Stocks (251-500) - Representative selection
            'REDINGTON', 'RSWM', 'WELSPUNIND', 'TRIDENT', 'VARDHMAN', 'CENTURYTEX', 'INDHOTEL',
            'LEMONTREE', 'CHALET', 'MAHINDCIE', 'SUNDRMFAST', 'SCHAEFFLER', 'TIMKEN', 'SKF',
            'GRINDWELL', 'CARBORUNIV', 'FINEORG', 'CLEAN', 'NOCIL', 'ALKYLAMINE', 'BALRAMCHIN',
            'DHAMPUR', 'RAJSREESUG', 'BALRAMPUR', 'DWARIKESH', 'UTTAMSUGAR', 'RENUKA',
            'SHREERENUKA', 'EID', 'KCP', 'ZUARI', 'MADRASFERT', 'PARADEEP', 'HINDALCO',
            'VEDL', 'HINDCOPPER', 'HINDZINC', 'WELCORP', 'ADANIPORTS', 'GMRINFRA', 'GVK',
            'JPASSOCIAT', 'JTEKTINDIA', 'MOTHERSON', 'TUBE', 'WHEELS', 'LUMAX', 'DIVGIITTS',
            'FINCABLES', 'POLYCAB', 'KEI', 'FINOLEX', 'VGUARD', 'HAVELLS', 'AMBER', 'DIXON',
            
            # Additional sectors representation
            'ZOMATO', 'PAYTM', 'NYKAA', 'POLICYBZR', 'DMART', 'FRETAIL', 'ABFRL', 'RAYMOND',
            'GLENMARK', 'TORNTPOWER', 'ADANIGREEN', 'ADANITRANS', 'ADANIPOWER', 'ADANIGAS',
            'ASTRAL', 'KANSAINER', 'SUPREMEIND', 'HEIDELBERG', 'JKCEMENT', 'AMBUJACEM',
            'STAR', 'ZEEL', 'SUNTV', 'TVSMOTORS', 'EXIDEIND', 'AMBUJACEM', 'JKCEMENT'
        ]
        
        # Remove duplicates and ensure we have unique symbols
        self.nifty_500_symbols = list(set(self.nifty_500_symbols))
        
        print(f"📊 Tracking {len(self.nifty_500_symbols)} Nifty 500 stocks")

    def init_database(self):
        """Initialize SQLite database for tracking"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create stocks table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stocks (
                    symbol TEXT PRIMARY KEY,
                    company_name TEXT,
                    sector TEXT,
                    market_cap TEXT,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create price data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    open_price REAL,
                    high_price REAL,
                    low_price REAL,
                    close_price REAL,
                    volume INTEGER,
                    change_percent REAL,
                    FOREIGN KEY (symbol) REFERENCES stocks (symbol)
                )
            ''')
            
            # Create performance tracking table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS performance_tracking (
                    symbol TEXT PRIMARY KEY,
                    day_high REAL,
                    day_low REAL,
                    week_high REAL,
                    week_low REAL,
                    month_high REAL,
                    month_low REAL,
                    year_high REAL,
                    year_low REAL,
                    avg_volume REAL,
                    volatility REAL,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (symbol) REFERENCES stocks (symbol)
                )
            ''')
            
            conn.commit()
            conn.close()
            print("✅ Database initialized successfully")
            
        except Exception as e:
            print(f"❌ Database initialization error: {e}")

    def get_market_data(self, symbols: List[str]) -> Dict:
        """Fetch market data for given symbols"""
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            # Convert symbols to Upstox format
            instrument_keys = [f"NSE_EQ|INE_{symbol}" for symbol in symbols]
            
            url = f"{self.base_url}/market-quote/quotes"
            payload = {"instrument_keys": instrument_keys}
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"⚠️ API Error: {response.status_code} - {response.text}")
                return {}
                
        except Exception as e:
            print(f"❌ Error fetching market data: {e}")
            return {}

    def update_stock_data(self):
        """Update stock data in database"""
        print("🔄 Updating stock data...")
        
        # Process stocks in batches to avoid API limits
        batch_size = 50
        total_updated = 0
        
        for i in range(0, len(self.nifty_500_symbols), batch_size):
            batch = self.nifty_500_symbols[i:i + batch_size]
            market_data = self.get_market_data(batch)
            
            if market_data and 'data' in market_data:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                for symbol in batch:
                    try:
                        # Look for symbol data in response
                        symbol_data = None
                        for key, data in market_data['data'].items():
                            if symbol in key:
                                symbol_data = data
                                break
                        
                        if symbol_data:
                            # Update stocks table
                            cursor.execute('''
                                INSERT OR REPLACE INTO stocks (symbol, company_name, last_updated)
                                VALUES (?, ?, CURRENT_TIMESTAMP)
                            ''', (symbol, symbol_data.get('instrument_name', symbol)))
                            
                            # Update price data
                            ohlc = symbol_data.get('ohlc', {})
                            cursor.execute('''
                                INSERT INTO price_data 
                                (symbol, open_price, high_price, low_price, close_price, volume, change_percent)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                symbol,
                                ohlc.get('open', 0),
                                ohlc.get('high', 0),
                                ohlc.get('low', 0),
                                ohlc.get('close', 0),
                                symbol_data.get('volume', 0),
                                symbol_data.get('net_change', 0)
                            ))
                            
                            total_updated += 1
                    
                    except Exception as e:
                        print(f"⚠️ Error updating {symbol}: {e}")
                
                conn.commit()
                conn.close()
            
            # Rate limiting
            time.sleep(1)
            print(f"📈 Processed batch {i//batch_size + 1}/{(len(self.nifty_500_symbols)-1)//batch_size + 1}")
        
        print(f"✅ Updated {total_updated} stocks")

    def get_top_performers(self, limit: int = 20) -> pd.DataFrame:
        """Get top performing stocks"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT p.symbol, s.company_name, p.close_price, p.change_percent, p.volume
                FROM price_data p
                JOIN stocks s ON p.symbol = s.symbol
                WHERE p.timestamp = (
                    SELECT MAX(timestamp) FROM price_data p2 WHERE p2.symbol = p.symbol
                )
                ORDER BY p.change_percent DESC
                LIMIT ?
            '''
            
            df = pd.read_sql_query(query, conn, params=(limit,))
            conn.close()
            return df
            
        except Exception as e:
            print(f"❌ Error getting top performers: {e}")
            return pd.DataFrame()

    def get_top_losers(self, limit: int = 20) -> pd.DataFrame:
        """Get worst performing stocks"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT p.symbol, s.company_name, p.close_price, p.change_percent, p.volume
                FROM price_data p
                JOIN stocks s ON p.symbol = s.symbol
                WHERE p.timestamp = (
                    SELECT MAX(timestamp) FROM price_data p2 WHERE p2.symbol = p.symbol
                )
                ORDER BY p.change_percent ASC
                LIMIT ?
            '''
            
            df = pd.read_sql_query(query, conn, params=(limit,))
            conn.close()
            return df
            
        except Exception as e:
            print(f"❌ Error getting top losers: {e}")
            return pd.DataFrame()

    def get_high_volume_stocks(self, limit: int = 20) -> pd.DataFrame:
        """Get highest volume stocks"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT p.symbol, s.company_name, p.close_price, p.change_percent, p.volume
                FROM price_data p
                JOIN stocks s ON p.symbol = s.symbol
                WHERE p.timestamp = (
                    SELECT MAX(timestamp) FROM price_data p2 WHERE p2.symbol = p.symbol
                )
                ORDER BY p.volume DESC
                LIMIT ?
            '''
            
            df = pd.read_sql_query(query, conn, params=(limit,))
            conn.close()
            return df
            
        except Exception as e:
            print(f"❌ Error getting high volume stocks: {e}")
            return pd.DataFrame()

    def search_stocks(self, search_term: str) -> pd.DataFrame:
        """Search stocks by symbol or company name"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT p.symbol, s.company_name, p.close_price, p.change_percent, p.volume, p.timestamp
                FROM price_data p
                JOIN stocks s ON p.symbol = s.symbol
                WHERE (s.symbol LIKE ? OR s.company_name LIKE ?)
                AND p.timestamp = (
                    SELECT MAX(timestamp) FROM price_data p2 WHERE p2.symbol = p.symbol
                )
                ORDER BY p.change_percent DESC
            '''
            
            search_pattern = f"%{search_term.upper()}%"
            df = pd.read_sql_query(query, conn, params=(search_pattern, search_pattern))
            conn.close()
            return df
            
        except Exception as e:
            print(f"❌ Error searching stocks: {e}")
            return pd.DataFrame()

    def display_dashboard(self):
        """Display comprehensive dashboard"""
        print("🚀" + "="*80 + "🚀")
        print("           NIFTY 500 COMPREHENSIVE STOCK TRACKER")
        print("🚀" + "="*80 + "🚀")
        print(f"📅 Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📊 Tracking: {len(self.nifty_500_symbols)} stocks")
        print()
        
        # Top Gainers
        print("📈 TOP 10 GAINERS:")
        print("-" * 80)
        top_gainers = self.get_top_performers(10)
        if not top_gainers.empty:
            for idx, row in top_gainers.iterrows():
                print(f"{row['symbol']:12} {row['company_name'][:30]:32} ₹{row['close_price']:8.2f} {row['change_percent']:+6.2f}% Vol: {row['volume']:,}")
        else:
            print("No data available")
        
        print()
        
        # Top Losers
        print("📉 TOP 10 LOSERS:")
        print("-" * 80)
        top_losers = self.get_top_losers(10)
        if not top_losers.empty:
            for idx, row in top_losers.iterrows():
                print(f"{row['symbol']:12} {row['company_name'][:30]:32} ₹{row['close_price']:8.2f} {row['change_percent']:+6.2f}% Vol: {row['volume']:,}")
        else:
            print("No data available")
        
        print()
        
        # High Volume
        print("📊 HIGH VOLUME STOCKS:")
        print("-" * 80)
        high_volume = self.get_high_volume_stocks(10)
        if not high_volume.empty:
            for idx, row in high_volume.iterrows():
                print(f"{row['symbol']:12} {row['company_name'][:30]:32} ₹{row['close_price']:8.2f} {row['change_percent']:+6.2f}% Vol: {row['volume']:,}")
        else:
            print("No data available")

    def export_to_csv(self, filename: Optional[str] = None):
        """Export all stock data to CSV"""
        if not filename:
            filename = f"nifty500_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT p.symbol, s.company_name, p.close_price, p.open_price, 
                       p.high_price, p.low_price, p.change_percent, p.volume, p.timestamp
                FROM price_data p
                JOIN stocks s ON p.symbol = s.symbol
                WHERE p.timestamp = (
                    SELECT MAX(timestamp) FROM price_data p2 WHERE p2.symbol = p.symbol
                )
                ORDER BY p.change_percent DESC
            '''
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            df.to_csv(filename, index=False)
            print(f"✅ Data exported to {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Error exporting data: {e}")
            return None

    def interactive_mode(self):
        """Run interactive mode"""
        while True:
            print("\n" + "="*60)
            print("📊 NIFTY 500 TRACKER - INTERACTIVE MODE")
            print("="*60)
            print("1. 📈 Update All Stock Data")
            print("2. 🏆 View Top Gainers")
            print("3. 📉 View Top Losers") 
            print("4. 📊 View High Volume Stocks")
            print("5. 🔍 Search Stocks")
            print("6. 📋 Full Dashboard")
            print("7. 💾 Export to CSV")
            print("8. 🚪 Exit")
            print("-" * 60)
            
            choice = input("Select option (1-8): ").strip()
            
            if choice == '1':
                self.update_stock_data()
            elif choice == '2':
                limit = int(input("Number of top gainers to show (default 20): ") or "20")
                gainers = self.get_top_performers(limit)
                print(f"\n📈 TOP {limit} GAINERS:")
                print(gainers.to_string(index=False))
            elif choice == '3':
                limit = int(input("Number of top losers to show (default 20): ") or "20")
                losers = self.get_top_losers(limit)
                print(f"\n📉 TOP {limit} LOSERS:")
                print(losers.to_string(index=False))
            elif choice == '4':
                limit = int(input("Number of high volume stocks to show (default 20): ") or "20")
                high_vol = self.get_high_volume_stocks(limit)
                print(f"\n📊 TOP {limit} HIGH VOLUME STOCKS:")
                print(high_vol.to_string(index=False))
            elif choice == '5':
                search_term = input("Enter stock symbol or company name: ").strip()
                if search_term:
                    results = self.search_stocks(search_term)
                    if not results.empty:
                        print(f"\n🔍 SEARCH RESULTS for '{search_term}':")
                        print(results.to_string(index=False))
                    else:
                        print(f"No stocks found matching '{search_term}'")
            elif choice == '6':
                self.display_dashboard()
            elif choice == '7':
                filename = input("Enter filename (press Enter for auto-generated): ").strip()
                self.export_to_csv(filename if filename else None)
            elif choice == '8':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please select 1-8.")

def main():
    """Main function"""
    print("🚀 Initializing Nifty 500 Stock Tracker...")
    
    # Check if required environment variables are set
    load_dotenv()
    if not os.getenv('UPSTOX_ACCESS_TOKEN'):
        print("❌ Error: UPSTOX_ACCESS_TOKEN not found in environment variables")
        print("Please check your .env file")
        return
    
    try:
        tracker = Nifty500Tracker()
        
        # Check command line arguments
        if len(sys.argv) > 1:
            if sys.argv[1] == '--update':
                tracker.update_stock_data()
            elif sys.argv[1] == '--dashboard':
                tracker.display_dashboard()
            elif sys.argv[1] == '--export':
                tracker.export_to_csv()
            else:
                print("Usage: python nifty500_tracker.py [--update|--dashboard|--export]")
        else:
            # Run interactive mode
            tracker.interactive_mode()
            
    except KeyboardInterrupt:
        print("\n👋 Exiting gracefully...")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    main()
