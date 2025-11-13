#!/usr/bin/env python3
"""
Extracts the working token directly from the UpstoxClient
"""
import os
import sys
import json
from pathlib import Path

# Add parent directory to path to import from main script
script_dir = Path(__file__).resolve().parent
sys.path.append(str(script_dir))

# Import the client from your main script
from nse500_signal_generator import UpstoxClient

def extract_and_save_token():
    """Extract token from UpstoxClient and save to file"""
    print("Extracting token from UpstoxClient...")
    
    # Create client instance
    client = UpstoxClient()
    
    # Check if we have a valid token
    if client.access_token and len(client.access_token) > 20:
        token = client.access_token
        print(f"Token found: {token[:10]}...{token[-10:]}")
        
        # Save to token file
        token_file = script_dir / "data" / "token.json"
        token_file.parent.mkdir(exist_ok=True)
        
        token_data = {
            "access_token": token,
            "timestamp": str(datetime.now())
        }
        
        with open(token_file, "w") as f:
            json.dump(token_data, f, indent=2)
            
        print(f"Token saved to {token_file}")
        return token
    else:
        print("No valid token found in UpstoxClient")
        return None

if __name__ == "__main__":
    from datetime import datetime
    token = extract_and_save_token()
    if token:
        print("\nUse this token in your market_data.py script")