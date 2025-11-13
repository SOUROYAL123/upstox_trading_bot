#!/usr/bin/env python3
"""
DIRECT ORDER PLACEMENT
For: SOUROYAL123
Date: 2025-08-25 07:05:00 UTC
Purpose: Place an order with raw request format
"""

import json
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | DIRECT | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

def place_direct_order():
    """Place a direct order with raw request handling"""
    try:
        import upstox_client
        from upstox_client.rest import ApiException
        
        # Get access token
        access_token = input("Enter your Upstox access token: ")
        
        # Create API client
        configuration = upstox_client.Configuration()
        configuration.access_token = access_token
        api_client = upstox_client.ApiClient(configuration)
        
        # Get user info
        user_api = upstox_client.UserApi(api_client)
        profile = user_api.get_profile(api_version='2.0')
        
        if profile and hasattr(profile, 'data'):
            print(f"Connected as: {profile.data.user_name}")
        else:
            print("Failed to connect to Upstox API")
            return
        
        # Get market data for symbol
        symbol = "NSE_EQ|INE090A01021"  # ICICI Bank
        
        market_api = upstox_client.MarketQuoteApi(api_client)
        market_data = market_api.get_full_market_quote(symbol=symbol, api_version='2.0')
        
        price = None
        for key in market_data.data.keys():
            obj = market_data.data[key]
            price = getattr(obj, 'last_price', 0)
            break
        
        if not price:
            price = 1400  # Default price if not available
        
        print(f"Current price of {symbol}: ₹{price}")
        
        # Prepare order
        quantity = 1
        
        # ========= IMPORTANT: CREATE THE ORDER DATA EXACTLY AS REQUIRED =========
        
        # 1. Create order with snake_case keys as used in the API docs
        order_data = {
            "instrument_key": symbol,
            "quantity": quantity,
            "product": "I",
            "validity": "DAY",
            "price": 0,
            "trigger_price": 0,
            "disclosed_quantity": 0,
            "transaction_type": "BUY",
            "order_type": "MARKET"
        }
        
        # 2. Explicitly convert to JSON string
        order_json_str = json.dumps(order_data)
        
        # 3. Print the raw order data being sent
        print("\nSending order with this raw data:")
        print(order_json_str)
        
        # Get confirmation
        print(f"\nYou are about to BUY {quantity} shares of {symbol} at market price (approx. ₹{price})")
        print("\n⚠️ WARNING: This will place a REAL ORDER with REAL MONEY!")
        confirm = input("\nType 'CONFIRM' to proceed or anything else to cancel: ")
        
        if confirm.strip().upper() != "CONFIRM":
            print("Order cancelled.")
            return
        
        # 4. Direct API call with raw JSON - THIS IS THE CRITICAL PART
        # Create headers
        headers = { 
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Make the request
        print("\nAttempting to place order...")
        order_api = upstox_client.OrderApi(api_client)
        
        # Try different methods to send the order
        try:
            # Method 1: Using API-generated place_order method
            result = order_api.place_order(
                body=order_data,
                api_version='2.0'
            )
            print("\n✅ Order placed successfully!")
            print(f"Order ID: {result.data.order_id}")
            return
        except ApiException as e:
            print(f"\nAPI Error: {e}\n")
            
            # Method 2: Try adding parameters one by one (some APIs need this)
            try:
                result = order_api.place_order(
                    instrument_key=symbol,
                    transaction_type="BUY",
                    quantity=quantity,
                    product="I",
                    order_type="MARKET",
                    price=0,
                    trigger_price=0,
                    disclosed_quantity=0,
                    validity="DAY",
                    api_version='2.0'
                )
                print("\n✅ Order placed successfully!")
                print(f"Order ID: {result.data.order_id}")
                return
            except Exception as e2:
                print(f"\nMethod 2 failed: {e2}\n")
                
                # Method 3: Try with direct REST call (bypass generated methods)
                try:
                    path = api_client.configuration.host + "/order/place"
                    headers = {
                        'Authorization': f'Bearer {access_token}',
                        'Content-Type': 'application/json',
                        'Api-Version': '2.0'
                    }
                    
                    # Use the raw api_client to make the request
                    response = api_client.request(
                        "POST", 
                        path, 
                        headers=headers,
                        body=order_json_str
                    )
                    
                    print("\n✅ Order placed successfully with direct REST call!")
                    print(f"Response: {response}")
                    return
                except Exception as e3:
                    print(f"\nDirect REST call failed: {e3}")
        
        print("\n❌ All order placement methods failed.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("DIRECT ORDER PLACEMENT")
    print("======================")
    place_direct_order()