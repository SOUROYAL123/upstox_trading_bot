#!/usr/bin/env python3
"""
UPSTOX API CONNECTION TESTER
For: SOUROYAL123
Date: 2025-08-25 06:29:10 UTC
Purpose: Test Upstox API connection and permissions
"""

import os
import sys
import json
import time
from datetime import datetime

def test_upstox_connection():
    """Test connection to Upstox API"""
    try:
        import upstox_client
        print("✅ Successfully imported upstox_client library")
    except ImportError:
        print("❌ Failed to import upstox_client. Please reinstall it with:")
        print("   pip install upstox-client")
        return False
    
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
    
    # Test profile
    print("\nTesting User Profile API...")
    try:
        api_client = upstox_client.ApiClient(configuration)
        user_api = upstox_client.UserApi(api_client)
        profile = user_api.get_profile(api_version='2.0')
        
        if profile and hasattr(profile, 'data'):
            print(f"✅ Successfully connected to Upstox - User: {profile.data.user_name}")
            print(f"   Email: {getattr(profile.data, 'email', 'N/A')}")
        else:
            print("❌ Failed to get profile data")
            return False
    except Exception as e:
        print(f"❌ Error connecting to User API: {e}")
        return False
    
    # Test market data
    print("\nTesting Market Data API...")
    try:
        market_api = upstox_client.MarketQuoteApi(api_client)
        symbol = "NSE_EQ|INE002A01018"  # RELIANCE
        
        result = market_api.get_ltp(symbol=symbol, api_version='2.0')
        if result and hasattr(result, 'data'):
            if symbol in result.data:
                price = result.data[symbol].last_price
                print(f"✅ Successfully got market data for {symbol}: ₹{price}")
            else:
                print(f"❌ Symbol {symbol} not found in response")
                return False
        else:
            print("❌ Failed to get market data")
            return False
    except Exception as e:
        print(f"❌ Error getting market data: {e}")
        return False
    
    # Test order placement capabilities
    print("\nTesting Order API (without placing actual orders)...")
    try:
        order_api = upstox_client.OrderApi(api_client)
        
        # Check if order methods exist
        if hasattr(order_api, 'place_order'):
            print("✅ place_order method exists in OrderApi")
        else:
            print("❌ place_order method NOT found in OrderApi")
            return False
        
        # Try to get order book
        try:
            orders = order_api.get_order_book(api_version='2.0')
            print("✅ Successfully retrieved order book")
        except Exception as e:
            print(f"❌ Error getting order book: {e}")
            return False
    except Exception as e:
        print(f"❌ Error accessing Order API: {e}")
        return False
    
    print("\nAPI Connection Test Complete")
    print("============================")
    print("✅ All basic API functions are working")
    print("\nTo troubleshoot order placement issues:")
    print("1. Check that your API key has trading permissions")
    print("2. Verify your account is funded and active")
    print("3. Ensure market hours are correct (9:15 AM - 3:30 PM IST)")
    
    return True

if __name__ == "__main__":
    print("UPSTOX API CONNECTION TESTER")
    print("============================")
    print(f"Current time (UTC): {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_upstox_connection()