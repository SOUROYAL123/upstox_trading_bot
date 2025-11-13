#!/usr/bin/env python3
"""
Final indentation fix for NSE500 Signal Generator
"""
from datetime import datetime

def fix_indentation_final():
    print(f"Applying final indentation fix...")
    file_path = "nse500_signal_generator.py"
    
    # Create backup
    backup_path = f"{file_path}.backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Read the original file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Create backup
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print(f"Created backup at: {backup_path}")
    
    # Find and fix the problematic for/try loop
    fixed_lines = []
    for_loop_detected = False
    for_loop_indent = ""
    in_try_block = False
    
    for line in lines:
        if "for attempt in range" in line:
            # Found the problematic for loop
            for_loop_detected = True
            for_loop_indent = line[:line.find("for")]
            fixed_lines.append(line)
        elif for_loop_detected and "try:" in line.strip():
            # Found the try: statement after for loop
            # Add proper indentation (4 spaces after for loop indent)
            fixed_lines.append(f"{for_loop_indent}    try:\n")
            in_try_block = True
        elif in_try_block and line.strip() and not line.strip().startswith("except") and not line.strip().startswith("else:"):
            # We're in the try block, indent everything until we hit except
            # Make sure line has content (not just whitespace)
            if not line.strip():
                fixed_lines.append(line)  # Keep empty lines as is
            else:
                # Add 8 spaces of indentation (4 for for loop + 4 for try block)
                fixed_lines.append(f"{for_loop_indent}        {line.lstrip()}")
        elif in_try_block and (line.strip().startswith("except") or line.strip().startswith("else:")):
            # Found the except or else clause - add proper indentation
            fixed_lines.append(f"{for_loop_indent}    {line.lstrip()}")
            # We're still in the for loop but not in the try block anymore
            in_try_block = False
        elif for_loop_detected and line.strip() and not in_try_block and not line.strip().startswith("def "):
            # Still in for loop, but after try/except
            if line.strip() == "return {}":
                # This is the return statement after the for loop
                fixed_lines.append(f"{for_loop_indent}return {{}}\n")
                for_loop_detected = False
            else:
                # Add 4 spaces of indentation for the for loop
                fixed_lines.append(f"{for_loop_indent}    {line.lstrip()}")
        else:
            # Regular line, just add it as is
            fixed_lines.append(line)
            # If we see a new method definition, reset our state
            if line.strip().startswith("def "):
                for_loop_detected = False
                in_try_block = False
    
    # Write the fixed content
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(fixed_lines)
    
    print("✅ Fixed indentation in for loop/try block!")

# Create the mock_data.py file
def create_mock_data_file():
    mock_file = "mock_data.py"
    
    # Check if file already exists
    try:
        with open(mock_file, 'r') as f:
            print(f"Mock data file already exists: {mock_file}")
            return
    except FileNotFoundError:
        pass
    
    # Create the mock data file
    mock_content = """#!/usr/bin/env python3
\"\"\"
Mock data generator for NSE500 Signal Generator
\"\"\"
import random
import hashlib
from datetime import datetime, timedelta

def get_mock_market_data(symbol):
    \"\"\"Generate realistic mock market data for development\"\"\"
    # Base price mapping for common stocks
    base_prices = {
        "RELIANCE": 2570.35,
        "HDFCBANK": 1680.45,
        "TCS": 3450.20,
        "INFY": 1430.75,
        "ICICIBANK": 980.50,
        "HINDUNILVR": 2780.15,
        "BHARTIARTL": 895.30,
        "SBIN": 645.80,
        "ITC": 440.25,
        "BAJFINANCE": 7250.40
    }
    
    # Extract symbol from instrument_key if needed
    symbol_name = symbol.split('|')[-1] if '|' in symbol else symbol
    
    # Generate a hash-based seed for consistent prices per symbol
    symbol_hash = int(hashlib.md5(symbol_name.encode()).hexdigest(), 16) % 10000
    
    # Get base price or generate random if not in mapping
    base = base_prices.get(symbol_name, 500 + (symbol_hash % 2000))
    
    # Create small random variations
    variation = random.uniform(-0.02, 0.02)  # ±2%
    current = base * (1 + variation)
    
    # Create OHLC with realistic relationships
    open_price = base * (1 + random.uniform(-0.01, 0.01))
    high = max(open_price, current) * (1 + random.uniform(0.001, 0.015))
    low = min(open_price, current) * (1 - random.uniform(0.001, 0.015))
    
    # Volume with realistic numbers
    volume = int(random.uniform(50000, 5000000))
    
    # Create timestamp for today's trading session
    now = datetime.now()
    
    # Return formatted data matching Upstox structure
    return {
        'instrument_key': symbol,
        'last_price': round(current, 2),
        'volume': volume,
        'open': round(open_price, 2),
        'high': round(high, 2),
        'low': round(low, 2),
        'close': round(base, 2),  # Previous day close
        'ltp_percent_change': round(variation * 100, 2),
        'timestamp': now.isoformat(),
        'symbol': symbol_name
    }

# Demo usage
if __name__ == "__main__":
    test_symbols = ["RELIANCE", "TCS", "HDFCBANK"]
    for sym in test_symbols:
        data = get_mock_market_data(sym)
        print(f"{sym}: ₹{data['last_price']} (Change: {data['ltp_percent_change']}%)")
"""
    
    with open(mock_file, 'w', encoding='utf-8') as f:
        f.write(mock_content)
    
    print(f"✅ Created mock data file: {mock_file}")

if __name__ == "__main__":
    print("=" * 60)
    print("NSE500 Signal Generator Fix Tool")
    print("=" * 60)
    fix_indentation_final()
    create_mock_data_file()
    print("\nAll fixes applied! You can now run:")
    print("python nse500_signal_generator.py --mock")
    print("=" * 60)