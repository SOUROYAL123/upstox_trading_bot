#!/usr/bin/env python3
"""
UPSTOX TRADING BOT DIRECTORY ORGANIZER
For: SOUROYAL123
Date: 2025-08-24 16:15:00 UTC
Purpose: Clean up root directory while organizing non-essential files
"""

import os
import sys
import shutil
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | ORGANIZER | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()

# Current timestamp for backups and logs
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

# Configuration
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
USER = "SOUROYAL123"

# Files to keep in root directory (ESSENTIAL FILES)
ESSENTIAL_FILES = [
    "upstox_ultimate enterprise_hybrid_trading_bot.py",  # Main bot file
    ".env",                                              # Core credentials
    "ultimate_config_nifty50_SOUROYAL123.py",            # Current active config
    f"upstox_ultimate_{USER}_20250823.db",               # Database file
    "quick_access.bat",                                  # Quick menu
    "run_bot.py",                                        # Easy launcher
    "README.md",                                         # Documentation
    "requirements.txt",                                  # Dependencies
    "organize_trading_dir.py"                            # This script
]

# File categorization for organized directory
FILE_CATEGORIES = {
    "config": [
        "config_top200_SOUROYAL123.py",
        "nifty50_symbols.py",
        "ultimate_config_override_SOUROYAL123.py",
        "*.json",
        "*.yaml",
        "*.yml"
    ],
    
    "scripts": [
        "setup.sh",
        "stock_scanner.py",
        "organize_ultimate.bat",
        "*.sh",
        "*.bat",
        "fix_imports.py",
        "working_fix.py",
        "final_fix.py",
        "complete_fix.py",
        "quick_fix.py"
    ],
    
    "backups": [
        "backup_manager.py",
        "run_backup.bat",
        "quick_backup.bat",
        "*.bak",
        "backup_history.log"
    ],
    
    "logs": [
        "upstox_ultimate_*.log",
        "upstox_errors_*.log",
        "upstox_trades_*.log",
        "*.log"
    ],
    
    "docs": [
        "TRADING_BOT_ORGANIZATION.md",
        "*.md",
        "*.pdf",
        "*.txt"
    ],
    
    "misc": [
        "*"  # Catch-all for remaining files
    ]
}

def create_organized_directory():
    """Create the 'organized' directory structure"""
    logger.info("Creating 'organized' directory structure...")
    
    organized_dir = os.path.join(ROOT_DIR, "organized")
    if not os.path.exists(organized_dir):
        os.makedirs(organized_dir)
        logger.info("Created main 'organized' directory")
    
    # Create subdirectories
    created_count = 0
    for directory in FILE_CATEGORIES.keys():
        dir_path = os.path.join(organized_dir, directory)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            logger.info(f"Created directory: organized/{directory}/")
            created_count += 1
    
    if created_count == 0:
        logger.info("All subdirectories already exist")
    else:
        logger.info(f"Created {created_count} subdirectories")

def is_essential_file(filename):
    """Check if a file is in the essential files list"""
    for pattern in ESSENTIAL_FILES:
        if pattern == filename:
            return True
    return False

def categorize_file(filename):
    """Determine which category a file belongs to"""
    import fnmatch
    
    for category, patterns in FILE_CATEGORIES.items():
        for pattern in patterns:
            if fnmatch.fnmatch(filename, pattern):
                return category
    
    return "misc"  # Default category

def organize_files():
    """Organize non-essential files into the organized directory"""
    logger.info("Organizing non-essential files...")
    
    organized_dir = os.path.join(ROOT_DIR, "organized")
    
    # Get all files in root directory
    all_files = [f for f in os.listdir(ROOT_DIR) 
               if os.path.isfile(os.path.join(ROOT_DIR, f))]
    
    moved_count = 0
    essential_count = 0
    
    for file in all_files:
        # Skip essential files
        if is_essential_file(file):
            essential_count += 1
            logger.info(f"Keeping essential file in root: {file}")
            continue
        
        # Determine category
        category = categorize_file(file)
        target_dir = os.path.join(organized_dir, category)
        
        # Move file to appropriate subdirectory
        source_path = os.path.join(ROOT_DIR, file)
        target_path = os.path.join(target_dir, file)
        
        # Handle file already exists in target
        if os.path.exists(target_path):
            backup_path = os.path.join(
                target_dir, 
                f"{os.path.splitext(file)[0]}_{TIMESTAMP}{os.path.splitext(file)[1]}"
            )
            shutil.move(target_path, backup_path)
            logger.info(f"Created backup of existing file: {os.path.basename(backup_path)}")
        
        # Move the file
        try:
            shutil.move(source_path, target_path)
            logger.info(f"Moved to organized/{category}/: {file}")
            moved_count += 1
        except Exception as e:
            logger.error(f"Failed to move {file}: {str(e)}")
    
    logger.info(f"Kept {essential_count} essential files in root directory")
    logger.info(f"Moved {moved_count} non-essential files to 'organized' directory")

