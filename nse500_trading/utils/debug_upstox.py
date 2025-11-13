#!/usr/bin/env python3
"""
Simple debug script for Upstox market data
"""
import os
import sys
import requests
import json
from datetime import datetime

# Your Upstox token (from successful login)
TOKEN = "eyJ0eXAiOi...WCgn79Vbss"  # Copy your token from the log

print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Testing with token: {TOKEN[:10]}...{TOKEN[-10:]}")

# Set up headers
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

# Test with different symbol formats
symbols = [
    "NSE_EQ|INE002A01018",  # RELIANCE (using ISIN)
    "NSE_INDEX|NIFTY",      # NIFTY index
    "NSE_EQ|RELIANCE"       # RELIANCE (direct)
]

for symbol in symbols:
    print(f"\n--- Testing symbol: {symbol} ---")
    
    # Try different endpoint formats
    urls = [
        f"https://api.upstox.com/v2/market-quote/quotes?instrument_key={symbol}",
        f"https://api.upstox.com/v2/market-quote/ltp?instrument_key={symbol}",
        f"https://api.upstox.com/v2/market-data/live?symbol={symbol}"
    ]
    
    for url in urls:
        print(f"\nTrying URL: {url}")
        try:
            response = requests.get(url, headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
        except Exception as e:
            print(f"Error: {e}")

print("\n--- Testing market status ---")
url = "https://api.upstox.com/v2/market-status"
try:
    response = requests.get(url, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:200]}...")
except Exception as e:
    print(f"Error: {e}")