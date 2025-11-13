#!/usr/bin/env python3
"""
PRODUCTION BACKUP & RECOVERY SYSTEM
Automated backup and recovery for trading bot data
"""

import os
import sys
import shutil
import sqlite3
import json
import zipfile
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import schedule
import time

class ProductionBackup:
    """Automated backup and recovery system"""
    
    def __init__(self):
        self.backup_dir = os.getenv('BACKUP_DIR', 'backups')
        self.db_path = os.getenv('DATABASE_PATH', 'trading_data.db')
        self.retention_days = int(os.getenv('BACKUP_RETENTION_DAYS', '90'))
        self.max_backups = 100
        
        # Create backup directory
        os.makedirs(self.backup_dir, exist_ok=True)
        
    def create_database_backup(self) -> str:
        """Create database backup"""
        try:
            if not os.path.exists(self.db_path):
                print(f"⚠️ Database file not found: {self.db_path}")
                return ""
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"trading_data_backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            # Copy database file
            shutil.copy2(self.db_path, backup_path)
            
            print(f"✅ Database backup created: {backup_filename}")
            return backup_path
            
        except Exception as e:
            print(f"❌ Database backup failed: {e}")
            return ""
    
    def create_config_backup(self) -> str:
        """Create configuration backup"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"config_backup_{timestamp}.zip"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            with zipfile.ZipFile(backup_path, 'w') as zip_file:
                # Backup configuration files (but not .env with credentials)
                config_files = [
                    '.env.template',
                    'production_security.py',
                    'production_monitor.py',
                    'deploy.ps1'
                ]
                
                for file in config_files:
                    if os.path.exists(file):
                        zip_file.write(file)
                
                # Backup logs directory
                if os.path.exists('logs'):
                    for root, dirs, files in os.walk('logs'):
                        for file in files:
                            if file.endswith('.log'):
                                file_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_path)
                                zip_file.write(file_path, arcname)
            
            print(f"✅ Configuration backup created: {backup_filename}")
            return backup_path
            
        except Exception as e:
            print(f"❌ Configuration backup failed: {e}")
            return ""
    
    def export_trading_performance(self) -> str:
        """Export trading performance data"""
        try:
            if not os.path.exists(self.db_path):
                return ""
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            export_filename = f"performance_export_{timestamp}.json"
            export_path = os.path.join(self.backup_dir, export_filename)
            
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get performance data
            performance_data = {
                'export_date': datetime.now().isoformat(),
                'trades': [],
                'sessions': [],
                'daily_summary': []
            }
            
            # Export trades
            cursor.execute("""
                SELECT * FROM live_trades 
                ORDER BY timestamp DESC LIMIT 1000
            """)
            trades = cursor.fetchall()
            performance_data['trades'] = [dict(trade) for trade in trades]
            
            # Export sessions
            cursor.execute("""
                SELECT * FROM trading_sessions 
                ORDER BY start_time DESC LIMIT 50
            """)
            sessions = cursor.fetchall()
            performance_data['sessions'] = [dict(session) for session in sessions]
            
            # Calculate daily summaries
            cursor.execute("""
                SELECT 
                    DATE(timestamp) as trade_date,
                    COUNT(*) as total_trades,
                    SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as winning_trades,
                    SUM(pnl) as total_pnl,
                    AVG(pnl) as avg_pnl,
                    MAX(pnl) as max_profit,
                    MIN(pnl) as max_loss
                FROM live_trades 
                WHERE timestamp >= datetime('now', '-30 days')
                GROUP BY DATE(timestamp)
                ORDER BY trade_date DESC
            """)
            daily_data = cursor.fetchall()
            performance_data['daily_summary'] = [dict(day) for day in daily_data]
            
            conn.close()
            
            # Write to JSON file
            with open(export_path, 'w') as f:
                json.dump(performance_data, f, indent=2, default=str)
            
            print(f"✅ Performance data exported: {export_filename}")
            return export_path
            
        except Exception as e:
            print(f"❌ Performance export failed: {e}")
            return ""
    
    def cleanup_old_backups(self):
        """Remove old backup files"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            removed_count = 0
            
            for filename in os.listdir(self.backup_dir):
                file_path = os.path.join(self.backup_dir, filename)
                
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    if file_time < cutoff_date:
                        os.remove(file_path)
                        removed_count += 1
            
            if removed_count > 0:
                print(f"🧹 Cleaned up {removed_count} old backup files")
            
        except Exception as e:
            print(f"❌ Backup cleanup failed: {e}")
    
    def create_full_backup(self) -> Dict[str, str]:
        """Create complete backup"""
        print(f"💾 Creating full backup at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        backups = {
            'database': self.create_database_backup(),
            'config': self.create_config_backup(),
            'performance': self.export_trading_performance()
        }
        
        # Cleanup old backups
        self.cleanup_old_backups()
        
        success_count = sum(1 for path in backups.values() if path)
        print(f"✅ Full backup completed: {success_count}/3 components backed up")
        
        return backups
    
    def restore_database(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            if not os.path.exists(backup_path):
                print(f"❌ Backup file not found: {backup_path}")
                return False
            
            # Create backup of current database
            current_backup = f"{self.db_path}.restore_backup"
            if os.path.exists(self.db_path):
                shutil.copy2(self.db_path, current_backup)
                print(f"✅ Current database backed up to: {current_backup}")
            
            # Restore from backup
            shutil.copy2(backup_path, self.db_path)
            print(f"✅ Database restored from: {backup_path}")
            
            return True
            
        except Exception as e:
            print(f"❌ Database restore failed: {e}")
            return False
    
    def list_backups(self) -> List[Dict]:
        """List available backups"""
        backups = []
        
        try:
            for filename in os.listdir(self.backup_dir):
                file_path = os.path.join(self.backup_dir, filename)
                
                if os.path.isfile(file_path):
                    stat = os.stat(file_path)
                    backups.append({
                        'filename': filename,
                        'path': file_path,
                        'size_mb': stat.st_size / (1024**2),
                        'created': datetime.fromtimestamp(stat.st_ctime),
                        'type': self._get_backup_type(filename)
                    })
            
            # Sort by creation time (newest first)
            backups.sort(key=lambda x: x['created'], reverse=True)
            
        except Exception as e:
            print(f"❌ Error listing backups: {e}")
        
        return backups
    
    def _get_backup_type(self, filename: str) -> str:
        """Determine backup type from filename"""
        if 'trading_data' in filename:
            return 'database'
        elif 'config' in filename:
            return 'config'
        elif 'performance' in filename:
            return 'performance'
        else:
            return 'unknown'

def main():
    """Main backup script"""
    print("💾 Production Backup System")
    print("===========================")
    
    backup_system = ProductionBackup()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'backup':
            backup_system.create_full_backup()
        
        elif command == 'list':
            backups = backup_system.list_backups()
            print(f"\n📋 Available backups ({len(backups)} files):")
            for backup in backups[:10]:  # Show latest 10
                print(f"  {backup['filename']} ({backup['type']}) - "
                      f"{backup['size_mb']:.2f}MB - {backup['created'].strftime('%Y-%m-%d %H:%M')}")
        
        elif command == 'restore' and len(sys.argv) > 2:
            backup_path = sys.argv[2]
            backup_system.restore_database(backup_path)
        
        elif command == 'cleanup':
            backup_system.cleanup_old_backups()
        
        elif command == 'schedule':
            print("📅 Starting scheduled backup service...")
            # Schedule backups every 4 hours
            schedule.every(4).hours.do(backup_system.create_full_backup)
            
            try:
                while True:
                    schedule.run_pending()
                    time.sleep(300)  # Check every 5 minutes
            except KeyboardInterrupt:
                print("\n🛑 Scheduled backup service stopped")
        
        else:
            print("❌ Unknown command. Usage:")
            print("  python production_backup.py backup")
            print("  python production_backup.py list")
            print("  python production_backup.py restore <backup_file>")
            print("  python production_backup.py cleanup")
            print("  python production_backup.py schedule")
    
    else:
        # Default: create backup
        backup_system.create_full_backup()

if __name__ == "__main__":
    main()
