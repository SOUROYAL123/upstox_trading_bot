#!/usr/bin/env python3
"""
UPSTOX SHEETS LOGGER - USING EXISTING SPREADSHEET
For: SOUROYAL123
Date: 2025-08-25 03:26:00 UTC
Purpose: Connect to an existing Google Sheet for Upstox trade tracking
"""

import os
import sys
import json
import time
import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

class UpstoxSheetsLogger:
    """Universal Google Sheets logger for any Upstox trading bot using existing spreadsheet"""
    
    def __init__(self, user_id="SOUROYAL123", credentials_file='upstox-sheets-credentials.json', spreadsheet_id=None):
        """Initialize the Google Sheets logger with optional existing spreadsheet ID"""
        self.user_id = user_id
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.spreadsheet = None
        self.trade_sheet = None
        self.summary_sheet = None
        self.performance_sheet = None
        self.connected = False
        
        # Initialize the connection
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
            
            # Open existing spreadsheet if ID is provided, otherwise ask for an ID
            if not self.spreadsheet_id:
                self.spreadsheet_id = input("\nEnter an existing Google Spreadsheet ID (found in the URL): ")
            
            if not self.spreadsheet_id:
                print("❌ No spreadsheet ID provided.")
                return False
            
            try:
                self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
                print(f"✅ Connected to existing spreadsheet: {self.spreadsheet.title}")
            except gspread.exceptions.SpreadsheetNotFound:
                print(f"❌ Could not find spreadsheet with ID: {self.spreadsheet_id}")
                return False
            
            # Set up worksheets
            self._setup_worksheets()
            
            self.connected = True
            print(f"✅ Google Sheets connection established: {self.get_spreadsheet_url()}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to Google Sheets: {str(e)}")
            return False
    
    def _setup_worksheets(self):
        """Set up the worksheets for trade tracking"""
        
        # Get list of worksheet titles
        worksheet_titles = [ws.title for ws in self.spreadsheet.worksheets()]
        
        # Set up Trades worksheet
        if "Trades" not in worksheet_titles:
            self.trade_sheet = self.spreadsheet.add_worksheet(title="Trades", rows=1000, cols=20)
            headers = [
                "Trade ID", "Date", "Time", "Symbol", "Action", "Entry Price", 
                "Quantity", "Order Type", "Stop Loss", "Take Profit", "Status",
                "Exit Price", "Exit Time", "P&L", "Exit Reason", "Notes"
            ]
            self.trade_sheet.append_row(headers)
        else:
            self.trade_sheet = self.spreadsheet.worksheet("Trades")
        
        # Set up Summary worksheet
        if "Summary" not in worksheet_titles:
            self.summary_sheet = self.spreadsheet.add_worksheet(title="Summary", rows=10, cols=15)
            headers = [
                "Total Trades", "Open Trades", "Closed Trades", "Winning Trades", 
                "Losing Trades", "Win Rate", "Total P&L", "Max Drawdown", "Best Trade",
                "Worst Trade", "Avg Profit", "Avg Loss"
            ]
            self.summary_sheet.append_row(headers)
            # Add empty row for data
            self.summary_sheet.append_row(["0"] * len(headers))
        else:
            self.summary_sheet = self.spreadsheet.worksheet("Summary")
        
        # Set up Performance worksheet
        if "Performance" not in worksheet_titles:
            self.performance_sheet = self.spreadsheet.add_worksheet(title="Performance", rows=365, cols=10)
            headers = [
                "Date", "Day P&L", "Trades Taken", "Winners", "Losers", "Cumulative P&L"
            ]
            self.performance_sheet.append_row(headers)
        else:
            self.performance_sheet = self.spreadsheet.worksheet("Performance")
    
    def log_trade(self, trade_data):
        """Log a trade to the Trades worksheet"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Prepare row data
            row_data = [
                trade_data.get("trade_id", ""),
                trade_data.get("date", datetime.datetime.now().strftime("%Y-%m-%d")),
                trade_data.get("time", datetime.datetime.now().strftime("%H:%M:%S")),
                trade_data.get("symbol", ""),
                trade_data.get("action", ""),
                trade_data.get("entry_price", ""),
                trade_data.get("quantity", ""),
                trade_data.get("order_type", "MARKET"),
                trade_data.get("stop_loss", ""),
                trade_data.get("take_profit", ""),
                trade_data.get("status", "OPEN"),
                trade_data.get("exit_price", ""),
                trade_data.get("exit_time", ""),
                trade_data.get("pnl", ""),
                trade_data.get("exit_reason", ""),
                trade_data.get("notes", "")
            ]
            
            # Append to Trades sheet
            self.trade_sheet.append_row(row_data)
            
            print(f"✅ Trade logged to Google Sheets: {trade_data.get('symbol')} {trade_data.get('action')}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to log trade: {str(e)}")
            return False
    
    def update_trade(self, trade_id, updates):
        """Update an existing trade by trade_id"""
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
            
            # Get the current row data
            row_data = self.trade_sheet.row_values(row_index)
            
            # Update only the fields that are provided
            column_map = {
                "status": 11,
                "exit_price": 12,
                "exit_time": 13,
                "pnl": 14,
                "exit_reason": 15,
                "notes": 16
            }
            
            for field, value in updates.items():
                if field in column_map:
                    col_index = column_map[field]
                    self.trade_sheet.update_cell(row_index, col_index, value)
            
            print(f"✅ Updated trade {trade_id} in Google Sheets")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update trade: {str(e)}")
            return False
    
    def update_summary(self, summary_data):
        """Update the Summary worksheet"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Prepare row data
            row_data = [
                summary_data.get("total_trades", "0"),
                summary_data.get("open_trades", "0"),
                summary_data.get("closed_trades", "0"),
                summary_data.get("winning_trades", "0"),
                summary_data.get("losing_trades", "0"),
                summary_data.get("win_rate", "0%"),
                summary_data.get("total_pnl", "0"),
                summary_data.get("max_drawdown", "0"),
                summary_data.get("best_trade", "0"),
                summary_data.get("worst_trade", "0"),
                summary_data.get("avg_profit", "0"),
                summary_data.get("avg_loss", "0")
            ]
            
            # Update row 2 (row 1 is headers)
            cell_list = self.summary_sheet.range('A2:L2')
            for i, cell in enumerate(cell_list):
                cell.value = row_data[i]
            
            self.summary_sheet.update_cells(cell_list)
            
            print(f"✅ Summary data updated in Google Sheets")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update summary: {str(e)}")
            return False
    
    def log_daily_performance(self, performance_data):
        """Log daily performance data"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Check if today's date already exists
            today = performance_data.get("date", datetime.datetime.now().strftime("%Y-%m-%d"))
            
            # Find row with today's date if it exists
            date_col = self.performance_sheet.col_values(1)
            row_index = None
            
            for i, date in enumerate(date_col):
                if date == today:
                    row_index = i + 1  # +1 because gspread is 1-indexed
                    break
            
            # Prepare row data
            row_data = [
                today,
                performance_data.get("day_pnl", "0"),
                performance_data.get("trades_taken", "0"),
                performance_data.get("winners", "0"),
                performance_data.get("losers", "0"),
                performance_data.get("cumulative_pnl", "0")
            ]
            
            if not row_index:
                # Add new row
                self.performance_sheet.append_row(row_data)
            else:
                # Update existing row
                cell_list = self.performance_sheet.range(f'A{row_index}:F{row_index}')
                for i, cell in enumerate(cell_list):
                    cell.value = row_data[i]
                
                self.performance_sheet.update_cells(cell_list)
            
            print(f"✅ Performance data updated in Google Sheets")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update performance data: {str(e)}")
            return False
    
    def get_spreadsheet_url(self):
        """Get the URL of the spreadsheet"""
        if not self.connected or not self.spreadsheet:
            if not self.connect():
                return None
        
        return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}"

# Simple usage example
if __name__ == "__main__":
    print("\n" + "="*70)
    print("UPSTOX SHEETS LOGGER - USING EXISTING SPREADSHEET")
    print(f"For: SOUROYAL123 | Date: 2025-08-25 03:26:00 UTC")
    print("="*70 + "\n")
    
    print("This script connects to an existing Google Sheet for trade tracking.\n")
    
    print("Steps to prepare your spreadsheet:")
    print("1. Go to https://docs.google.com/spreadsheets")
    print("2. Click '+ Blank' to create a new empty spreadsheet")
    print("3. Rename it to something like 'Upstox Trading Log'")
    print("4. Share it with your service account email (found in your credentials file)")
    print("5. Copy the spreadsheet ID from the URL (the long string between /d/ and /edit)")
    print("   Example: https://docs.google.com/spreadsheets/d/1A2B3C4D5E6F7G8H9I0J1K2L3M4N/edit\n")
    print("   In this example, the spreadsheet ID is: 1A2B3C4D5E6F7G8H9I0J1K2L3M4N\n")
    
    # Create logger instance
    logger = UpstoxSheetsLogger()
    
    if logger.connected:
        print("\n" + "="*70)
        print("✅ GOOGLE SHEETS LOGGER READY!")
        print("="*70)
        print(f"\nYour Google Sheet is connected at:")
        print(f"  {logger.get_spreadsheet_url()}")
        print("\nUse the following code in your trading bot to log trades:")
        print("""
# At the top of your bot file:
from upstox_sheets_logger_existing import UpstoxSheetsLogger
sheets_logger = UpstoxSheetsLogger(spreadsheet_id="YOUR_SPREADSHEET_ID_HERE")

# When opening a trade:
sheets_logger.log_trade({
    "trade_id": "12345",
    "symbol": "RELIANCE",
    "action": "BUY",
    "entry_price": 2500.50,
    "quantity": 10,
    "stop_loss": 2450.00,
    "take_profit": 2600.00
})

# When closing a trade:
sheets_logger.update_trade("12345", {
    "status": "CLOSED",
    "exit_price": 2580.75,
    "exit_time": "2025-08-25 15:30:45",
    "pnl": 802.50,
    "exit_reason": "TAKE_PROFIT"
})
        """)
        print("="*70)
    else:
        print("\n❌ Failed to set up Google Sheets logger.")