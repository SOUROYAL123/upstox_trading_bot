#!/usr/bin/env python3
"""
UPSTOX ULTIMATE DATABASE BACKUP MANAGER - FIXED VERSION
User: SOUROYAL123
Current Date: 2025-08-24 15:10:00 UTC
Version: 1.0.1 - Windows Compatible
"""

import os
import sys
import time
import logging
import sqlite3
import shutil
import argparse
from datetime import datetime, timedelta
import subprocess
import requests
from pathlib import Path

# ==================== CONFIGURATION ====================
# Database file to backup (update this path to the correct location)
DB_FILE = "upstox_ultimate_SOUROYAL123_20250823.db"  # In the same directory

# Backup settings
BACKUP_DIR = "backups"  # Backup subdirectory
MAX_BACKUPS = 10  # Maximum number of backups to keep
BACKUP_INTERVAL_HOURS = 24  # Time between automatic backups
VERIFY_BACKUP = True  # Verify backup integrity

# Telegram notification settings (from your bot configuration)
TELEGRAM_ENABLED = True
TELEGRAM_TOKEN = "7857871370:AAFkj1qgYGuytr0-kqW7aJqLAxfhZbhkpHc"
TELEGRAM_CHAT_ID = "5750713528"

# ==================== LOGGING SETUP ====================
# Create backup directory if it doesn't exist
if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

# Configure logging without emojis (Windows compatible)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)8s | BACKUP | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(os.path.join(BACKUP_DIR, "backup_history.log"), encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger()

# ==================== BACKUP FUNCTIONS ====================
def create_backup(db_file, backup_dir):
    """Create a timestamped backup of the database"""
    try:
        # Check if source database exists
        if not os.path.exists(db_file):
            logger.error(f"Database file not found: {db_file}")
            return None
            
        # Create backup directory if it doesn't exist
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            
        # Generate timestamped backup filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"upstox_ultimate_SOUROYAL123_backup_{timestamp}.db"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Copy database file
        shutil.copy2(db_file, backup_path)
        
        # Verify backup if enabled
        if VERIFY_BACKUP:
            if verify_backup(db_file, backup_path):
                logger.info(f"Backup created and verified: {backup_filename}")
                return backup_path
            else:
                logger.error(f"Backup verification failed: {backup_filename}")
                os.remove(backup_path)  # Remove invalid backup
                return None
        else:
            logger.info(f"Backup created: {backup_filename}")
            return backup_path
            
    except Exception as e:
        logger.error(f"Backup failed: {str(e)}")
        return None

def verify_backup(source_db, backup_db):
    """Verify backup database integrity and completeness"""
    try:
        # Connect to source database
        source_conn = sqlite3.connect(source_db)
        source_cursor = source_conn.cursor()
        
        # Get source database tables
        source_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        source_tables = source_cursor.fetchall()
        
        # Connect to backup database
        backup_conn = sqlite3.connect(backup_db)
        backup_cursor = backup_conn.cursor()
        
        # Get backup database tables
        backup_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        backup_tables = backup_cursor.fetchall()
        
        # Compare number of tables
        if len(source_tables) != len(backup_tables):
            logger.error(f"Table count mismatch: Source={len(source_tables)}, Backup={len(backup_tables)}")
            return False
            
        # Verify integrity of backup database
        backup_cursor.execute("PRAGMA integrity_check;")
        integrity_result = backup_cursor.fetchone()[0]
        
        if integrity_result != "ok":
            logger.error(f"Integrity check failed: {integrity_result}")
            return False
            
        # Compare row counts in key tables
        key_tables = ["trades", "orders", "ma_crossovers", "performance_metrics"]
        for table in key_tables:
            try:
                source_cursor.execute(f"SELECT COUNT(*) FROM {table};")
                source_count = source_cursor.fetchone()[0]
                
                backup_cursor.execute(f"SELECT COUNT(*) FROM {table};")
                backup_count = backup_cursor.fetchone()[0]
                
                if source_count != backup_count:
                    logger.error(f"Row count mismatch in {table}: Source={source_count}, Backup={backup_count}")
                    return False
            except:
                # Table might not exist, skip
                pass
                
        # Close connections
        source_conn.close()
        backup_conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"Verification failed: {str(e)}")
        return False

