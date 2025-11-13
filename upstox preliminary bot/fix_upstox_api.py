#!/usr/bin/env python3
"""
UPSTOX API VERSION COMPATIBILITY FIX
For: SOUROYAL123
Date: 2025-08-24 16:25:00 UTC
Purpose: Fix the Upstox API version compatibility issue
"""

import os
import sys
import re

def fix_upstox_api_version():
    """Fix the Upstox API version compatibility issue in the main bot file"""
    
    # Main bot file
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"ERROR: Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.bak"
    with open(bot_file, "r", encoding="utf-8") as f:
        original_content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(original_content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Fix the API call to add the api_version parameter
    modified_content = original_content
    
    # Fix 1: UserApi.get_profile() call
    pattern1 = r"profile = user_api\.get_profile\(\)"
    replacement1 = "profile = user_api.get_profile(api_version='2.0')"
    modified_content = re.sub(pattern1, replacement1, modified_content)
    
    # Fix 2: Other API calls that might need api_version
    pattern2 = r"response = order_api\.get_order_details\(order_id\)"
    replacement2 = "response = order_api.get_order_details(order_id, api_version='2.0')"
    modified_content = re.sub(pattern2, replacement2, modified_content)
    
    pattern3 = r"response = portfolio_api\.get_positions\(\)"
    replacement3 = "response = portfolio_api.get_positions(api_version='2.0')"
    modified_content = re.sub(pattern3, replacement3, modified_content)
    
    pattern4 = r"response = market_api\.get_market_data_feed_authorize\("
    replacement4 = "response = market_api.get_market_data_feed_authorize(api_version='2.0', "
    modified_content = re.sub(pattern4, replacement4, modified_content)
    
    pattern5 = r"response = order_api\.place_order\(order_data\)"
    replacement5 = "response = order_api.place_order(order_data, api_version='2.0')"
    modified_content = re.sub(pattern5, replacement5, modified_content)
    
    # Fix 3: If there's a Websocket connect API call
    if "websocket_client.connect" in modified_content:
        pattern6 = r"websocket_client\.connect\(\)"
        replacement6 = "websocket_client.connect(api_version='2.0')"
        modified_content = re.sub(pattern6, replacement6, modified_content)
    
    # Write the modified content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.write(modified_content)
    
    print(f"✅ Applied Upstox API version compatibility fixes to {bot_file}")
    
    # Update requirements if needed
    requirements_file = "requirements.txt"
    if os.path.exists(requirements_file):
        with open(requirements_file, "r") as f:
            req_content = f.read()
        
        if "upstox-client" in req_content and "==" in req_content:
            # Update to a specific version if needed
            updated_req = re.sub(r"upstox-client==.*", "upstox-client>=1.0.0", req_content)
            with open(requirements_file, "w") as f:
                f.write(updated_req)
            print(f"✅ Updated {requirements_file} with compatible Upstox client version")
    
    return True

def create_env_file():
    """Create or update .env file with proper access token"""
    
    env_file = ".env"
    token = input("Enter your Upstox access token: ").strip()
    
    if not token:
        print("⚠️ No token provided. Skipping .env file creation.")
        return False
    
    # Check if file exists and read existing content
    env_content = ""
    if os.path.exists(env_file):
        with open(env_file, "r") as f:
            env_content = f.read()
    
    # Update or add the access token
    if "UPSTOX_ACCESS_TOKEN" in env_content:
        env_content = re.sub(r"UPSTOX_ACCESS_TOKEN=.*", f"UPSTOX_ACCESS_TOKEN={token}", env_content)
    else:
        if env_content and not env_content.endswith('\n'):
            env_content += '\n'
        env_content += f"UPSTOX_ACCESS_TOKEN={token}\n"
    
    # Write updated content
    with open(env_file, "w") as f:
        f.write(env_content)
    
    print(f"✅ Updated {env_file} with your access token")
    return True

def main():
    print("\n" + "="*70)
    print("UPSTOX API VERSION COMPATIBILITY FIX")
    print(f"For: SOUROYAL123 | Date: 2025-08-24 16:25:00 UTC")
    print("="*70 + "\n")
    
    print("This script will fix the Upstox API version compatibility issue.\n")
    
    try:
        # Apply fixes
        success = fix_upstox_api_version()
        
        if success:
            # Also update .env file
            create_env_file()
            
            print("\n" + "="*70)
            print("✅ API VERSION FIX APPLIED SUCCESSFULLY!")
            print("="*70)
            print("\nYou can now run the bot with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test\n")
            print("If you continue to have issues, try:")
            print("1. Reinstalling the upstox-client library:")
            print("   pip uninstall upstox-client")
            print("   pip install upstox-client==1.0.0")
            print("\n2. Manually setting your access token in the UltimateConfig class")
            print("   by editing the bot file and finding the UPSTOX_ACCESS_TOKEN line")
            print("="*70)
            return 0
        else:
            print("\n❌ Failed to apply fixes. Please contact support.")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())