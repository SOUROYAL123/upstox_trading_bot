#!/usr/bin/env python3
"""
Fix indentation error with mock_data import statement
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

# Find and fix the indentation issue
fixed_lines = []
if_indent = None
if_line_num = -1

for i, line in enumerate(lines):
    line_num = i + 1  # Line numbers start at 1
    
    # Look for the if statement on line 876
    if line_num == 876 and "if" in line and line.strip().startswith("if"):
        if_indent = line[:line.index("if")]
        if_line_num = line_num
        fixed_lines.append(line)
        
    # Fix the indentation of the import statement
    elif line_num == 878 and "from mock_data import" in line and if_line_num > 0:
        # This should be indented one level deeper than the if statement
        fixed_line = if_indent + "    " + line.strip() + "\n"
        fixed_lines.append(fixed_line)
        
    # Keep other lines unchanged
    else:
        fixed_lines.append(line)

# Write the fixed file
with open(file_path, 'w', encoding='utf-8') as file:
    file.writelines(fixed_lines)

print(f"Fixed the indentation error in {file_path}")
print("Run your script now to check if the error is resolved.")