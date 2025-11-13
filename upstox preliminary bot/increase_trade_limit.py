#!/usr/bin/env python3
"""
INCREASE TRADE LIMIT UTILITY
For: SOUROYAL123
Date: 2025-08-25 06:28:36 UTC
Purpose: Increase trade count limit in configuration
"""

import json
import os

def increase_trade_limit(new_limit=25):
    """Increase the trade count limit in config file"""
    config_files = ['config.json', 'forced_live_config.json']
    updated = False
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"Processing {config_file}...")
            try:
                # Load config
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                # Get current limit
                current_limit = 10  # Default
                if 'trading' in config and 'trade_count_limit' in config['trading']:
                    current_limit = config['trading']['trade_count_limit']
                
                print(f"Current trade count limit: {current_limit}")
                
                # Update limit
                if 'trading' not in config:
                    config['trading'] = {}
                
                config['trading']['trade_count_limit'] = new_limit
                config['trading']['paper_mode'] = False  # Ensure paper mode is off
                
                # Save updated config
                with open(config_file, 'w') as f:
                    json.dump(config, f, indent=4)
                
                print(f"Updated {config_file} with new trade count limit: {new_limit}")
                updated = True
            
            except Exception as e:
                print(f"Error updating {config_file}: {e}")
    
    if not updated:
        print("No config files found. Creating new config.json...")
        
        # Create new config with increased limit
        config = {
            'trading': {
                'paper_mode': False,
                'trade_count_limit': new_limit,
                'max_positions': 3,
                'position_size': 1000,
                'stop_loss_percent': 1.0,
                'take_profit_percent': 2.0,
                'daily_loss_limit': 5000
            }
        }
        
        # Save new config
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
        
        print(f"Created new config.json with trade count limit: {new_limit}")
        updated = True
    
    return updated

if __name__ == "__main__":
    print("TRADE LIMIT INCREASE UTILITY")
    print("============================")
    
    try:
        new_limit = int(input("Enter new trade count limit (recommended: 25): "))
        if new_limit <= 0:
            print("Invalid limit. Using default value of 25.")
            new_limit = 25
    except:
        print("Invalid input. Using default value of 25.")
        new_limit = 25
    
    if increase_trade_limit(new_limit):
        print("\nTrade limit updated successfully!")
        print("You can now run your trading bot again.")
    else:
        print("\nFailed to update trade limit.")