#!/usr/bin/env python3
"""
PRODUCTION HEALTH MONITOR
Real-time monitoring and alerting for trading bot
"""

import os
import sys
import time
import sqlite3
import json
import psutil
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class ProductionMonitor:
    """Production monitoring and alerting system"""
    
    def __init__(self):
        self.db_path = os.getenv('DATABASE_PATH', 'trading_data.db')
        self.alert_email = os.getenv('ALERT_EMAIL', '')
        self.smtp_config = {
            'server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'port': int(os.getenv('SMTP_PORT', '587')),
            'username': os.getenv('SMTP_USERNAME', ''),
            'password': os.getenv('SMTP_PASSWORD', '')
        }
        self.last_alert_time = {}
        self.alert_cooldown = 300  # 5 minutes
    
    def check_system_health(self) -> Dict:
        """Check overall system health"""
        health = {
            'timestamp': datetime.now().isoformat(),
            'status': 'HEALTHY',
            'issues': [],
            'metrics': {}
        }
        
        try:
            # CPU Usage
            cpu_percent = psutil.cpu_percent(interval=1)
            health['metrics']['cpu_usage'] = cpu_percent
            if cpu_percent > 90:
                health['issues'].append(f'High CPU usage: {cpu_percent}%')
                health['status'] = 'WARNING'
            
            # Memory Usage
            memory = psutil.virtual_memory()
            health['metrics']['memory_usage'] = memory.percent
            health['metrics']['memory_available_gb'] = memory.available / (1024**3)
            if memory.percent > 90:
                health['issues'].append(f'High memory usage: {memory.percent}%')
                health['status'] = 'WARNING'
            
            # Disk Space
            disk = psutil.disk_usage('.')
            free_gb = disk.free / (1024**3)
            health['metrics']['disk_free_gb'] = free_gb
            if free_gb < 5:
                health['issues'].append(f'Low disk space: {free_gb:.1f}GB')
                health['status'] = 'CRITICAL'
            
            # Network Connectivity
            try:
                response = requests.get('https://httpbin.org/status/200', timeout=5)
                health['metrics']['internet_status'] = 'OK' if response.status_code == 200 else 'FAILED'
            except:
                health['metrics']['internet_status'] = 'FAILED'
                health['issues'].append('Internet connectivity failed')
                health['status'] = 'CRITICAL'
            
            # Trading Bot Process
            bot_running = self.check_bot_process()
            health['metrics']['bot_running'] = bot_running
            if not bot_running:
                health['issues'].append('Trading bot process not found')
                health['status'] = 'CRITICAL'
            
        except Exception as e:
            health['issues'].append(f'Health check error: {str(e)}')
            health['status'] = 'ERROR'
        
        return health
    
    def check_bot_process(self) -> bool:
        """Check if trading bot process is running"""
        try:
            for process in psutil.process_iter(['pid', 'name', 'cmdline']):
                cmdline = process.info.get('cmdline', [])
                if cmdline and any('nse500_live_trading_production.py' in arg for arg in cmdline):
                    return True
            return False
        except:
            return False
    
    def check_database_health(self) -> Dict:
        """Check database health and recent activity"""
        db_health = {
            'status': 'OK',
            'issues': [],
            'metrics': {}
        }
        
        try:
            if not os.path.exists(self.db_path):
                db_health['issues'].append('Database file not found')
                db_health['status'] = 'CRITICAL'
                return db_health
            
            # Database size
            db_size_mb = os.path.getsize(self.db_path) / (1024**2)
            db_health['metrics']['size_mb'] = db_size_mb
            
            # Connect to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check recent trades
            cursor.execute("""
                SELECT COUNT(*) FROM live_trades 
                WHERE timestamp > datetime('now', '-1 hour')
            """)
            recent_trades = cursor.fetchone()[0]
            db_health['metrics']['recent_trades'] = recent_trades
            
            # Check total trades today
            cursor.execute("""
                SELECT COUNT(*), SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) 
                FROM live_trades 
                WHERE date(timestamp) = date('now')
            """)
            today_trades, winning_trades = cursor.fetchone()
            db_health['metrics']['today_trades'] = today_trades or 0
            db_health['metrics']['winning_trades'] = winning_trades or 0
            db_health['metrics']['win_rate'] = (winning_trades / max(today_trades, 1)) * 100
            
            # Check today's P&L
            cursor.execute("""
                SELECT SUM(pnl) FROM live_trades 
                WHERE date(timestamp) = date('now')
            """)
            today_pnl = cursor.fetchone()[0] or 0
            db_health['metrics']['today_pnl'] = today_pnl
            
            if today_pnl < -10000:  # More than 10k loss
                db_health['issues'].append(f'High daily loss: ₹{today_pnl:,.2f}')
                db_health['status'] = 'WARNING'
            
            conn.close()
            
        except Exception as e:
            db_health['issues'].append(f'Database check error: {str(e)}')
            db_health['status'] = 'ERROR'
        
        return db_health
    
    def send_alert(self, subject: str, message: str, priority: str = 'NORMAL'):
        """Send email alert with cooldown"""
        if not self.alert_email or not self.smtp_config['username']:
            print(f"📧 ALERT: {subject} - {message}")
            return
        
        # Check cooldown
        alert_key = f"{subject}_{priority}"
        now = time.time()
        if alert_key in self.last_alert_time:
            if now - self.last_alert_time[alert_key] < self.alert_cooldown:
                return  # Skip if too soon
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_config['username']
            msg['To'] = self.alert_email
            msg['Subject'] = f"🚨 Trading Bot Alert: {subject}"
            
            body = f"""
            TRADING BOT ALERT
            =================
            
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            Priority: {priority}
            Subject: {subject}
            
            Details:
            {message}
            
            This is an automated alert from the production trading bot monitoring system.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port'])
            server.starttls()
            server.login(self.smtp_config['username'], self.smtp_config['password'])
            server.send_message(msg)
            server.quit()
            
            self.last_alert_time[alert_key] = now
            print(f"📧 Alert sent: {subject}")
            
        except Exception as e:
            print(f"❌ Failed to send alert: {e}")
    
    def run_monitoring_cycle(self):
        """Run one monitoring cycle"""
        print(f"\n🔍 Running health check at {datetime.now().strftime('%H:%M:%S')}")
        
        # System health
        system_health = self.check_system_health()
        print(f"🖥️  System Status: {system_health['status']}")
        
        if system_health['issues']:
            for issue in system_health['issues']:
                print(f"   ⚠️ {issue}")
            
            if system_health['status'] in ['CRITICAL', 'ERROR']:
                self.send_alert(
                    'System Health Critical',
                    '\n'.join(system_health['issues']),
                    'CRITICAL'
                )
        
        # Database health
        db_health = self.check_database_health()
        print(f"💾 Database Status: {db_health['status']}")
        
        if 'today_pnl' in db_health['metrics']:
            pnl = db_health['metrics']['today_pnl']
            trades = db_health['metrics']['today_trades']
            win_rate = db_health['metrics']['win_rate']
            print(f"📊 Today: {trades} trades, ₹{pnl:,.2f} P&L, {win_rate:.1f}% win rate")
        
        if db_health['issues']:
            for issue in db_health['issues']:
                print(f"   ⚠️ {issue}")
            
            if db_health['status'] in ['WARNING', 'CRITICAL']:
                self.send_alert(
                    'Trading Performance Alert',
                    '\n'.join(db_health['issues']),
                    'WARNING' if db_health['status'] == 'WARNING' else 'CRITICAL'
                )
        
        # Resource usage
        print(f"🔧 CPU: {system_health['metrics'].get('cpu_usage', 0):.1f}% | "
              f"Memory: {system_health['metrics'].get('memory_usage', 0):.1f}% | "
              f"Disk: {system_health['metrics'].get('disk_free_gb', 0):.1f}GB free")
        
        return system_health, db_health

def main():
    """Main monitoring loop"""
    print("🚀 Production Trading Bot Monitor Started")
    print("==========================================")
    
    monitor = ProductionMonitor()
    
    try:
        while True:
            system_health, db_health = monitor.run_monitoring_cycle()
            
            # Sleep for 60 seconds
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")
    except Exception as e:
        print(f"❌ Monitor error: {e}")
        monitor.send_alert('Monitor Error', str(e), 'CRITICAL')

if __name__ == "__main__":
    main()