def cleanup_old_backups(backup_dir, max_backups):
    """Remove old backups exceeding the maximum limit"""
    try:
        # Get all backup files
        backup_files = []
        for file in os.listdir(backup_dir):
            if file.startswith("upstox_ultimate_SOUROYAL123_backup_") and file.endswith(".db"):
                backup_path = os.path.join(backup_dir, file)
                backup_files.append((backup_path, os.path.getmtime(backup_path)))
                
        # Sort by modification time (newest first)
        backup_files.sort(key=lambda x: x[1], reverse=True)
        
        # Keep only the maximum number of backups
        if len(backup_files) > max_backups:
            for backup_path, _ in backup_files[max_backups:]:
                os.remove(backup_path)
                logger.info(f"Removed old backup: {os.path.basename(backup_path)}")
                
        return True
        
    except Exception as e:
        logger.error(f"Cleanup failed: {str(e)}")
        return False

def send_telegram_notification(message):
    """Send notification via Telegram"""
    if not TELEGRAM_ENABLED:
        return
        
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        
        response = requests.post(url, data=data, timeout=10)
        
        if response.status_code == 200:
            logger.debug("Telegram notification sent")
        else:
            logger.warning(f"Failed to send Telegram notification: {response.status_code}")
            
    except Exception as e:
        logger.warning(f"Telegram notification error: {str(e)}")

def check_backup_needed():
    """Check if a backup is needed based on the interval"""
    try:
        # Get the timestamp of the most recent backup
        most_recent = None
        for file in os.listdir(BACKUP_DIR):
            if file.startswith("upstox_ultimate_SOUROYAL123_backup_") and file.endswith(".db"):
                backup_path = os.path.join(BACKUP_DIR, file)
                mtime = os.path.getmtime(backup_path)
                
                if most_recent is None or mtime > most_recent:
                    most_recent = mtime
        
        # If no previous backup or backup interval exceeded
        if most_recent is None:
            return True
            
        backup_time = datetime.fromtimestamp(most_recent)
        current_time = datetime.now()
        
        if (current_time - backup_time).total_seconds() >= (BACKUP_INTERVAL_HOURS * 3600):
            return True
            
        return False
        
    except Exception as e:
        logger.error(f"Backup check failed: {str(e)}")
        return True  # Default to making a backup on error

def list_backups():
    """List all available backups with details"""
    try:
        backup_files = []
        for file in os.listdir(BACKUP_DIR):
            if file.startswith("upstox_ultimate_SOUROYAL123_backup_") and file.endswith(".db"):
                backup_path = os.path.join(BACKUP_DIR, file)
                mtime = os.path.getmtime(backup_path)
                size = os.path.getsize(backup_path) / (1024 * 1024)  # Size in MB
                backup_files.append((file, mtime, size))
                
        if not backup_files:
            print("No backups found.")
            return
            
        # Sort by modification time (newest first)
        backup_files.sort(key=lambda x: x[1], reverse=True)
        
        print("\n=== ULTIMATE DATABASE BACKUPS ===")
        print(f"{'Backup File':<50} {'Date':<20} {'Size (MB)':<15}")
        print("-" * 85)
        
        for file, mtime, size in backup_files:
            date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
            print(f"{file:<50} {date_str:<20} {size:<15.2f}")
            
        print(f"\nTotal backups: {len(backup_files)}")
        print(f"Max backups: {MAX_BACKUPS}")
        
    except Exception as e:
        print(f"Error listing backups: {str(e)}")