def create_inventory_file():
    """Create an inventory file listing all organized files"""
    logger.info("Creating file inventory...")
    
    organized_dir = os.path.join(ROOT_DIR, "organized")
    inventory_path = os.path.join(organized_dir, "file_inventory.txt")
    
    with open(inventory_path, "w", encoding="utf-8") as f:
        f.write("UPSTOX TRADING BOT - FILE INVENTORY\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC\n")
        f.write(f"User: {USER}\n")
        f.write("="*80 + "\n\n")
        
        # List essential files
        f.write("ESSENTIAL FILES (ROOT DIRECTORY)\n")
        f.write("-"*40 + "\n")
        root_files = [file for file in os.listdir(ROOT_DIR) 
                    if os.path.isfile(os.path.join(ROOT_DIR, file))]
        for file in sorted(root_files):
            f.write(f"  {file}\n")
        
        f.write("\n")
        
        # List organized files by category
        for category in sorted(FILE_CATEGORIES.keys()):
            category_dir = os.path.join(organized_dir, category)
            if os.path.exists(category_dir):
                files = [f for f in os.listdir(category_dir) 
                       if os.path.isfile(os.path.join(category_dir, f))]
                
                if files:
                    f.write(f"ORGANIZED: {category.upper()}\n")
                    f.write("-"*40 + "\n")
                    for file in sorted(files):
                        f.write(f"  {file}\n")
                    f.write("\n")
    
    logger.info(f"Created inventory file: {inventory_path}")
    return inventory_path

def update_quick_access(inventory_path):
    """Update quick_access.bat to include organized directory paths"""
    quick_access_path = os.path.join(ROOT_DIR, "quick_access.bat")
    
    if not os.path.exists(quick_access_path):
        logger.warning("quick_access.bat not found, skipping update")
        return
    
    try:
        with open(quick_access_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Update paths to organized directory
        content = content.replace("organized\\config", "organized\\config")
        content = content.replace("organized\\data", "organized\\misc")
        content = content.replace("organized\\scripts", "organized\\scripts")
        
        # Update inventory path
        content = content.replace("organized\\final_inventory.txt", 
                                 "organized\\file_inventory.txt")
        
        with open(quick_access_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        logger.info("Updated quick_access.bat with organized directory paths")
    except Exception as e:
        logger.error(f"Failed to update quick_access.bat: {str(e)}")

def main():
    """Main function to organize trading bot directory"""
    print("\n" + "="*80)
    print(f"UPSTOX TRADING BOT DIRECTORY ORGANIZER - {USER}")
    print(f"Current Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*80 + "\n")
    
    try:
        # Create organized directory structure
        create_organized_directory()
        
        # Organize non-essential files
        organize_files()
        
        # Create inventory file
        inventory_path = create_inventory_file()
        
        # Update quick access script
        update_quick_access(inventory_path)
        
        print("\n" + "="*80)
        print("DIRECTORY ORGANIZATION COMPLETE!")
        print("="*80)
        print("Essential files have been kept in the root directory.")
        print("All other files have been moved to the 'organized' directory.")
        print(f"A file inventory has been created at: organized/file_inventory.txt")
        print("The quick_access.bat script has been updated to use the new paths.")
        print("="*80 + "\n")
        
        logger.info("Directory organization completed successfully")
        
    except Exception as e:
        logger.error(f"Error during directory organization: {str(e)}")
        print(f"\nError: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())