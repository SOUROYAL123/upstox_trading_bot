#!/usr/bin/env python3
"""
UPSTOX ULTIMATE BOT - GOOGLE SHEETS CONNECTOR
For: SOUROYAL123
Date: 2025-08-24 18:22:23 UTC
Purpose: Connect Upstox Ultimate Bot to Google Sheets for trade tracking
"""

import os
import sys
import json
import time
import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from pathlib import Path

class UpstoxGoogleSheetsConnector:
    """Connects Upstox Ultimate Bot to Google Sheets for trade tracking"""
    
    def __init__(self, credentials_file='upstox-sheets-credentials.json', spreadsheet_name=None):
        """Initialize the Google Sheets connector"""
        self.credentials_file = credentials_file
        self.spreadsheet_name = spreadsheet_name or f"Upstox_Ultimate_Trades_SOUROYAL123_{datetime.datetime.now().strftime('%Y%m%d')}"
        self.client = None
        self.spreadsheet = None
        self.trade_sheet = None
        self.summary_sheet = None
        self.performance_sheet = None
        self.last_update = None
        self.connected = False
        
        # Trade data columns
        self.trade_columns = [
            "Trade ID", "Date", "Time", "Symbol", "Action", "Price", "Quantity", 
            "Order Type", "Trade Value", "Stop Loss", "Take Profit", "Strategy Signal",
            "Confidence", "MA Status", "RSI", "MACD", "Volume Factor", "Status"
        ]
        
        # Summary data columns
        self.summary_columns = [
            "Total Trades", "Open Trades", "Closed Trades", "Winning Trades", 
            "Losing Trades", "Win Rate", "Total P&L", "Max Drawdown", "Best Trade",
            "Worst Trade", "Avg Profit (Winners)", "Avg Loss (Losers)"
        ]
        
        # Performance data columns
        self.performance_columns = [
            "Date", "Day P&L", "Trades Taken", "Winners", "Losers", "Cumulative P&L"
        ]
    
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
            
            # Check if spreadsheet already exists
            try:
                self.spreadsheet = self.client.open(self.spreadsheet_name)
                print(f"✅ Connected to existing spreadsheet: {self.spreadsheet_name}")
            except gspread.exceptions.SpreadsheetNotFound:
                # Create new spreadsheet
                self.spreadsheet = self.client.create(self.spreadsheet_name)
                print(f"✅ Created new spreadsheet: {self.spreadsheet_name}")
                
                # Share with the user (replace with actual email)
                user_email = input("Enter your Google account email for spreadsheet sharing: ")
                if user_email and '@' in user_email:
                    self.spreadsheet.share(user_email, perm_type='user', role='writer')
                    print(f"✅ Shared spreadsheet with: {user_email}")
            
            # Set up worksheets
            self._setup_worksheets()
            
            self.connected = True
            self.last_update = datetime.datetime.now()
            print(f"✅ Google Sheets connection established at {self.last_update}")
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
            self.trade_sheet.append_row(self.trade_columns)
            self._format_header(self.trade_sheet)
        else:
            self.trade_sheet = self.spreadsheet.worksheet("Trades")
        
        # Set up Summary worksheet
        if "Summary" not in worksheet_titles:
            self.summary_sheet = self.spreadsheet.add_worksheet(title="Summary", rows=10, cols=15)
            self.summary_sheet.append_row(self.summary_columns)
            self._format_header(self.summary_sheet)
            # Add empty row for data
            self.summary_sheet.append_row(["0"] * len(self.summary_columns))
        else:
            self.summary_sheet = self.spreadsheet.worksheet("Summary")
        
        # Set up Performance worksheet
        if "Performance" not in worksheet_titles:
            self.performance_sheet = self.spreadsheet.add_worksheet(title="Performance", rows=365, cols=10)
            self.performance_sheet.append_row(self.performance_columns)
            self._format_header(self.performance_sheet)
        else:
            self.performance_sheet = self.spreadsheet.worksheet("Performance")
        
        # Delete the default Sheet1 if it exists
        if "Sheet1" in worksheet_titles:
            self.spreadsheet.del_worksheet(self.spreadsheet.worksheet("Sheet1"))
    
    def _format_header(self, worksheet):
        """Format the header row of a worksheet"""
        # Get header cells
        header_cells = worksheet.range(f"A1:{chr(65 + len(worksheet.row_values(1)) - 1)}1")
        
        # Apply formatting
        for cell in header_cells:
            cell.value = cell.value.upper()
        
        worksheet.update_cells(header_cells)
    
    def log_trade(self, trade_data):
        """Log a trade to the Trades worksheet"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Ensure all required columns are present (use empty string for missing values)
            row_data = []
            for col in self.trade_columns:
                row_data.append(trade_data.get(col, ""))
            
            # Add timestamp if not present
            if not trade_data.get("Date"):
                now = datetime.datetime.now()
                row_data[1] = now.strftime("%Y-%m-%d")  # Date column
                row_data[2] = now.strftime("%H:%M:%S")  # Time column
            
            # Append to Trades sheet
            self.trade_sheet.append_row(row_data)
            
            # Update last update time
            self.last_update = datetime.datetime.now()
            
            print(f"✅ Trade logged to Google Sheets: {trade_data.get('Symbol')} {trade_data.get('Action')}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to log trade: {str(e)}")
            
            # Try to reconnect and retry once
            try:
                print("🔄 Attempting to reconnect to Google Sheets...")
                self.connect()
                self.trade_sheet.append_row(row_data)
                print("✅ Successfully reconnected and logged trade")
                return True
            except:
                print("❌ Reconnection failed")
                return False
    
    def update_summary(self, summary_data):
        """Update the Summary worksheet with latest trading statistics"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Prepare row data
            row_data = []
            for col in self.summary_columns:
                row_data.append(summary_data.get(col, ""))
            
            # Update second row (first row is header)
            cell_list = self.summary_sheet.range(f"A2:{chr(65 + len(self.summary_columns) - 1)}2")
            for i, cell in enumerate(cell_list):
                cell.value = row_data[i]
            
            self.summary_sheet.update_cells(cell_list)
            
            # Update last update time
            self.last_update = datetime.datetime.now()
            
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
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            
            # Find row with today's date if it exists
            date_col = self.performance_sheet.col_values(1)
            row_index = None
            
            for i, date in enumerate(date_col):
                if date == today:
                    row_index = i + 1  # +1 because gspread is 1-indexed
                    break
            
            # Prepare row data
            row_data = []
            for col in self.performance_columns:
                row_data.append(performance_data.get(col, ""))
            
            if not row_index:
                # Add new row
                self.performance_sheet.append_row(row_data)
            else:
                # Update existing row
                cell_list = self.performance_sheet.range(f"A{row_index}:{chr(65 + len(self.performance_columns) - 1)}{row_index}")
                for i, cell in enumerate(cell_list):
                    cell.value = row_data[i]
                
                self.performance_sheet.update_cells(cell_list)
            
            # Update last update time
            self.last_update = datetime.datetime.now()
            
            print(f"✅ Performance data updated in Google Sheets")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update performance data: {str(e)}")
            return False
    
    def get_open_trades(self):
        """Get all open trades from the Trades worksheet"""
        if not self.connected:
            if not self.connect():
                return []
        
        try:
            # Get all trades
            all_trades = self.trade_sheet.get_all_records()
            
            # Filter for open trades
            open_trades = [trade for trade in all_trades if trade.get("Status", "").upper() == "OPEN"]
            
            return open_trades
            
        except Exception as e:
            print(f"❌ Failed to get open trades: {str(e)}")
            return []
    
    def update_trade_status(self, trade_id, new_status, exit_price=None, exit_time=None):
        """Update the status of a specific trade"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            # Find the trade by ID
            trade_ids = self.trade_sheet.col_values(1)  # First column is Trade ID
            row_index = None
            
            for i, tid in enumerate(trade_ids):
                if tid == str(trade_id):
                    row_index = i + 1  # +1 because gspread is 1-indexed
                    break
            
            if not row_index:
                print(f"❌ Trade ID {trade_id} not found")
                return False
            
            # Update status (Status is the last column)
            status_col = chr(65 + len(self.trade_columns) - 1)
            self.trade_sheet.update_cell(row_index, ord(status_col) - 64, new_status)
            
            # Update exit price and time if provided
            if exit_price:
                # Assuming there's an Exit Price column after the columns we defined
                exit_price_col = chr(65 + len(self.trade_columns))
                self.trade_sheet.update_cell(row_index, ord(exit_price_col) - 64, exit_price)
            
            if exit_time:
                # Assuming there's an Exit Time column after Exit Price
                exit_time_col = chr(65 + len(self.trade_columns) + 1)
                self.trade_sheet.update_cell(row_index, ord(exit_time_col) - 64, exit_time)
            
            print(f"✅ Updated trade {trade_id} status to {new_status}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update trade status: {str(e)}")
            return False
    
    def get_spreadsheet_url(self):
        """Get the URL of the spreadsheet"""
        if not self.connected or not self.spreadsheet:
            if not self.connect():
                return None
        
        return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet.id}"


def create_credentials_file():
    """Create a sample credentials file if it doesn't exist"""
    
    credentials_file = 'upstox-sheets-credentials.json'
    
    if os.path.exists(credentials_file):
        print(f"✅ Credentials file already exists: {credentials_file}")
        return True
    
    print("\n" + "="*70)
    print("GOOGLE SHEETS API CREDENTIALS SETUP")
    print("="*70)
    print("\nTo connect to Google Sheets, you need to create a service account and download credentials.\n")
    print("Follow these steps:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select an existing one")
    print("3. Go to 'APIs & Services' > 'Library'")
    print("4. Search for and enable 'Google Sheets API'")
    print("5. Go to 'APIs & Services' > 'Credentials'")
    print("6. Click 'Create Credentials' > 'Service Account'")
    print("7. Fill in the details and click 'Done'")
    print("8. Click on the created service account > 'Keys' > 'Add Key' > 'Create new key'")
    print("9. Select JSON format and download the file")
    print("10. Rename the downloaded file to 'upstox-sheets-credentials.json' and place it in this directory\n")
    
    input("Press Enter when you've completed these steps...")
    
    if os.path.exists(credentials_file):
        print(f"✅ Credentials file found: {credentials_file}")
        return True
    else:
        print(f"❌ Credentials file not found: {credentials_file}")
        print("Please complete the steps above to set up Google Sheets integration.")
        return False


