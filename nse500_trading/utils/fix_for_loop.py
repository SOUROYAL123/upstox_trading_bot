#!/usr/bin/env python3
"""
Fix indentation error in for loop/try statement in NSE500 Signal Generator
"""
import re
from datetime import datetime

def fix_for_loop_indentation(file_path):
    print(f"Fixing for loop indentation error in: {file_path}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Create backup
    backup_path = f"{file_path}.backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Read the file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Make backup
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Created backup at: {backup_path}")
    
    # Split into lines
    lines = content.split('\n')
    
    # Fix the specific indentation error around line 911-912
    fixed_lines = []
    in_api_request = False
    api_indent = ""
    for_indent = ""
    
    # Process line by line
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Look for the _make_api_request method
        if "def _make_api_request" in line:
            in_api_request = True
            match = re.match(r'^(\s*)', line)
            if match:
                api_indent = match.group(1)
            fixed_lines.append(line)
        
        # Look for the for loop around line 911
        elif in_api_request and "for attempt in range" in line:
            fixed_lines.append(line)
            match = re.match(r'^(\s*)', line)
            if match:
                for_indent = match.group(1)
            
            # Next line should be a try: that needs indentation
            if i + 1 < len(lines) and "try:" in lines[i + 1]:
                # Indent the try: statement
                fixed_lines.append(for_indent + "    try:")
                i += 1  # Skip the original try: line
                
                # Continue with proper indentation for the try block
                i += 1
                while i < len(lines):
                    if not lines[i].strip():  # Empty line
                        fixed_lines.append(lines[i])
                    else:
                        # Check if this line should be inside the try block
                        line_indent = re.match(r'^(\s*)', lines[i]).group(1)
                        if len(line_indent) <= len(for_indent):
                            # This line is not inside the try block, don't add extra indent
                            break
                        fixed_lines.append("    " + lines[i])
                    i += 1
                
                # Don't increment i, we want to process the current line in the next iteration
                continue
        else:
            fixed_lines.append(line)
        
        i += 1
    
    # Write the fixed content
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    print("Fixed for loop indentation error!")
    print("\nYou can now run your bot with:")
    print("python nse500_signal_generator.py --mock")

if __name__ == "__main__":
    file_path = "nse500_signal_generator.py"
    fix_for_loop_indentation(file_path)
    print("\n✅ Fix complete!")