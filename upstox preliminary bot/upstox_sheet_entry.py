#!/usr/bin/env python3
"""
UPSTOX SHEETS DIRECT ENTRY
For: SOUROYAL123
Date: 2025-08-25 03:55:00 UTC
Purpose: Simple script to manually log trades to Google Sheets
"""

import os
import sys
import json
import time
import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Your spreadsheet ID from Google Sheets URL
SPREADSHEET_ID = "1-bA2Eb-b9C1s08bP9_AihKjBB7soSS3jhZsyeuhMslo"
CREDENTIALS_FILE = "upstox-sheets-credentials.json"

class SheetsConnector:
    """Simple Google Sheets connector for manual trade logging"""
    
    def __init__(self):
        self.spreadsheet_id = SPREADSHEET_ID
        self.credentials_file = CREDENTIALS_FILE
        self.client = None
        self.spreadsheet = None
        self.trade_sheet = None
        self.connected = False
        self.connect()
    
    def connect(self):
        """Connect to Google Sheets API"""
        try:
            # Define the scope
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Check if credentials file exists
            if not os.path.exists(self.credentials_file):
                print(f"❌ Credentials file not found: {self.credentials_file}")
                return False
            
            # Authenticate with Google
            credentials = ServiceAccountCredentials.from_json_keyfile_name(self.credentials_file, scope)
            self.client = gspread.authorize(credentials)
            
            # Open existing spreadsheet
            try:
                self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
                print(f"✅ Connected to spreadsheet: {self.spreadsheet.title}")
            except gspread.exceptions.SpreadsheetNotFound:
                print(f"❌ Could not find spreadsheet with ID: {self.spreadsheet_id}")
                print("Please double-check your spreadsheet ID.")
                return False
            
            # Set up Trades worksheet
            try:
                self.trade_sheet = self.spreadsheet.worksheet("Trades")
            except gspread.exceptions.WorksheetNotFound:
                # Create Trades worksheet
                self.trade_sheet = self.spreadsheet.add_worksheet(title="Trades", rows=1000, cols=20)
                headers = [
                    "Trade ID", "Date", "Time", "Symbol", "Action", "Entry Price", 
                    "Quantity", "Order Type", "Stop Loss", "Take Profit", "Status",
                    "Exit Price", "Exit Time", "P&L", "Exit Reason", "Notes"
                ]
                self.trade_sheet.append_row(headers)
            
            self.connected = True
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to Google Sheets: {str(e)}")
            return False
    
    def log_trade(self, trade_id, symbol, action, entry_price, quantity, 
                 stop_loss=None, take_profit=None, order_type="MARKET", notes=None):
        """Log a new trade to Google Sheets"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Prepare row data
            now = datetime.datetime.now()
            row_data = [
                trade_id,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S"),
                symbol,
                action,
                entry_price,
                quantity,
                order_type,
                stop_loss if stop_loss else "",
                take_profit if take_profit else "",
                "OPEN",
                "",  # Exit Price
                "",  # Exit Time
                "",  # P&L
                "",  # Exit Reason
                notes if notes else ""
            ]
            
            # Append to Trades sheet
            self.trade_sheet.append_row(row_data)
            
            print(f"✅ Trade logged: {symbol} {action} @ {entry_price} x {quantity}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to log trade: {str(e)}")
            return False
    
    def update_trade(self, trade_id, exit_price, pnl, exit_reason="MANUAL", notes=None):
        """Update an existing trade when closed"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Get all trade IDs
            trade_ids = self.trade_sheet.col_values(1)  # First column is Trade ID
            
            # Find the row for this trade
            row_index = None
            for i, tid in enumerate(trade_ids):
                if tid == str(trade_id):
                    row_index = i + 1  # +1 because gspread is 1-indexed
                    break
            
            if not row_index:
                print(f"❌ Trade ID {trade_id} not found")
                return False
            
            # Update the cells
            now = datetime.datetime.now()
            
            # Status
            self.trade_sheet.update_cell(row_index, 11, "CLOSED")
            # Exit Price
            self.trade_sheet.update_cell(row_index, 12, exit_price)
            # Exit Time
            self.trade_sheet.update_cell(row_index, 13, now.strftime("%Y-%m-%d %H:%M:%S"))
            # P&L
            self.trade_sheet.update_cell(row_index, 14, pnl)
            # Exit Reason
            self.trade_sheet.update_cell(row_index, 15, exit_reason)
            
            # Notes (if provided)
            if notes:
                self.trade_sheet.update_cell(row_index, 16, notes)
            
            print(f"✅ Trade {trade_id} updated: Closed @ {exit_price}, P&L: {pnl}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update trade: {str(e)}")
            return False

def print_help():
    """Print help information"""
    print("\n" + "="*70)
    print("UPSTOX SHEETS DIRECT ENTRY - HELP")
    print("="*70)
    print("\nUsage:")
    print("  1. Log a new trade:")
    print("     python upstox_sheet_entry.py new TRADE_ID SYMBOL ACTION PRICE QUANTITY [STOP_LOSS] [TAKE_PROFIT]")
    print("\n  2. Update a trade (close):")
    print("     python upstox_sheet_entry.py update TRADE_ID EXIT_PRICE PNL [EXIT_REASON]")
    print("\nExamples:")
    print("  python upstox_sheet_entry.py new TRADE123 RELIANCE BUY 2500.50 10 2450.00 2600.00")
    print("  python upstox_sheet_entry.py update TRADE123 2580.75 802.50 TAKE_PROFIT")
    print("="*70)

def main():
    """Main function"""
    print("\n" + "="*70)
    print("UPSTOX SHEETS DIRECT ENTRY")
    print(f"For: SOUROYAL123 | Date: 2025-08-25 03:55:00 UTC")
    print("="*70)
    
    # Check arguments
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help', 'help']:
        print_help()
        return
    
    # Initialize connector
    connector = SheetsConnector()
    
    if not connector.connected:
        print("❌ Failed to connect to Google Sheets. Please check your credentials and spreadsheet ID.")
        return
    
    # Process command
    command = sys.argv[1].lower()
    
    if command == "new":
        if len(sys.argv) < 6:
            print("❌ Not enough arguments for new trade.")
            print_help()
            return
        
        trade_id = sys.argv[2]
        symbol = sys.argv[3]
        action = sys.argv[4]
        try:
            entry_price = float(sys.argv[5])
            quantity = int(sys.argv[6])
        except ValueError:
            print("❌ Price and quantity must be numbers.")
            return
        
        stop_loss = None
        take_profit = None
        
        if len(sys.argv) > 7:
            try:
                stop_loss = float(sys.argv[7])
            except ValueError:
                pass
        
        if len(sys.argv) > 8:
            try:
                take_profit = float(sys.argv[8])
            except ValueError:
                pass
        
        connector.log_trade(trade_id, symbol, action, entry_price, quantity, stop_loss, take_profit)
    
    elif command == "update":
        if len(sys.argv) < 5:
            print("❌ Not enough arguments for updating trade.")
            print_help()
            return
        
        trade_id = sys.argv[2]
        try:
            exit_price = float(sys.argv[3])
            pnl = float(sys.argv[4])
        except ValueError:
            print("❌ Exit price and P&L must be numbers.")
            return
        
        exit_reason = "MANUAL"
        if len(sys.argv) > 5:
            exit_reason = sys.argv[5]
        
        connector.update_trade(trade_id, exit_price, pnl, exit_reason)
    
    else:
        print(f"❌ Unknown command: {command}")
        print_help()

if __name__ == "__main__":
    main()