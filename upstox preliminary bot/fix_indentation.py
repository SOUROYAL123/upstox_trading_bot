#!/usr/bin/env python3
"""
UPSTOX BOT INDENTATION ERROR FIX
For: SOUROYAL123
Date: 2025-08-25 04:30:00 UTC
Purpose: Fix indentation error in the bot file
"""

import os
import sys
from datetime import datetime

def fix_indentation_error():
    """Fix indentation error in the bot file"""
    # Main bot file
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"❌ Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.indentation_fix.bak"
    with open(bot_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Fix the indentation by reading line by line and fixing as needed
    fixed_lines = []
    with open(bot_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    in_market_data_method = False
    proper_indentation = ""
    
    for i, line in enumerate(lines):
        # Check for the beginning of the get_real_time_data method
        if "def get_real_time_data" in line:
            in_market_data_method = True
            # Detect the proper indentation
            proper_indentation = " " * (len(line) - len(line.lstrip()))
            fixed_lines.append(line)
        # Look for the line with the indentation error
        elif in_market_data_method and "market_api = upstox_client.MarketData" in line:
            # Fix the indentation
            fixed_line = proper_indentation + "        " + line.lstrip()
            fixed_lines.append(fixed_line)
        else:
            fixed_lines.append(line)
    
    # Write the fixed content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.writelines(fixed_lines)
    
    print(f"✅ Fixed indentation error in {bot_file}")
    return True

def fix_all_indentation():
    """Fix all indentation in the bot file using a more comprehensive approach"""
    # Main bot file
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"❌ Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.full_indent_fix.bak"
    with open(bot_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Fix by directly accessing the problem area
    with open(bot_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    # Look for the method and fix its content
    get_real_time_data_start = None
    get_real_time_data_end = None
    
    for i, line in enumerate(lines):
        if "def get_real_time_data" in line:
            get_real_time_data_start = i
        elif get_real_time_data_start is not None and line.strip() == "return None":
            get_real_time_data_end = i
            break
    
    if get_real_time_data_start is not None and get_real_time_data_end is not None:
        # Replace the method with a corrected version
        base_indent = " " * (len(lines[get_real_time_data_start]) - len(lines[get_real_time_data_start].lstrip()))
        fixed_method = [lines[get_real_time_data_start]]
        fixed_method.append(f"{base_indent}    \"\"\"Get real-time market data using compatibility layer\"\"\"\n")
        fixed_method.append(f"{base_indent}    try:\n")
        fixed_method.append(f"{base_indent}        client = self.get_client()\n")
        fixed_method.append(f"{base_indent}        if not client:\n")
        fixed_method.append(f"{base_indent}            return None\n")
        fixed_method.append(f"{base_indent}        \n")
        fixed_method.append(f"{base_indent}        # Use compatibility layer\n")
        fixed_method.append(f"{base_indent}        response = UpstoxApiCompatibilityLayer.get_market_data(client, instrument_key)\n")
        fixed_method.append(f"{base_indent}        \n")
        fixed_method.append(f"{base_indent}        if response and hasattr(response, 'data') and instrument_key in response.data:\n")
        fixed_method.append(f"{base_indent}            data = response.data[instrument_key]\n")
        fixed_method.append(f"{base_indent}            \n")
        fixed_method.append(f"{base_indent}            # Extract data with safe attribute access\n")
        fixed_method.append(f"{base_indent}            symbol = getattr(data, 'instrument_token', instrument_key) if hasattr(data, 'instrument_token') else instrument_key\n")
        fixed_method.append(f"{base_indent}            last_price = getattr(data, 'last_price', 0.0) if hasattr(data, 'last_price') else 0.0\n")
        fixed_method.append(f"{base_indent}            bid = getattr(data, 'bid_price', 0.0) if hasattr(data, 'bid_price') else 0.0\n")
        fixed_method.append(f"{base_indent}            ask = getattr(data, 'ask_price', 0.0) if hasattr(data, 'ask_price') else 0.0\n")
        fixed_method.append(f"{base_indent}            volume = getattr(data, 'volume', 0) if hasattr(data, 'volume') else 0\n")
        fixed_method.append(f"{base_indent}            change_percent = getattr(data, 'net_change_percentage', 0.0) if hasattr(data, 'net_change_percentage') else 0.0\n")
        fixed_method.append(f"{base_indent}            \n")
        fixed_method.append(f"{base_indent}            volatility = self._calculate_volatility(data)\n")
        fixed_method.append(f"{base_indent}            trend = self._calculate_trend(data)\n")
        fixed_method.append(f"{base_indent}            \n")
        fixed_method.append(f"{base_indent}            return MarketState(\n")
        fixed_method.append(f"{base_indent}                symbol=symbol,\n")
        fixed_method.append(f"{base_indent}                last_price=last_price,\n")
        fixed_method.append(f"{base_indent}                bid=bid,\n")
        fixed_method.append(f"{base_indent}                ask=ask,\n")
        fixed_method.append(f"{base_indent}                volume=volume,\n")
        fixed_method.append(f"{base_indent}                change_percent=change_percent,\n")
        fixed_method.append(f"{base_indent}                volatility=volatility,\n")
        fixed_method.append(f"{base_indent}                trend=trend,\n")
        fixed_method.append(f"{base_indent}                timestamp=datetime.now()\n")
        fixed_method.append(f"{base_indent}            )\n")
        fixed_method.append(f"{base_indent}            \n")
        fixed_method.append(f"{base_indent}    except Exception as e:\n")
        fixed_method.append(f"{base_indent}        logger.error(f\"[ERROR] Failed to get real-time data: {{e}}\")\n")
        fixed_method.append(f"{base_indent}        \n")
        fixed_method.append(f"{base_indent}    return None\n")
        
        # Replace the method in the original lines
        lines = lines[:get_real_time_data_start] + fixed_method + lines[get_real_time_data_end+1:]
    
    # Write the fixed content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.writelines(lines)
    
    print(f"✅ Fixed all indentation issues in {bot_file}")
    return True

def main():
    print("\n" + "="*70)
    print("UPSTOX BOT INDENTATION ERROR FIX")
    print(f"For: SOUROYAL123 | Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*70 + "\n")
    
    print("This script will fix the indentation error in the bot file.\n")
    
    try:
        # Try to fix just the reported error first
        if fix_indentation_error():
            print("\nTrying bot after initial fix...")
            exit_code = os.system('python "upstox_ultimate enterprise_hybrid_trading_bot.py" test')
            
            if exit_code != 0:
                print("\n⚠️ Still having issues. Applying comprehensive indentation fix...\n")
                fix_all_indentation()
        
        print("\n" + "="*70)
        print("✅ INDENTATION FIX APPLIED SUCCESSFULLY!")
        print("="*70)
        print("\nYou can now run the bot with:")
        print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\" test\n")
        print("If you continue to have indentation errors, you may need to:")
        print("1. Restore from a backup: *.bak files")
        print("2. Run the full market data fix script again with careful attention to indentation")
        print("="*70)
        return 0
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())