#!/usr/bin/env python3
"""
UPSTOX ACCESS TOKEN SETUP
For: SOUROYAL123
Date: 2025-08-24 17:55:00 UTC
Purpose: Set up permanent Upstox access token for live trading
"""

import os
import sys
import re

def set_upstox_token():
    """Set up permanent Upstox access token for live trading"""
    
    # Get token from user
    print("\nEnter your Upstox access token:")
    token = input("> ").strip()
    
    if not token:
        print("❌ No token provided. Cannot continue.")
        return False
    
    # Check if token looks valid (basic format check)
    if not (token.startswith("eyJ") and len(token) > 50):
        print("⚠️ Warning: Token format doesn't look like a standard JWT token.")
        confirm = input("Continue anyway? (y/n): ").lower()
        if confirm != 'y':
            return False
    
    print(f"✅ Using token: {token[:10]}...{token[-4:]}")
    
    # 1. Create/update .env file
    env_file = ".env"
    env_content = f"UPSTOX_ACCESS_TOKEN={token}\n"
    
    with open(env_file, "w") as f:
        f.write(env_content)
    
    print(f"✅ Created/updated {env_file} with your token")
    
    # 2. Also hardcode the token directly into the bot for reliability
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"❌ Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.token_backup"
    with open(bot_file, "r", encoding="utf-8") as f:
        original_content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(original_content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Update the token in the UltimateConfig class
    token_pattern = r"self\.UPSTOX_ACCESS_TOKEN = os\.getenv\('UPSTOX_ACCESS_TOKEN', '[^']*'\)"
    token_replacement = f"self.UPSTOX_ACCESS_TOKEN = os.getenv('UPSTOX_ACCESS_TOKEN', '{token}')"
    
    modified_content = re.sub(token_pattern, token_replacement, original_content)
    
    # Also update the token in the initial config section
    api_token_pattern = r"(UPSTOX_ACCESS_TOKEN = os\.getenv\('UPSTOX_ACCESS_TOKEN', ')[^']*('\))"
    api_token_replacement = f"\\1{token}\\2"
    
    modified_content = re.sub(api_token_pattern, api_token_replacement, modified_content)
    
    # Write the modified content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.write(modified_content)
    
    print(f"✅ Updated access token in {bot_file}")
    
    return True

def main():
    print("\n" + "="*70)
    print("UPSTOX ACCESS TOKEN SETUP FOR LIVE TRADING")
    print(f"For: SOUROYAL123 | Date: 2025-08-24 17:55:00 UTC")
    print("="*70 + "\n")
    
    print("This script will set up your Upstox access token for live trading.\n")
    print("⚠️ IMPORTANT: This will enable REAL MONEY TRADING with your account.")
    print("⚠️ Make sure you understand the risks before proceeding.\n")
    
    try:
        # Set up token
        success = set_upstox_token()
        
        if success:
            print("\n" + "="*70)
            print("✅ UPSTOX ACCESS TOKEN SUCCESSFULLY CONFIGURED!")
            print("="*70)
            print("\n🚀 You're now ready for LIVE TRADING!")
            print("\nRun a final test with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test")
            print("\nThen start live trading with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\"")
            print("\n⚠️ REMEMBER: This will trade with REAL MONEY!")
            print("="*70)
            return 0
        else:
            print("\n❌ Failed to set up Upstox access token.")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())