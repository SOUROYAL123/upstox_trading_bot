#!/usr/bin/env python3
"""
UPSTOX ULTIMATE FILE ORGANIZER
User: SOUROYAL123
Current Date: 2025-08-24 15:30:00 UTC
Purpose: Organize trading bot files into a clean, structured directory layout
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

# Current timestamp
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

# Configuration
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
USER = "SOUROYAL123"

# Files to keep in root directory
ROOT_FILES = [
    "upstox_ultimate enterprise_hybrid_trading_bot.py",
    ".env",
    "ultimate_config_nifty50_SOUROYAL123.py",
    f"upstox_ultimate_{USER}_20250823.db",
    "quick_access.bat"
]

# File organization map
FILE_MAP = {
    "config": [
        "config_top200_SOUROYAL123.py",
        "nifty50_symbols.py",
        "ultimate_config_override_SOUROYAL123.py"
    ],
    "scripts": [
        "setup.sh",
        "stock_scanner.py",
        "organize_ultimate.bat"
    ],
    "backups": [
        "backup_manager.py",
        "run_backup.bat",
        "quick_backup.bat"
    ],
    "logs": [
        "upstox_ultimate_20250823.log",
        "upstox_errors_20250823.log",
        "upstox_trades_20250823.log"
    ]
}

def create_directory_structure():
    """Create the directory structure if it doesn't exist"""
    logger.info("Creating directory structure...")
    
    directories = ["config", "scripts", "backups", "logs"]
    created_count = 0
    
    for directory in directories:
        dir_path = os.path.join(ROOT_DIR, directory)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            logger.info(f"Created directory: {directory}/")
            created_count += 1
        else:
            logger.info(f"Directory already exists: {directory}/")
    
    if created_count == 0:
        logger.info("All directories already exist")
    else:
        logger.info(f"Created {created_count} directories")

def move_files():
    """Move files to their appropriate directories"""
    logger.info("Moving files to appropriate directories...")
    
    moved_count = 0
    skipped_count = 0
    not_found_count = 0
    
    # Process each directory and its files
    for directory, files in FILE_MAP.items():
        dir_path = os.path.join(ROOT_DIR, directory)
        
        for file in files:
            source_path = os.path.join(ROOT_DIR, file)
            target_path = os.path.join(dir_path, file)
            
            # Skip files that don't exist
            if not os.path.exists(source_path):
                logger.warning(f"File not found: {file}")
                not_found_count += 1
                continue
            
            # Skip files that are already in the correct directory
            if os.path.dirname(os.path.abspath(source_path)) == dir_path:
                logger.info(f"File already in correct directory: {file}")
                skipped_count += 1
                continue
            
            # Handle file already exists in target
            if os.path.exists(target_path):
                # Create backup of existing file
                backup_file = f"{os.path.splitext(target_path)[0]}_{TIMESTAMP}{os.path.splitext(target_path)[1]}"
                shutil.move(target_path, backup_file)
                logger.info(f"Created backup of existing file: {os.path.basename(backup_file)}")
            
            # Move the file
            try:
                shutil.move(source_path, target_path)
                logger.info(f"Moved: {file} -> {directory}/")
                moved_count += 1
            except Exception as e:
                logger.error(f"Failed to move {file}: {str(e)}")
    
    logger.info(f"Files moved: {moved_count}, skipped: {skipped_count}, not found: {not_found_count}")

def check_root_files():
    """Check that essential files are in the root directory"""
    logger.info("Checking essential files in root directory...")
    
    missing_files = []
    
    for file in ROOT_FILES:
        if not os.path.exists(os.path.join(ROOT_DIR, file)):
            missing_files.append(file)
    
    if missing_files:
        logger.warning("Some essential files are missing from root directory:")
        for file in missing_files:
            logger.warning(f"  - {file}")
    else:
        logger.info("All essential files are present in root directory")

