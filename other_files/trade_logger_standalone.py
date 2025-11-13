#!/usr/bin/env python3
"""
UPSTOX TRADE LOGGER - STANDALONE VERSION
For: SOUROYAL123
Date: 2025-08-25 03:43:17
Purpose: Watch trade logs and update Google Sheets automatically
"""

import os
import sys
import json
import time
import datetime
import gspread
import csv
from oauth2client.service_account import ServiceAccountCredentials
from pathlib import Path

class TradeLogWatcher:
    """Watches trade logs and updates Google Sheets automatically"""
    
    def __init__(self):
        self.credentials_file = 'upstox-sheets-credentials.json'
        self.spreadsheet_id = None
        self.trade_log_file = None
        self.last_position = 0
        self.sheets_connector = None
        self.running = False
    
    def setup(self):
        """Set up the Trade Log Watcher"""
        print("\n" + "="*70)
        print("UPSTOX TRADE LOGGER - STANDALONE VERSION")
        print(f"For: SOUROYAL123 | Date: 2025-08-25 03:43:17")
        print("="*70 + "\n")
        
        # Get spreadsheet ID
        self.spreadsheet_id = input("Enter your Google Spreadsheet ID: ")
        if not self.spreadsheet_id:
            print("❌ No spreadsheet ID provided.")
            return False
        
        # Find trade log file
        print("\nSelect your trade log file (or enter path manually):")
        print("1. trades.csv")
        print("2. trades.json")
        print("3. trade_history.csv")
        print("4. Manual path entry")
        
        choice = input("\nEnter choice (1-4): ")
        
        if choice == "1":
            self.trade_log_file = "trades.csv"
        elif choice == "2":
            self.trade_log_file = "trades.json"
        elif choice == "3":
            self.trade_log_file = "trade_history.csv"
        elif choice == "4":
            self.trade_log_file = input("Enter the full path to your trade log file: ")
        else:
            print("❌ Invalid choice.")
            return False
        
        # Check if file exists
        if not os.path.exists(self.trade_log_file):
            print(f"❌ File not found: {self.trade_log_file}")
            return False
        
        # Initialize Google Sheets connector
        try:
            from upstox_sheets_logger_existing import UpstoxSheetsLogger
            self.sheets_connector = UpstoxSheetsLogger(spreadsheet_id=self.spreadsheet_id)
            
            if not self.sheets_connector.connected:
                print("❌ Failed to connect to Google Sheets.")
                return False
            
            print(f"✅ Connected to Google Sheets: {self.sheets_connector.get_spreadsheet_url()}")
        except Exception as e:
            print(f"❌ Failed to initialize Google Sheets connector: {str(e)}")
            return False
        
        # Get initial file position
        self.last_position = os.path.getsize(self.trade_log_file)
        
        print("\n" + "="*70)
        print("✅ TRADE LOGGER SETUP COMPLETE!")
        print("="*70)
        print(f"\nWatching: {self.trade_log_file}")
        print(f"Google Sheet: {self.sheets_connector.get_spreadsheet_url()}")
        print("\nLogger is running... Press Ctrl+C to stop.")
        print("="*70)
        
        return True
    
    def start(self):
        """Start watching the trade log file"""
        if not self.sheets_connector or not self.trade_log_file:
            if not self.setup():
                return
        
        self.running = True
        
        try:
            while self.running:
                # Check if file exists
                if not os.path.exists(self.trade_log_file):
                    print(f"❌ File not found: {self.trade_log_file}")
                    time.sleep(5)
                    continue
                
                # Check if file has been modified
                current_size = os.path.getsize(self.trade_log_file)
                
                if current_size > self.last_position:
                    # File has grown, process new lines
                    self.process_new_trades()
                    self.last_position = current_size
                
                # Sleep for a bit
                time.sleep(2)
        
        except KeyboardInterrupt:
            print("\n⚠️ Stopping trade logger...")
            self.running = False
        
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            self.running = False
    
    def process_new_trades(self):
        """Process new trades from the log file"""
        try:
            # Determine file type
            if self.trade_log_file.endswith('.csv'):
                self.process_csv_trades()
            elif self.trade_log_file.endswith('.json'):
                self.process_json_trades()
            else:
                # Try CSV format first, then JSON if that fails
                try:
                    self.process_csv_trades()
                except:
                    self.process_json_trades()
        
        except Exception as e:
            print(f"❌ Error processing trades: {str(e)}")
    
    def process_csv_trades(self):
        """Process new trades from a CSV file"""
        with open(self.trade_log_file, 'r') as f:
            f.seek(self.last_position)
            reader = csv.DictReader([f.readline().strip() for line in f])
            
            for row in reader:
                # Convert CSV row to trade data
                trade_data = self.convert_csv_to_trade(row)
                
                # Log to Google Sheets
                if trade_data.get('status', '').upper() == 'OPEN':
                    self.sheets_connector.log_trade(trade_data)
                else:
                    # This is an update to an existing trade
                    trade_id = trade_data.get('trade_id')
                    if trade_id:
                        updates = {
                            "status": trade_data.get('status', 'CLOSED'),
                            "exit_price": trade_data.get('exit_price', ''),
                            "exit_time": trade_data.get('exit_time', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                            "pnl": trade_data.get('pnl', ''),
                            "exit_reason": trade_data.get('exit_reason', '')
                        }
                        self.sheets_connector.update_trade(trade_id, updates)
    
    def process_json_trades(self):
        """Process new trades from a JSON file"""
        with open(self.trade_log_file, 'r') as f:
            f.seek(self.last_position)
            lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                try:
                    # Parse JSON line
                    trade_data = json.loads(line)
                    
                    # Log to Google Sheets
                    if trade_data.get('status', '').upper() == 'OPEN':
                        self.sheets_connector.log_trade(trade_data)
                    else:
                        # This is an update to an existing trade
                        trade_id = trade_data.get('trade_id')
                        if trade_id:
                            updates = {
                                "status": trade_data.get('status', 'CLOSED'),
                                "exit_price": trade_data.get('exit_price', ''),
                                "exit_time": trade_data.get('exit_time', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                                "pnl": trade_data.get('pnl', ''),
                                "exit_reason": trade_data.get('exit_reason', '')
                            }
                            self.sheets_connector.update_trade(trade_id, updates)
                
                except json.JSONDecodeError:
                    print(f"❌ Invalid JSON line: {line}")
    
    def convert_csv_to_trade(self, row):
        """Convert a CSV row to trade data"""
        # This is a best-effort conversion - field names may vary
        trade_data = {}
        
        # Common CSV field mappings
        mappings = {
            'trade_id': ['trade_id', 'id', 'order_id', 'tradeid'],
            'symbol': ['symbol', 'instrument', 'scrip', 'stock'],
            'action': ['action', 'side', 'transaction_type', 'order_type', 'type'],
            'entry_price': ['entry_price', 'price', 'execution_price', 'avg_price'],
            'quantity': ['quantity', 'qty', 'size', 'volume'],
            'status': ['status', 'order_status', 'state'],
            'stop_loss': ['stop_loss', 'sl', 'stoploss'],
            'take_profit': ['take_profit', 'tp', 'target'],
            'exit_price': ['exit_price', 'closing_price', 'close_price'],
            'pnl': ['pnl', 'profit_loss', 'profit', 'pl'],
            'exit_reason': ['exit_reason', 'reason', 'close_reason']
        }
        
        # Try to match fields
        for target, possible_names in mappings.items():
            for name in possible_names:
                if name in row:
                    trade_data[target] = row[name]
                    break
        
        # Add timestamps if missing
        if 'date' not in trade_data:
            trade_data['date'] = datetime.datetime.now().strftime("%Y-%m-%d")
        if 'time' not in trade_data:
            trade_data['time'] = datetime.datetime.now().strftime("%H:%M:%S")
        
        return trade_data

if __name__ == "__main__":
    watcher = TradeLogWatcher()
    watcher.start()