#!/usr/bin/env python3
"""
FILE ORGANIZER FOR UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 04:00:00 UTC
Purpose: Organize bot directory by moving non-essential files to a subfolder
"""

import os
import shutil
from pathlib import Path
import sys
import time

def organize_files():
    """Organize the upstox bot directory by moving non-essential files to 'other_files' folder"""
    
    # Create 'other_files' directory if it doesn't exist
    other_files_dir = Path("other_files")
    if not other_files_dir.exists():
        other_files_dir.mkdir()
        print(f"✅ Created directory: {other_files_dir}")
    
    # Define important files that should stay in the main directory
    important_files = [
        # Core bot files
        "upstox_ultimate_enterprise_hybrid_trading_bot.py",
        "upstox_ultimate_trading_bot.py",
        "upstox_bot.py",
        "trading_bot.py",
        
        # Google Sheets integration
        "upstox_sheet_entry.py",
        "upstox-sheets-credentials.json",
        
        # Configuration files
        "config.json",
        "credentials.json",
        "settings.json",
        "upstox_creds.json",
        
        # This organizer script
        "organize_files.py",
        
        # README and documentation
        "README.md",
        "README.txt"
    ]
    
    # Get all files in current directory
    current_dir = Path(".")
    all_files = [f for f in current_dir.iterdir() if f.is_file()]
    
    # Count files to move
    files_to_move = [f for f in all_files if f.name not in important_files and not f.name.startswith(".")]
    
    if not files_to_move:
        print("✅ No files need to be moved. Directory is already organized.")
        return
    
    print(f"\nMoving {len(files_to_move)} files to '{other_files_dir}' folder...")
    
    # Move non-important files
    moved_files = []
    for file_path in files_to_move:
        try:
            destination = other_files_dir / file_path.name
            shutil.move(str(file_path), str(destination))
            moved_files.append(file_path.name)
            print(f"  • Moved: {file_path.name}")
        except Exception as e:
            print(f"  ❌ Error moving {file_path.name}: {str(e)}")
    
    # Final summary
    if moved_files:
        print(f"\n✅ Successfully moved {len(moved_files)} files to '{other_files_dir}' folder.")
        
        print("\nImportant files remaining in main directory:")
        for file in [f for f in current_dir.iterdir() if f.is_file()]:
            print(f"  • {file.name}")
    else:
        print("\n❌ No files were moved.")

def main():
    """Main function"""
    print("\n" + "="*70)
    print("FILE ORGANIZER FOR UPSTOX TRADING BOT")
    print(f"For: SOUROYAL123 | Date: 2025-08-25 04:00:00 UTC")
    print("="*70)
    
    print("\nThis script will organize your Upstox bot directory by moving non-essential")
    print("files to an 'other_files' folder, keeping only important files in the main directory.")
    print("\nImportant files that will REMAIN in the main directory:")
    print("  • Trading bot python files (upstox_ultimate_*.py)")
    print("  • Google Sheets integration files (upstox_sheet_entry.py)")
    print("  • Credentials and config files (*.json)")
    print("\nAll other files will be moved to the 'other_files' folder.")
    
    # Ask for confirmation
    confirm = input("\nDo you want to proceed? (y/n): ")
    if confirm.lower() != 'y':
        print("Operation cancelled.")
        return
    
    # Organize files
    organize_files()
    
    print("\n" + "="*70)
    print("✅ ORGANIZATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()