#!/usr/bin/env python3
"""
Quick fix for indentation error in get_market_data method
"""
import os
from datetime import datetime

# File to fix
file_path = "nse500_signal_generator.py"

# Create backup
backup_path = f"{file_path}.backup-{datetime.now().strftime('%Y%m%d%H%M%S')}"
with open(file_path, 'r', encoding='utf-8') as src, open(backup_path, 'w', encoding='utf-8') as dst:
    dst.write(src.read())
print(f"Created backup: {backup_path}")

# Read file
with open(file_path, 'r', encoding='utf-8') as file:
    lines = file.readlines()

# Find the UpstoxClient class
in_class = False
class_indent = ""
fixed_lines = []
skip_next = False

for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
        
    # Check if we're entering the UpstoxClient class
    if "class UpstoxClient" in line:
        in_class = True
        class_indent = line[:line.index("class")]
        fixed_lines.append(line)
        
    # Look for the problematic get_market_data method
    elif "def get_market_data(self, symbol)" in line and in_class:
        # This is the problematic line - fix indentation and add mock mode handling
        indent = class_indent + "    "  # Standard 4-space indentation inside class
        
        # Add properly indented method
        fixed_lines.append(f"{indent}def get_market_data(self, symbol):\n")
        fixed_lines.append(f"{indent}    \"\"\"Get market data for a symbol\"\"\"\n")
        fixed_lines.append(f"{indent}    # Check if we're in mock mode\n")
        fixed_lines.append(f"{indent}    if hasattr(self, 'mock_mode') and self.mock_mode:\n")
        fixed_lines.append(f"{indent}        try:\n")
        fixed_lines.append(f"{indent}            # Import the mock data function\n")
        fixed_lines.append(f"{indent}            from mock_data import get_mock_market_data\n")
        fixed_lines.append(f"{indent}            return get_mock_market_data(symbol)\n")
        fixed_lines.append(f"{indent}        except ImportError:\n")
        fixed_lines.append(f"{indent}            print(\"Mock data module not found. Create mock_data.py first.\")\n")
        
        fixed_lines.append(f"{indent}    try:\n")
        fixed_lines.append(f"{indent}        # Your existing market data code\n")
        fixed_lines.append(f"{indent}        print(f\"Requesting market data for {{symbol}}\")\n")
        
        # Try to find any existing implementation in the next lines
        j = i + 1
        while j < len(lines) and (lines[j].strip() == "" or lines[j].startswith(" ") or lines[j].startswith("\t")):
            # Adjust indentation for existing code
            stripped = lines[j].lstrip()
            if stripped:  # Skip empty lines
                fixed_lines.append(f"{indent}        {stripped}")
            j += 1
            
        # Add fallback code if we didn't find much implementation
        if j == i + 1:
            fixed_lines.append(f"{indent}        # Placeholder for API implementation\n")
            fixed_lines.append(f"{indent}        return {{'last_price': 0, 'ohlc': {{'open': 0, 'high': 0, 'low': 0, 'close': 0}}}}\n")
            
        fixed_lines.append(f"{indent}    except Exception as e:\n")
        fixed_lines.append(f"{indent}        print(f\"Error getting market data: {{e}}\")\n")
        fixed_lines.append(f"{indent}        return None\n")
        
        # Skip the original broken method lines
        skip_next = True
    else:
        fixed_lines.append(line)

# Write the fixed file
with open(file_path, 'w', encoding='utf-8') as file:
    file.writelines(fixed_lines)

print(f"Fixed the indentation error in {file_path}")
print("Run your script now to check if the error is resolved.")