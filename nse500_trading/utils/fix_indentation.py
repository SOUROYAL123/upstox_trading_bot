#!/usr/bin/env python3
"""
Indentation Fixer for NSE500 Signal Generator
Date: 2025-08-26
Author: GitHub Copilot
"""
import os
import sys
import tempfile
import shutil
from datetime import datetime

def fix_indentation(file_path):
    """Fix indentation in the given Python file"""
    print(f"Fixing indentation in: {file_path}")
    print(f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return False
    
    # Create a backup of the original file
    backup_path = f"{file_path}.backup-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    print(f"Creating backup: {backup_path}")
    shutil.copy2(file_path, backup_path)
    
    # Read the file content
    with open(file_path, 'r', encoding='utf-8') as file:
        try:
            content = file.read()
            print(f"Successfully read {len(content)} bytes")
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
    
    # Create temporary file for processing
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.py', mode='w', encoding='utf-8')
    temp_path = temp_file.name
    
    try:
        # Write the content to temporary file
        temp_file.write(content)
        temp_file.close()
        
        # Try to format the file using standard library
        print("Applying standard indentation fixes...")
        
        # Try to import autopep8 for better formatting
        try:
            import autopep8
            print("Using autopep8 for formatting...")
            
            # Format with autopep8
            formatted_content = autopep8.fix_code(content, options={'aggressive': 2})
            
            # Write the formatted content back to the original file
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(formatted_content)
                
            print(f"Successfully formatted using autopep8")
            
        except ImportError:
            # Fallback to manual indentation fixing
            print("autopep8 not available, using manual indentation fixing...")
            fixed_lines = []
            
            # Simple indentation fixing logic
            lines = content.split('\n')
            current_indent = 0
            
            for line in lines:
                stripped = line.strip()
                
                # Adjust indentation level based on code structure
                if stripped.startswith(('def ', 'class ', 'if ', 'elif ', 'else:', 'for ', 'while ', 'try:', 'except', 'finally:')):
                    if not (stripped.endswith(':') or stripped.endswith(':')):
                        # This line should start a new block
                        fixed_line = ' ' * (4 * current_indent) + stripped
                        fixed_lines.append(fixed_line)
                        if stripped.endswith(':'):
                            current_indent += 1
                    else:
                        fixed_line = ' ' * (4 * current_indent) + stripped
                        fixed_lines.append(fixed_line)
                        current_indent += 1
                elif stripped == '':
                    # Empty line
                    fixed_lines.append('')
                else:
                    fixed_line = ' ' * (4 * current_indent) + stripped
                    fixed_lines.append(fixed_line)
                
                # Check for block endings
                if stripped.endswith(')') and '(' in stripped:
                    current_indent = max(0, current_indent - 1)
            
            # Write the fixed content back to the original file
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write('\n'.join(fixed_lines))
                
            print("Manual indentation fixes applied")
        
        print(f"Indentation fixed in: {file_path}")
        print(f"Backup saved at: {backup_path}")
        return True
    
    except Exception as e:
        print(f"Error during formatting: {e}")
        # Restore from backup
        shutil.copy2(backup_path, file_path)
        print(f"Original file restored from backup due to error")
        return False
    finally:
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.unlink(temp_path)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Use file path from command line
        file_path = sys.argv[1]
    else:
        # Default to the expected filename
        file_path = "NSE500 Signal Generator.py"
        # Also try the version without spaces if the first one doesn't exist
        if not os.path.exists(file_path):
            file_path = "nse500_signal_generator.py"
    
    if fix_indentation(file_path):
        print("✅ Indentation fixing completed successfully")
    else:
        print("❌ Failed to fix indentation")