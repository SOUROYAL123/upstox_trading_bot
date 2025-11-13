#!/usr/bin/env python3
"""
UPSTOX API PARAMETER FIX
For: SOUROYAL123
Date: 2025-08-24 17:47:00 UTC
Purpose: Fix duplicate api_version parameter error
"""

import os
import sys
import re

def fix_duplicated_parameter():
    """Fix the duplicated api_version parameter in the code"""
    
    # Main bot file
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"ERROR: Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.param_fix"
    with open(bot_file, "r", encoding="utf-8") as f:
        original_content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(original_content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Fix the duplicated parameter
    modified_content = original_content.replace(
        "market_api.get_market_data_feed_authorize(api_version='2.0', api_version='2.0',",
        "market_api.get_market_data_feed_authorize(api_version='2.0',"
    )
    
    # Also check for other potential duplicates
    modified_content = modified_content.replace(
        "order_api.place_order(order_data, api_version='2.0', api_version='2.0')",
        "order_api.place_order(order_data, api_version='2.0')"
    )
    
    modified_content = modified_content.replace(
        "portfolio_api.get_positions(api_version='2.0', api_version='2.0')",
        "portfolio_api.get_positions(api_version='2.0')"
    )
    
    modified_content = modified_content.replace(
        "user_api.get_profile(api_version='2.0', api_version='2.0')",
        "user_api.get_profile(api_version='2.0')"
    )
    
    # Write the modified content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.write(modified_content)
    
    print(f"✅ Fixed duplicated parameters in {bot_file}")
    return True

def main():
    print("\n" + "="*70)
    print("UPSTOX API PARAMETER FIX")
    print(f"For: SOUROYAL123 | Date: 2025-08-24 17:47:00 UTC")
    print("="*70 + "\n")
    
    print("This script will fix the duplicated api_version parameter error.\n")
    
    try:
        # Apply fix
        success = fix_duplicated_parameter()
        
        if success:
            print("\n" + "="*70)
            print("✅ PARAMETER ERROR FIXED SUCCESSFULLY!")
            print("="*70)
            print("\nYou can now run the bot with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test")
            print("\nAfter testing, run in live mode with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\"")
            print("="*70)
            return 0
        else:
            print("\n❌ Failed to fix parameter error.")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())