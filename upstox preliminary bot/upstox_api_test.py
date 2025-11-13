#!/usr/bin/env python3
"""
UPSTOX API CONNECTION TEST
For: SOUROYAL123
Date: 2025-08-25 04:36:21 UTC
Purpose: Simple test script to verify Upstox API connection
"""

import os
import sys
import time
import logging
from datetime import datetime
import json
import random

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | API-TEST | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

def test_upstox_connection():
    """Test connection to Upstox API"""
    try:
        # Try to import upstox_client
        import upstox_client
        logger.info("✅ Successfully imported upstox_client module")
        
        # Get token from environment or .env file
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            logger.info("dotenv module not available, will use environment variables directly")
        
        access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        
        if not access_token:
            access_token = input("Enter your Upstox access token: ")
            if not access_token:
                logger.error("❌ No access token provided")
                return False
        
        # Create configuration and client
        logger.info("Creating Upstox client...")
        configuration = upstox_client.Configuration()
        configuration.access_token = access_token
        api_client = upstox_client.ApiClient(configuration)
        
        # Test connection with user profile
        logger.info("Testing connection with user profile...")
        
        # Try different available API classes
        if hasattr(upstox_client, 'UserApi'):
            user_api = upstox_client.UserApi(api_client)
            if hasattr(user_api, 'get_profile'):
                profile = user_api.get_profile(api_version='2.0')
                if profile and hasattr(profile, 'data'):
                    logger.info(f"✅ Connected successfully - User: {profile.data.user_name}")
                    logger.info(f"User Details: {profile.data.email} | User ID: {profile.data.user_id}")
                    return True
        
        # If we get here, we need to try alternative approaches
        logger.warning("⚠️ Standard API didn't work, trying alternatives...")
        
        # Check available classes
        api_classes = [c for c in dir(upstox_client) if 'api' in c.lower()]
        logger.info(f"Available API classes: {api_classes}")
        
        # Try each class that might have user info
        for class_name in api_classes:
            try:
                if hasattr(upstox_client, class_name):
                    class_obj = getattr(upstox_client, class_name)
                    api_instance = class_obj(api_client)
                    
                    # Try methods that might get user info
                    methods = [m for m in dir(api_instance) if 'get' in m.lower() and 'user' in m.lower()]
                    
                    for method_name in methods:
                        try:
                            method = getattr(api_instance, method_name)
                            result = method(api_version='2.0')
                            logger.info(f"Method {method_name} succeeded: {result}")
                            return True
                        except Exception as method_e:
                            logger.debug(f"Method {method_name} failed: {method_e}")
            except Exception as class_e:
                logger.debug(f"Class {class_name} failed: {class_e}")
        
        logger.error("❌ Could not connect to Upstox API with any method")
        return False
        
    except ImportError:
        logger.error("❌ upstox_client module not found. Please install it:")
        logger.error("   pip install upstox-client")
        return False
    except Exception as e:
        logger.error(f"❌ Error testing Upstox connection: {e}")
        return False

def test_market_data():
    """Test getting market data"""
    try:
        import upstox_client
        
        # Get token
        access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
        if not access_token:
            access_token = input("Enter your Upstox access token: ")
        
        # Create configuration and client
        configuration = upstox_client.Configuration()
        configuration.access_token = access_token
        api_client = upstox_client.ApiClient(configuration)
        
        # List of symbols to test
        symbols = ["NSE_EQ|INE002A01018", "NSE_EQ|INE467B01029"]  # RELIANCE, TCS
        
        logger.info("Testing market data retrieval...")
        
        # Check available market data classes
        market_classes = [c for c in dir(upstox_client) if 'market' in c.lower()]
        logger.info(f"Available market classes: {market_classes}")
        
        success = False
        
        # Try each market data class
        for class_name in market_classes:
            if not hasattr(upstox_client, class_name):
                continue
                
            class_obj = getattr(upstox_client, class_name)
            try:
                market_api = class_obj(api_client)
                logger.info(f"Testing {class_name}...")
                
                # Get methods that might retrieve market data
                methods = [m for m in dir(market_api) 
                         if callable(getattr(market_api, m)) and 
                         not m.startswith('_') and
                         ('market' in m.lower() or 'quote' in m.lower() or 'ltp' in m.lower())]
                
                logger.info(f"Available methods in {class_name}: {methods}")
                
                # Try each method with each symbol
                for method_name in methods:
                    method = getattr(market_api, method_name)
                    for symbol in symbols:
                        try:
                            logger.info(f"Trying {method_name} with {symbol}...")
                            
                            # Try different parameter combinations
                            try:
                                result = method(instrument_key=symbol, api_version='2.0')
                                logger.info(f"✅ {method_name} worked with (instrument_key, api_version)!")
                                logger.info(f"Result: {result}")
                                success = True
                            except Exception as e1:
                                logger.debug(f"Failed with (instrument_key, api_version): {e1}")
                                
                                try:
                                    result = method(symbol=symbol, api_version='2.0')
                                    logger.info(f"✅ {method_name} worked with (symbol, api_version)!")
                                    logger.info(f"Result: {result}")
                                    success = True
                                except Exception as e2:
                                    logger.debug(f"Failed with (symbol, api_version): {e2}")
                                    
                                    try:
                                        result = method(instrument_key=symbol)
                                        logger.info(f"✅ {method_name} worked with (instrument_key)!")
                                        logger.info(f"Result: {result}")
                                        success = True
                                    except Exception as e3:
                                        logger.debug(f"Failed with (instrument_key): {e3}")
                        except Exception as e:
                            logger.debug(f"Method {method_name} failed for {symbol}: {e}")
            except Exception as e:
                logger.debug(f"Class {class_name} initialization failed: {e}")
        
        if success:
            logger.info("✅ Successfully retrieved market data with at least one method")
            return True
        else:
            logger.error("❌ Could not retrieve market data with any method")
            return False
    
    except Exception as e:
        logger.error(f"❌ Error testing market data: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("UPSTOX API CONNECTION TEST")
    print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*70 + "\n")
    
    print("This script will test your Upstox API connection\n")
    
    # Test connection
    if test_upstox_connection():
        print("\n✅ Successfully connected to Upstox API!")
        
        # Test market data
        print("\nTesting market data retrieval...")
        if test_market_data():
            print("\n✅ Successfully retrieved market data!")
        else:
            print("\n⚠️ Could not retrieve market data. This may indicate API compatibility issues.")
            
        print("\n" + "="*70)
        print("API CONNECTION TEST COMPLETE")
        print("="*70)
        
        print("\nIf the tests were successful, you can use the printed method names")
        print("and parameter formats to update your bot's compatibility layer.")
        print("\nIf some tests failed, focus on the methods that worked and")
        print("update your bot to use those specific methods.")
        return 0
    else:
        print("\n❌ Failed to connect to Upstox API.")
        print("\nPossible solutions:")
        print("1. Check your access token is valid and not expired")
        print("2. Make sure you have the correct Upstox client library version")
        print("3. Check your internet connection")
        print("4. Contact Upstox support if issues persist")
        return 1

if __name__ == "__main__":
    sys.exit(main())