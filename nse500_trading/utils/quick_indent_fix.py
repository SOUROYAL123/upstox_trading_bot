#!/usr/bin/env python3
"""
Quick fix for indentation error in NSE500 Signal Generator
"""
import re
from datetime import datetime

def fix_indentation_error(file_path):
    print(f"Fixing indentation error in: {file_path}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create backup
    backup_path = f"{file_path}.backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Read the file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Make backup
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print(f"Created backup at: {backup_path}")
    
    # Fix the specific indentation error around line 900
    fixed_lines = []
    in_problem_area = False
    
    for i, line in enumerate(lines):
        line_num = i + 1
        
        # Near line 900 looking for the if statement and return
        if 890 <= line_num <= 910:
            if "if self.mock_mode:" in line:
                # Found the problematic if statement
                in_problem_area = True
                fixed_lines.append(line)
            elif in_problem_area and "return {}" in line:
                # Fix the indentation of this line
                indent = re.match(r'^(\s*)', lines[i-1]).group(1) + "    "
                fixed_lines.append(f"{indent}return {{}}\n")
                in_problem_area = False
            else:
                fixed_lines.append(line)
        else:
            fixed_lines.append(line)
    
    # Write the fixed file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(fixed_lines)
    
    print("Fixed indentation error!")
    print("\nYou can now run your bot with:")
    print("python nse500_signal_generator.py --mock")

if __name__ == "__main__":
    file_path = "nse500_signal_generator.py"
    fix_indentation_error(file_path)
    print("\n✅ Fix complete!")