def modify_bot_script():
    """Modify the main bot script to integrate Google Sheets logging"""
    
    bot_file = "upstox_ultimate enterprise_hybrid_trading_bot.py"
    
    if not os.path.exists(bot_file):
        print(f"❌ Could not find the main bot file: {bot_file}")
        return False
    
    # Create backup
    backup_file = f"{bot_file}.sheets_backup"
    with open(bot_file, "r", encoding="utf-8") as f:
        original_content = f.read()
    
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(original_content)
    
    print(f"✅ Created backup of original file: {backup_file}")
    
    # Define the Google Sheets integration code to add
    sheets_integration_code = """
# Google Sheets Integration
from upstox_google_sheets_connector import UpstoxGoogleSheetsConnector

# Initialize Google Sheets connector
try:
    sheets_connector = UpstoxGoogleSheetsConnector()
    sheets_connected = sheets_connector.connect()
    if sheets_connected:
        print(f"✅ Connected to Google Sheets: {sheets_connector.get_spreadsheet_url()}")
    else:
        print("⚠️ Google Sheets connection failed. Trading will continue without Google Sheets logging.")
except Exception as e:
    print(f"⚠️ Google Sheets integration error: {str(e)}")
    sheets_connected = False
"""
    
    # Add import at the top of the file
    import_position = original_content.find("import datetime")
    if import_position == -1:
        import_position = original_content.find("import time")
    
    if import_position == -1:
        print("❌ Could not find a suitable position to add Google Sheets imports")
        return False
    
    modified_content = original_content[:import_position] + sheets_integration_code + original_content[import_position:]
    
    # Add trade logging to the execute_trade function
    trade_function = "def execute_trade"
    trade_function_pos = modified_content.find(trade_function)
    
    if trade_function_pos == -1:
        print("❌ Could not find the execute_trade function")
        return False
    
    # Find the end of the function
    func_start = modified_content.find("{", trade_function_pos)
    
    # Find where to add the logging code (before the return statement)
    return_pos = modified_content.find("return", func_start)
    if return_pos == -1:
        print("❌ Could not find the return statement in execute_trade function")
        return False
    
    # Add the logging code
    sheets_logging_code = """
        # Google Sheets logging
        if 'sheets_connected' in globals() and sheets_connected:
            try:
                # Prepare trade data for Google Sheets
                trade_data = {
                    "Trade ID": trade_id,
                    "Date": datetime.datetime.now().strftime("%Y-%m-%d"),
                    "Time": datetime.datetime.now().strftime("%H:%M:%S"),
                    "Symbol": symbol,
                    "Action": action,
                    "Price": entry_price,
                    "Quantity": quantity,
                    "Order Type": order_type,
                    "Trade Value": entry_price * quantity,
                    "Stop Loss": stop_loss,
                    "Take Profit": take_profit,
                    "Strategy Signal": signal,
                    "Confidence": confidence,
                    "MA Status": ma_status,
                    "RSI": rsi_value,
                    "MACD": macd_value,
                    "Volume Factor": volume_factor,
                    "Status": "OPEN"
                }
                
                # Log trade to Google Sheets
                sheets_connector.log_trade(trade_data)
                
                # Update summary
                all_trades = db.get_all_trades()
                open_trades = [t for t in all_trades if t['status'] == 'OPEN']
                closed_trades = [t for t in all_trades if t['status'] != 'OPEN']
                winning_trades = [t for t in closed_trades if t.get('pnl', 0) > 0]
                losing_trades = [t for t in closed_trades if t.get('pnl', 0) <= 0]
                
                # Calculate summary statistics
                summary_data = {
                    "Total Trades": len(all_trades),
                    "Open Trades": len(open_trades),
                    "Closed Trades": len(closed_trades),
                    "Winning Trades": len(winning_trades),
                    "Losing Trades": len(losing_trades),
                    "Win Rate": f"{len(winning_trades)/len(closed_trades)*100:.2f}%" if closed_trades else "0%",
                    "Total P&L": sum([t.get('pnl', 0) for t in closed_trades]),
                    "Max Drawdown": min([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Best Trade": max([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Worst Trade": min([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Avg Profit (Winners)": sum([t.get('pnl', 0) for t in winning_trades])/len(winning_trades) if winning_trades else 0,
                    "Avg Loss (Losers)": sum([t.get('pnl', 0) for t in losing_trades])/len(losing_trades) if losing_trades else 0
                }
                
                # Update summary in Google Sheets
                sheets_connector.update_summary(summary_data)
                
                # Update performance data
                today = datetime.datetime.now().strftime("%Y-%m-%d")
                today_trades = [t for t in all_trades if t.get('entry_time', '').startswith(today)]
                today_closed = [t for t in today_trades if t['status'] != 'OPEN']
                today_pnl = sum([t.get('pnl', 0) for t in today_closed])
                today_winners = len([t for t in today_closed if t.get('pnl', 0) > 0])
                today_losers = len([t for t in today_closed if t.get('pnl', 0) <= 0])
                
                performance_data = {
                    "Date": today,
                    "Day P&L": today_pnl,
                    "Trades Taken": len(today_trades),
                    "Winners": today_winners,
                    "Losers": today_losers,
                    "Cumulative P&L": sum([t.get('pnl', 0) for t in closed_trades])
                }
                
                # Update performance in Google Sheets
                sheets_connector.log_daily_performance(performance_data)
                
            except Exception as e:
                logger.error(f"Failed to log trade to Google Sheets: {str(e)}")
        """
    
    # Insert the logging code before the return statement
    modified_content = modified_content[:return_pos] + sheets_logging_code + modified_content[return_pos:]
    
    # Similarly, add code to update trade status when a trade is closed
    close_trade_function = "def close_trade"
    close_function_pos = modified_content.find(close_trade_function)
    
    if close_function_pos == -1:
        print("❌ Could not find the close_trade function")
    else:
        # Find the end of the function
        close_func_start = modified_content.find("{", close_function_pos)
        
        # Find where to add the logging code (before the return statement)
        close_return_pos = modified_content.find("return", close_func_start)
        
        if close_return_pos == -1:
            print("❌ Could not find the return statement in close_trade function")
        else:
            # Add the logging code
            close_sheets_logging_code = """
        # Google Sheets logging for trade closure
        if 'sheets_connected' in globals() and sheets_connected:
            try:
                # Update trade status in Google Sheets
                sheets_connector.update_trade_status(
                    trade_id=trade_id,
                    new_status=f"CLOSED ({exit_reason})",
                    exit_price=exit_price,
                    exit_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
                
                # Update summary and performance after closing trade
                all_trades = db.get_all_trades()
                open_trades = [t for t in all_trades if t['status'] == 'OPEN']
                closed_trades = [t for t in all_trades if t['status'] != 'OPEN']
                winning_trades = [t for t in closed_trades if t.get('pnl', 0) > 0]
                losing_trades = [t for t in closed_trades if t.get('pnl', 0) <= 0]
                
                # Calculate summary statistics
                summary_data = {
                    "Total Trades": len(all_trades),
                    "Open Trades": len(open_trades),
                    "Closed Trades": len(closed_trades),
                    "Winning Trades": len(winning_trades),
                    "Losing Trades": len(losing_trades),
                    "Win Rate": f"{len(winning_trades)/len(closed_trades)*100:.2f}%" if closed_trades else "0%",
                    "Total P&L": sum([t.get('pnl', 0) for t in closed_trades]),
                    "Max Drawdown": min([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Best Trade": max([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Worst Trade": min([t.get('pnl', 0) for t in closed_trades]) if closed_trades else 0,
                    "Avg Profit (Winners)": sum([t.get('pnl', 0) for t in winning_trades])/len(winning_trades) if winning_trades else 0,
                    "Avg Loss (Losers)": sum([t.get('pnl', 0) for t in losing_trades])/len(losing_trades) if losing_trades else 0
                }
                
                # Update summary in Google Sheets
                sheets_connector.update_summary(summary_data)
                
                # Update performance data
                today = datetime.datetime.now().strftime("%Y-%m-%d")
                today_trades = [t for t in all_trades if t.get('entry_time', '').startswith(today)]
                today_closed = [t for t in today_trades if t['status'] != 'OPEN']
                today_pnl = sum([t.get('pnl', 0) for t in today_closed])
                today_winners = len([t for t in today_closed if t.get('pnl', 0) > 0])
                today_losers = len([t for t in today_closed if t.get('pnl', 0) <= 0])
                
                performance_data = {
                    "Date": today,
                    "Day P&L": today_pnl,
                    "Trades Taken": len(today_trades),
                    "Winners": today_winners,
                    "Losers": today_losers,
                    "Cumulative P&L": sum([t.get('pnl', 0) for t in closed_trades])
                }
                
                # Update performance in Google Sheets
                sheets_connector.log_daily_performance(performance_data)
                
            except Exception as e:
                logger.error(f"Failed to update trade in Google Sheets: {str(e)}")
            """
            
            # Insert the logging code before the return statement
            modified_content = modified_content[:close_return_pos] + close_sheets_logging_code + modified_content[close_return_pos:]
    
    # Write the modified content back to the file
    with open(bot_file, "w", encoding="utf-8") as f:
        f.write(modified_content)
    
    print(f"✅ Successfully modified {bot_file} to include Google Sheets integration")
    return True


def main():
    print("\n" + "="*70)
    print("UPSTOX ULTIMATE BOT - GOOGLE SHEETS CONNECTOR")
    print(f"For: SOUROYAL123 | Date: 2025-08-24 18:22:23 UTC")
    print("="*70 + "\n")
    
    print("This script will connect your Upstox Ultimate Bot to Google Sheets for trade tracking.\n")
    
    try:
        # Step 1: Create credentials file
        if not create_credentials_file():
            return 1
        
        # Step 2: Modify bot script
        if not modify_bot_script():
            return 1
        
        print("\n" + "="*70)
        print("✅ GOOGLE SHEETS INTEGRATION SUCCESSFULLY CONFIGURED!")
        print("="*70)
        print("\nYou can now run the bot with Google Sheets integration:")
        print("  python \"upstox_ultimate enterprise_hybrid_trading_bot.py\"")
        print("\nAll your trades will be automatically logged to Google Sheets in real-time.")
        print("\nMake sure to check the spreadsheet URL when the bot starts.")
        print("="*70)
        return 0
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())