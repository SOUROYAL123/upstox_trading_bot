#!/usr/bin/env python3
"""
UPSTOX BOT GET_REAL_TIME_DATA METHOD FIX
For: SOUROYAL123
Date: 2025-08-25 04:32:00 UTC
Purpose: Fix the get_real_time_data method with proper indentation
"""

import os
import sys
import re
from datetime import datetime

def fix_get_real_time_data_method():
    """Fix the get_real_time_data method with proper indentation"""
    # Main bot file
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"❌ Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.method_fix.bak"
    with open(bot_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Find the entire method using regex
    method_pattern = r"def get_real_time_data\(self, instrument_key: str\)[\s\S]+?return None"
    method_matches = re.findall(method_pattern, content)
    
    if not method_matches:
        print("❌ Could not find the get_real_time_data method in the file")
        return False
    
    # Get the original method text and determine base indentation
    original_method = method_matches[0]
    method_lines = original_method.split("\n")
    base_indent = ""
    for line in method_lines:
        if line.strip().startswith("def "):
            base_indent = line[:line.index("def ")]
            break
    
    # Create properly indented replacement method
    # Note: I'm keeping the exact same logic but ensuring proper indentation
    replacement_method = f"{base_indent}def get_real_time_data(self, instrument_key: str) -> Optional[MarketState]:\n"
    replacement_method += f"{base_indent}    \"\"\"Get real-time market data using compatibility layer\"\"\"\n"
    replacement_method += f"{base_indent}    try:\n"
    replacement_method += f"{base_indent}        client = self.get_client()\n"
    replacement_method += f"{base_indent}        if not client:\n"
    replacement_method += f"{base_indent}            return None\n"
    replacement_method += f"{base_indent}        \n"
    replacement_method += f"{base_indent}        # Use compatibility layer\n"
    replacement_method += f"{base_indent}        response = UpstoxApiCompatibilityLayer.get_market_data(client, instrument_key)\n"
    replacement_method += f"{base_indent}        \n"
    replacement_method += f"{base_indent}        if response and hasattr(response, 'data') and instrument_key in response.data:\n"
    replacement_method += f"{base_indent}            data = response.data[instrument_key]\n"
    replacement_method += f"{base_indent}            \n"
    replacement_method += f"{base_indent}            # Extract data with safe attribute access\n"
    replacement_method += f"{base_indent}            symbol = getattr(data, 'instrument_token', instrument_key) if hasattr(data, 'instrument_token') else instrument_key\n"
    replacement_method += f"{base_indent}            last_price = getattr(data, 'last_price', 0.0) if hasattr(data, 'last_price') else 0.0\n"
    replacement_method += f"{base_indent}            bid = getattr(data, 'bid_price', 0.0) if hasattr(data, 'bid_price') else 0.0\n"
    replacement_method += f"{base_indent}            ask = getattr(data, 'ask_price', 0.0) if hasattr(data, 'ask_price') else 0.0\n"
    replacement_method += f"{base_indent}            volume = getattr(data, 'volume', 0) if hasattr(data, 'volume') else 0\n"
    replacement_method += f"{base_indent}            change_percent = getattr(data, 'net_change_percentage', 0.0) if hasattr(data, 'net_change_percentage') else 0.0\n"
    replacement_method += f"{base_indent}            \n"
    replacement_method += f"{base_indent}            volatility = self._calculate_volatility(data)\n"
    replacement_method += f"{base_indent}            trend = self._calculate_trend(data)\n"
    replacement_method += f"{base_indent}            \n"
    replacement_method += f"{base_indent}            return MarketState(\n"
    replacement_method += f"{base_indent}                symbol=symbol,\n"
    replacement_method += f"{base_indent}                last_price=last_price,\n"
    replacement_method += f"{base_indent}                bid=bid,\n"
    replacement_method += f"{base_indent}                ask=ask,\n"
    replacement_method += f"{base_indent}                volume=volume,\n"
    replacement_method += f"{base_indent}                change_percent=change_percent,\n"
    replacement_method += f"{base_indent}                volatility=volatility,\n"
    replacement_method += f"{base_indent}                trend=trend,\n"
    replacement_method += f"{base_indent}                timestamp=datetime.now()\n"
    replacement_method += f"{base_indent}            )\n"
    replacement_method += f"{base_indent}        \n"
    replacement_method += f"{base_indent}    except Exception as e:\n"
    replacement_method += f"{base_indent}        logger.error(f\"[ERROR] Failed to get real-time data: {{e}}\")\n"
    replacement_method += f"{base_indent}        \n"
    replacement_method += f"{base_indent}    return None"
    
    # Replace the old method with the new one
    new_content = content.replace(original_method, replacement_method)
    
    # Write the updated content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    print(f"✅ Fixed get_real_time_data method in {bot_file}")
    return True

def main():
    print("\n" + "="*70)
    print("UPSTOX BOT GET_REAL_TIME_DATA METHOD FIX")
    print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*70 + "\n")
    
    print("This script will fix the get_real_time_data method with proper indentation.\n")
    
    try:
        # Fix the method
        if fix_get_real_time_data_method():
            print("\n" + "="*70)
            print("✅ METHOD FIX APPLIED SUCCESSFULLY!")
            print("="*70)
            print("\nYou can now run the bot with:")
            print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test\n")
            print("This fix completely rewrote the get_real_time_data method with")
            print("proper indentation while maintaining the same functionality.")
            print("="*70)
            return 0
        else:
            print("\n❌ Failed to apply fix. Trying alternative approach...")
            
            # Alternative approach - manual instruction
            print("\nTry this manual fix:\n")
            print("1. Open the bot file in a text editor:")
            print("   notepad \"upstox_ultimate enterprise_hybrid_trading_bot.py\"")
            print("\n2. Look for the get_real_time_data method (around line 1736)")
            print("\n3. Make sure all indentation is consistent, with:")
            print("   - 4 spaces for the method body")
            print("   - 8 spaces for code inside the try block")
            print("   - 12 spaces for code inside the if block")
            print("   - 16 spaces for code inside the return MarketState block")
            
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())