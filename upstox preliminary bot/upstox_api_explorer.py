#!/usr/bin/env python3
"""
UPSTOX API EXPLORER (FIXED)
For: SOUROYAL123
Date: 2025-08-25 06:43:20 UTC
Purpose: Explore available methods in your Upstox API version
"""

import inspect
import json
import os

def explore_upstox_api():
    """Explore and document the Upstox API structure"""
    try:
        import upstox_client
        print("✅ Successfully imported upstox_client library")
        
        # Get access token
        access_token = None
        if os.path.exists('config.json'):
            try:
                with open('config.json', 'r') as f:
                    config = json.load(f)
                    if 'access_token' in config:
                        access_token = config['access_token']
            except:
                pass
        
        if not access_token:
            access_token = input("Enter your Upstox access token: ")
        
        # Create configuration
        configuration = upstox_client.Configuration()
        configuration.access_token = access_token
        api_client = upstox_client.ApiClient(configuration)
        
        # Explore MarketQuoteApi
        print("\nExploring MarketQuoteApi...")
        market_api = upstox_client.MarketQuoteApi(api_client)
        market_methods = [method for method in dir(market_api) if not method.startswith('_')]
        print(f"Available methods: {market_methods}")
        
        # Get detailed info on each method
        for method_name in market_methods:
            method = getattr(market_api, method_name)
            if callable(method):
                try:
                    signature = inspect.signature(method)
                    print(f"\n- {method_name}{signature}")
                    doc = method.__doc__
                    if doc:
                        # Fixed: Split by newline character safely
                        first_line = doc.strip().split('\n')[0] if '\n' in doc else doc.strip()
                        print(f"  Description: {first_line}")
                except:
                    print(f"\n- {method_name} (signature unavailable)")
        
        # Explore OrderApi
        print("\n\nExploring OrderApi...")
        order_api = upstox_client.OrderApi(api_client)
        order_methods = [method for method in dir(order_api) if not method.startswith('_')]
        print(f"Available methods: {order_methods}")
        
        # Get detailed info on key order methods
        for method_name in order_methods:
            if method_name in ['place_order', 'get_order_book', 'modify_order', 'cancel_order']:
                method = getattr(order_api, method_name)
                if callable(method):
                    try:
                        signature = inspect.signature(method)
                        print(f"\n- {method_name}{signature}")
                        doc = method.__doc__
                        if doc:
                            # Fixed: Split by newline character safely
                            first_line = doc.strip().split('\n')[0] if '\n' in doc else doc.strip()
                            print(f"  Description: {first_line}")
                    except:
                        print(f"\n- {method_name} (signature unavailable)")
        
        # Try to test actual market data methods
        print("\n\nTesting available market data methods...")
        symbol = "NSE_EQ|INE002A01018"  # RELIANCE
        
        # Try each potential market data method
        test_methods = ['get_full_market_quote', 'get_market_quote_ohlc', 'get_quotes']
        success = False
        
        for method_name in test_methods:
            if method_name in market_methods:
                try:
                    print(f"Testing {method_name}...")
                    method = getattr(market_api, method_name)
                    result = method(symbol=symbol, api_version='2.0')
                    if result and hasattr(result, 'data'):
                        print(f"✅ {method_name} worked! Response data available.")
                        success = True
                        
                        # Print sample data
                        if hasattr(result.data, 'keys'):
                            print(f"Data keys: {list(result.data.keys())}")
                        
                        print("\nThis is the method to use in your trading bot.")
                    else:
                        print(f"❌ {method_name} returned no data.")
                except Exception as e:
                    print(f"❌ Error with {method_name}: {e}")
        
        if not success:
            print("\n❌ None of the known market data methods worked.")
            print("Try exploring other methods manually or contact Upstox support.")
        
        return True
        
    except ImportError:
        print("❌ Failed to import upstox_client library. Please reinstall it with:")
        print("   pip install upstox-client")
        return False

if __name__ == "__main__":
    print("UPSTOX API EXPLORER (FIXED)")
    print("===========================")
    explore_upstox_api()