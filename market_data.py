#!/usr/bin/env python3
"""
Market data debugging tool for NSE500 Signal Generator
"""
import sys
import json
from pathlib import Path

# Add the parent directory to sys.path
script_dir = Path(__file__).resolve().parent
sys.path.append(str(script_dir))

# Import the client class from main application
from nse500_signal_generator import UpstoxClient

def debug_market_data():
    """Debug market data using the authenticated client"""
    print("\n===== MARKET DATA DEBUG TOOL =====")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create an instance of the client
    client = UpstoxClient()
    
    # Check authentication
    if not client.check_auth_status():
        print("❌ Authentication failed")
        return
    
    print("✅ Authentication successful")
    
    # Test symbol for debugging
    symbols = ["RELIANCE", "HDFCBANK", "TCS"]
    
    for symbol in symbols:
        print(f"\n--- Testing data for {symbol} ---")
        try:
            # Use the client's existing method to get market data
            data = client.get_market_data(symbol)
            
            if data:
                print(f"✅ Data received for {symbol}")
                print(f"Data: {json.dumps(data, indent=2)[:300]}...")
            else:
                print(f"❌ No data received for {symbol}")
                
                # Try historical data instead
                print(f"\n--- Trying historical data for {symbol} ---")
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
                historical = client.get_historical_data(
                    symbol, 
                    "1day", 
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d")
                )
                
                if historical:
                    print(f"✅ Historical data received for {symbol}")
                    print(f"Data: {json.dumps(historical, indent=2)[:300]}...")
                else:
                    print(f"❌ No historical data for {symbol}")
                    
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # Check market status
    print("\n--- Checking market status ---")
    try:
        # This would be a method in your client to check market status
        # Implement it if not already available
        status = client.get_market_status()
        if status:
            print(f"Market status: {json.dumps(status, indent=2)}")
        else:
            print("Could not retrieve market status")
    except Exception as e:
        print(f"Error checking market status: {e}")

if __name__ == "__main__":
    from datetime import datetime, timedelta
    debug_market_data()