# ==================== MAIN FUNCTIONS ====================
def perform_backup():
    """Perform complete backup process"""
    logger.info("Starting Ultimate database backup process...")
    
    # Create backup
    backup_path = create_backup(DB_FILE, BACKUP_DIR)
    
    if backup_path:
        # Clean up old backups
        cleanup_old_backups(BACKUP_DIR, MAX_BACKUPS)
        
        # Calculate statistics
        backup_size = os.path.getsize(backup_path) / (1024 * 1024)  # Size in MB
        source_size = os.path.getsize(DB_FILE) / (1024 * 1024)  # Size in MB
        
        backup_message = (
            f"<b>ULTIMATE DATABASE BACKUP COMPLETE</b>\n\n"
            f"User: SOUROYAL123\n"
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Backup: {os.path.basename(backup_path)}\n"
            f"Size: {backup_size:.2f} MB\n"
            f"Source DB: {source_size:.2f} MB\n\n"
            f"Successfully backed up trading database!"
        )
        
        send_telegram_notification(backup_message)
        logger.info(f"Backup complete: {os.path.basename(backup_path)} ({backup_size:.2f} MB)")
        return True
    else:
        # Send failure notification
        failure_message = (
            f"<b>ULTIMATE DATABASE BACKUP FAILED</b>\n\n"
            f"User: SOUROYAL123\n"
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Please check backup logs for details!"
        )
        
        send_telegram_notification(failure_message)
        logger.error("Backup process failed")
        return False

def setup_scheduler():
    """Set up automatic scheduling based on platform"""
    try:
        script_path = os.path.abspath(__file__)
        
        if os.name == 'nt':  # Windows
            # Create batch file for Task Scheduler
            batch_path = os.path.join(os.path.dirname(script_path), "run_backup.bat")
            with open(batch_path, 'w') as f:
                f.write(f'@echo off\n')
                f.write(f'cd "{os.path.dirname(script_path)}"\n')
                f.write(f'python "{script_path}" --auto\n')
            
            # Display Task Scheduler command
            print("\n=== WINDOWS SCHEDULING INSTRUCTIONS ===")
            print("To schedule automatic backups, run the following in Command Prompt:")
            print(f'schtasks /create /tn "UltimateDBBackup" /tr "{batch_path}" /sc DAILY /st 00:00\n')
            
        else:  # Linux/Mac
            # Display crontab command
            print("\n=== LINUX/MAC SCHEDULING INSTRUCTIONS ===")
            print("To schedule automatic backups, add the following line to your crontab (crontab -e):")
            print(f"0 0 * * * python3 {script_path} --auto\n")
            
        print("This will run a backup daily at midnight.")
        print("You can modify the schedule according to your needs.")
        
    except Exception as e:
        print(f"Error setting up scheduler: {str(e)}")

# ==================== COMMAND LINE INTERFACE ====================
def main():
    """Main function for command line interface"""
    parser = argparse.ArgumentParser(description="Upstox Ultimate Database Backup Manager")
    parser.add_argument("--auto", action="store_true", help="Run automatic backup if needed")
    parser.add_argument("--force", action="store_true", help="Force backup regardless of interval")
    parser.add_argument("--list", action="store_true", help="List all available backups")
    parser.add_argument("--schedule", action="store_true", help="Set up automatic scheduling")
    
    args = parser.parse_args()
    
    if args.list:
        list_backups()
    elif args.schedule:
        setup_scheduler()
    elif args.auto:
        if check_backup_needed() or args.force:
            perform_backup()
        else:
            logger.info("Backup not needed yet based on interval")
    elif args.force:
        perform_backup()
    else:
        # Interactive mode
        print("\n=== UPSTOX ULTIMATE DATABASE BACKUP MANAGER ===")
        print("1. Perform backup now")
        print("2. List existing backups")
        print("3. Set up automatic scheduling")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ")
        
        if choice == "1":
            perform_backup()
        elif choice == "2":
            list_backups()
        elif choice == "3":
            setup_scheduler()
        elif choice == "4":
            print("Exiting...")
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()