#!/usr/bin/env python3
"""
EMERGENCY RECOVERY SCRIPT FOR UPSTOX TRADING BOT
For: SOUROYAL123
Date: 2025-08-25 03:57:00 UTC
Purpose: Find and recover missing trading bot files
"""

import os
import sys
import shutil
from pathlib import Path
import time
import glob

def find_bot_files(starting_dir="."):
    """Search for trading bot files in the given directory and subdirectories"""
    print("\nSearching for trading bot files...")
    
    # Define patterns for trading bot files
    bot_patterns = [
        "*upstox*bot*.py",
        "*trading*bot*.py",
        "*upstox*.py",
        "*trader*.py",
        "*trading*.py"
    ]
    
    # Search starting directory and all subdirectories
    found_files = []
    
    for pattern in bot_patterns:
        # Search in current directory
        for file_path in glob.glob(os.path.join(starting_dir, pattern)):
            if os.path.isfile(file_path) and file_path not in found_files:
                found_files.append(file_path)
        
        # Search in all subdirectories
        for file_path in glob.glob(os.path.join(starting_dir, "**", pattern), recursive=True):
            if os.path.isfile(file_path) and file_path not in found_files:
                found_files.append(file_path)
    
    return found_files

def check_other_files_dir():
    """Check if files are in 'other_files' directory"""
    other_files_dir = Path("other_files")
    
    if not other_files_dir.exists() or not other_files_dir.is_dir():
        return None
    
    # Look for bot files in the other_files directory
    bot_files = find_bot_files(str(other_files_dir))
    
    if bot_files:
        return bot_files
    return None

def check_for_backups():
    """Check for backup files with common backup extensions"""
    backup_patterns = [
        "*.bak",
        "*_backup*",
        "*.backup",
        "*.back",
        "*_orig*",
        "*_old*",
        "*.py.orig",
        "*.py~",
        "*.py.save"
    ]
    
    found_backups = []
    
    for pattern in backup_patterns:
        # Search in current directory
        for file_path in glob.glob(pattern):
            if os.path.isfile(file_path) and file_path not in found_backups:
                found_backups.append(file_path)
        
        # Search in all subdirectories
        for file_path in glob.glob(os.path.join("**", pattern), recursive=True):
            if os.path.isfile(file_path) and file_path not in found_backups:
                found_backups.append(file_path)
    
    return found_backups

def recover_files():
    """Attempt to recover missing trading bot files"""
    print("\n" + "="*70)
    print("EMERGENCY RECOVERY FOR UPSTOX TRADING BOT")
    print(f"For: SOUROYAL123 | Date: 2025-08-25 03:57:00 UTC")
    print("="*70)
    
    print("\nInitiating emergency search and recovery for missing trading bot files...")
    
    # First, check if files were moved to 'other_files' directory
    print("\nCHECK 1: Looking for files in 'other_files' directory...")
    other_files = check_other_files_dir()
    
    if other_files:
        print("✅ Found trading bot files in 'other_files' directory!")
        print("\nFiles found:")
        for file_path in other_files:
            print(f"  • {file_path}")
        
        restore = input("\nDo you want to restore these files to the main directory? (y/n): ")
        if restore.lower() == 'y':
            for file_path in other_files:
                file_name = os.path.basename(file_path)
                try:
                    shutil.copy2(file_path, file_name)
                    print(f"  ✅ Restored: {file_name}")
                except Exception as e:
                    print(f"  ❌ Error restoring {file_name}: {str(e)}")
            
            print("\n✅ Files have been restored to the main directory.")
            return True
    else:
        print("❌ No trading bot files found in 'other_files' directory.")
    
    # Second, search the entire directory tree
    print("\nCHECK 2: Searching entire directory tree for trading bot files...")
    all_found_files = find_bot_files()
    
    if all_found_files:
        print("✅ Found potential trading bot files in directory tree!")
        print("\nFiles found:")
        for i, file_path in enumerate(all_found_files):
            print(f"  {i+1}. {file_path}")
        
        if len(all_found_files) > 0:
            try:
                choice = input("\nEnter the number of the main trading bot file to restore (or 'all' for all files): ")
                
                if choice.lower() == 'all':
                    for file_path in all_found_files:
                        file_name = os.path.basename(file_path)
                        try:
                            shutil.copy2(file_path, file_name)
                            print(f"  ✅ Copied: {file_name}")
                        except Exception as e:
                            print(f"  ❌ Error copying {file_name}: {str(e)}")
                else:
                    idx = int(choice) - 1
                    if 0 <= idx < len(all_found_files):
                        file_path = all_found_files[idx]
                        file_name = os.path.basename(file_path)
                        try:
                            shutil.copy2(file_path, file_name)
                            print(f"  ✅ Copied: {file_name}")
                        except Exception as e:
                            print(f"  ❌ Error copying {file_name}: {str(e)}")
            except:
                print("Invalid choice. No files restored.")
        
        return True
    else:
        print("❌ No trading bot files found in directory tree.")
    
    # Third, check for backups
    print("\nCHECK 3: Looking for backup files...")
    backup_files = check_for_backups()
    
    if backup_files:
        print("✅ Found potential backup files!")
        print("\nBackup files found:")
        for i, file_path in enumerate(backup_files):
            print(f"  {i+1}. {file_path}")
        
        restore = input("\nDo you want to restore any of these backup files? (y/n): ")
        if restore.lower() == 'y':
            try:
                choice = input("Enter the number of the backup file to restore: ")
                idx = int(choice) - 1
                
                if 0 <= idx < len(backup_files):
                    backup_path = backup_files[idx]
                    file_name = os.path.basename(backup_path)
                    
                    # Remove backup extension
                    if '.' in file_name:
                        for ext in ['.bak', '.backup', '.back', '.orig', '.old', '.save', '~']:
                            if file_name.endswith(ext):
                                file_name = file_name[:-len(ext)]
                                break
                    
                    # If it has multiple extensions, keep only .py
                    if file_name.count('.') > 1:
                        base, ext = os.path.splitext(file_name)
                        if ext.lower() != '.py':
                            if '.py.' in file_name:
                                file_name = file_name.split('.py.')[0] + '.py'
                    
                    try:
                        shutil.copy2(backup_path, file_name)
                        print(f"  ✅ Restored backup to: {file_name}")
                    except Exception as e:
                        print(f"  ❌ Error restoring backup: {str(e)}")
                else:
                    print("Invalid choice. No backup restored.")
            except:
                print("Invalid choice. No backup restored.")
        
        return True
    else:
        print("❌ No backup files found.")
    
    # If we got here, no files were found
    print("\n" + "="*70)
    print("❌ RECOVERY UNSUCCESSFUL")
    print("="*70)
    print("\nUnable to find any trading bot files. Consider the following options:")
    print("  1. Check your recycle bin/trash for recently deleted files")
    print("  2. Look for the files in other directories on your computer")
    print("  3. Check if you have cloud backups (Google Drive, Dropbox, etc.)")
    print("  4. Contact the bot developer for assistance")
    
    return False

if __name__ == "__main__":
    recover_files()