#!/usr/bin/env python3
"""
UPSTOX ULTIMATE IMPORT FIX
User: SOUROYAL123
Purpose: Make imports work with organized directory structure
"""

import os
import sys
import shutil

def create_import_links():
    """Create copies in root directory for config files"""
    root_dir = os.path.dirname(os.path.abspath(__file__))
    config_dir = os.path.join(root_dir, "config")
    
    if not os.path.exists(config_dir):
        print(f"Error: Config directory not found: {config_dir}")
        return False
    
    # List of config files to link
    config_files = [
        "config_top200_SOUROYAL123.py",
        "nifty50_symbols.py",
        "ultimate_config_override_SOUROYAL123.py"
    ]
    
    success_count = 0
    
    for file in config_files:
        source_path = os.path.join(config_dir, file)
        target_path = os.path.join(root_dir, file)
        
        if not os.path.exists(source_path):
            print(f"Warning: Source file not found: {source_path}")
            continue
        
        if os.path.exists(target_path):
            print(f"Info: Target file already exists: {target_path}")
            continue
        
        try:
            # Create a copy (symlinks need admin on Windows)
            shutil.copy2(source_path, target_path)
            print(f"Created copy for import: {file}")
            success_count += 1
        except Exception as e:
            print(f"Error creating link for {file}: {str(e)}")
    
    print(f"Created {success_count} import links")
    return success_count > 0

if __name__ == "__main__":
    print("\n" + "="*80)
    print("UPSTOX ULTIMATE IMPORT FIX")
    print("="*80 + "\n")
    
    try:
        if create_import_links():
            print("✓ Import fix applied successfully")
            print("You can now run the trading bot with organized directory structure")
        else:
            print("✗ Failed to apply import fix")
            print("Check if your config files are in the config/ directory")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("\n" + "="*80)
