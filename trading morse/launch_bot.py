#!/usr/bin/env python3
"""
SIMPLIFIED TRADING BOT LAUNCHER FOR ₹50,000 CAPITAL
Direct execution with error handling
"""

import os
import sys
import importlib.util
from datetime import datetime
from dotenv import load_dotenv

def load_main_bot():
    """Load the main trading bot module"""
    # Get the parent directory path
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bot_path = os.path.join(parent_dir, 'nse500_live_trading_production.py')
    
    if not os.path.exists(bot_path):
        raise FileNotFoundError(f"Trading bot file not found at: {bot_path}")
    
    # Load the module using importlib
    spec = importlib.util.spec_from_file_location("trading_bot", bot_path)
    trading_bot = importlib.util.module_from_spec(spec)
    sys.modules["trading_bot"] = trading_bot
    spec.loader.exec_module(trading_bot)
    
    return trading_bot

def main():
    print("🚀" + "="*60 + "🚀")
    print("   SIMPLIFIED TRADING BOT LAUNCHER FOR ₹50,000")
    print("🚀" + "="*60 + "🚀")
    print()
    
    # Load environment variables
    load_dotenv()
    
    # Show configuration
    capital = float(os.getenv('CAPITAL_AMOUNT', 50000))
    max_loss = float(os.getenv('MAX_DAILY_LOSS', 2500))
    max_profit = float(os.getenv('MAX_DAILY_PROFIT', 5000))
    trading_mode = os.getenv('TRADING_MODE', 'paper').lower()
    
    print(f"💰 Capital: ₹{capital:,.0f}")
    print(f"🛡️ Max Daily Loss: ₹{max_loss:,.0f}")
    print(f"🎯 Max Daily Profit: ₹{max_profit:,.0f}")
    print(f"🧪 Trading Mode: {trading_mode.upper()}")
    print()
    
    # Safety check for live trading
    if trading_mode == 'live':
        print("⚠️  WARNING: You are about to start LIVE trading!")
        print(f"   This will trade with your real ₹{capital:,.0f} capital.")
        print()
        confirm = input("Type 'YES' to confirm live trading: ")
        if confirm != 'YES':
            print("❌ Live trading cancelled")
            return
    
    print(f"🤖 Loading trading bot...")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Load and execute the main trading bot
        trading_bot = load_main_bot()
        
        # Check if the bot has a main function
        if hasattr(trading_bot, 'main'):
            print("✅ Found main() function, executing...")
            trading_bot.main()
        elif hasattr(trading_bot, 'LiveTradingBot'):
            print("✅ Found LiveTradingBot class, initializing...")
            # Try to create the bot with configuration
            config_class = getattr(trading_bot, 'LiveTradingConfig', None)
            if config_class and hasattr(config_class, 'from_env'):
                config = config_class.from_env()
                bot = trading_bot.LiveTradingBot(config)
                bot.run()
            else:
                print("❌ Could not find proper configuration setup")
        else:
            print("❌ Could not find main() function or LiveTradingBot class")
            print("Available attributes:")
            for attr in sorted(dir(trading_bot)):
                if not attr.startswith('_'):
                    print(f"  - {attr}")
                    
    except SyntaxError as e:
        print(f"❌ Syntax Error in trading bot: {e}")
        print(f"   File: {e.filename}")
        print(f"   Line: {e.lineno}")
        print(f"   Error: {e.msg}")
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("   Make sure all required packages are installed:")
        print("   pip install python-dotenv numpy pandas scikit-learn requests")
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"   Error type: {type(e).__name__}")

if __name__ == "__main__":
    main()