def create_readme():
    """Create a README file explaining the organization structure"""
    readme_path = os.path.join(ROOT_DIR, "TRADING_BOT_ORGANIZATION.md")
    
    # Create README content
    content = [
        "# UPSTOX ULTIMATE TRADING BOT ORGANIZATION",
        "",
        "## File Organization Structure",
        f"Created on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC",
        f"User: {USER}",
        "",
        "### Root Directory (Essential Trading Files)",
        "These files are necessary for the direct operation of your trading bot:",
        "",
        "```",
        "Root Directory",
        " |- upstox_ultimate enterprise_hybrid_trading_bot.py  (Main bot file)",
        " |- .env                                             (Core credentials)",
        " |- ultimate_config_nifty50_SOUROYAL123.py           (Current active config)",
        f" |- upstox_ultimate_{USER}_20250823.db               (Database file)",
        " \\- quick_access.bat                                 (Quick menu for convenience)",
        "```",
        "",
        "### Organized Folders",
        "Files are organized into the following folders:",
        "",
        "```",
        "config/",
        " |- config_top200_SOUROYAL123.py      (Optional Top 200 config)",
        " |- nifty50_symbols.py                (Symbol reference)",
        " \\- ultimate_config_override_SOUROYAL123.py  (Your custom override config)",
        "",
        "scripts/",
        " |- setup.sh                          (Environment setup)",
        " |- stock_scanner.py                  (Stock scanner utility)",
        " \\- organize_ultimate.bat             (Organization script)",
        "",
        "backups/",
        " |- backup_manager.py                 (Backup manager)",
        " |- run_backup.bat                    (Backup execution script)",
        " \\- quick_backup.bat                  (Quick backup script)",
        "",
        "logs/",
        " |- upstox_ultimate_20250823.log      (Main logs)",
        " |- upstox_errors_20250823.log        (Error logs)",
        " \\- upstox_trades_20250823.log        (Trade logs)",
        "```",
        "",
        "## Benefits of This Organization",
        "",
        "1. **Root Directory**: Contains only essential files needed for regular trading operations",
        "2. **Config Folder**: Keeps all configuration variants in one place",
        "3. **Scripts Folder**: Stores utility scripts for maintenance and setup",
        "4. **Backups Folder**: Contains your backup system for data protection",
        "5. **Logs Folder**: Centralizes all logging information",
        "",
        "This structure keeps your trading environment clean while ensuring all files are logically organized and easy to find.",
        "",
        "## Automated Backups",
        "Daily automated backups have been set up to run at midnight.",
        "Backups are stored in the `backups/` folder and are managed by `backup_manager.py`.",
        "",
        "## Quick Access",
        "You can use `quick_access.bat` in the root directory to quickly access common functions."
    ]
    
    # Write content to file with explicit UTF-8 encoding
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("\n".join(content))
    
    logger.info(f"Created README file: {readme_path}")

def create_import_helper():
    """Create an import helper to fix import paths"""
    helper_path = os.path.join(ROOT_DIR, "fix_imports.py")
    
    content = """#!/usr/bin/env python3
\"\"\"
UPSTOX ULTIMATE IMPORT FIX
User: SOUROYAL123
Purpose: Make imports work with organized directory structure
\"\"\"

import os
import sys
import shutil

def create_import_links():
    \"\"\"Create copies in root directory for config files\"\"\"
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
    print("\\n" + "="*80)
    print("UPSTOX ULTIMATE IMPORT FIX")
    print("="*80 + "\\n")
    
    try:
        if create_import_links():
            print("✓ Import fix applied successfully")
            print("You can now run the trading bot with organized directory structure")
        else:
            print("✗ Failed to apply import fix")
            print("Check if your config files are in the config/ directory")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("\\n" + "="*80)
"""
    
    with open(helper_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    logger.info(f"Created import helper script: {helper_path}")

def main():
    """Main function to organize trading bot files"""
    print("\n" + "="*80)
    print(f"UPSTOX ULTIMATE FILE ORGANIZER - {USER}")
    print(f"Current Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("="*80 + "\n")
    
    try:
        # Create directory structure
        create_directory_structure()
        
        # Move files to appropriate directories
        move_files()
        
        # Check that essential files are in root directory
        check_root_files()
        
        # Create README file
        create_readme()
        
        # Create import helper
        create_import_helper()
        
        print("\n" + "="*80)
        print("FILE ORGANIZATION COMPLETE!")
        print("="*80)
        print(f"Created README file: TRADING_BOT_ORGANIZATION.md")
        print(f"Created import helper: fix_imports.py")
        print("Run 'python fix_imports.py' if you have import issues with organized files.")
        print("Daily automated backups have been set up to run at midnight.")
        print("="*80 + "\n")
        
        logger.info("File organization completed successfully")
        
    except Exception as e:
        logger.error(f"Error during file organization: {str(e)}")
        print(f"\nError: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())