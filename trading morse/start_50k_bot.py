#!/usr/bin/env python3
"""
PERSONALIZED TRADING BOT LAUNCHER FOR ₹50,000 CAPITAL
Customized setup and safety checks for your specific account size
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv

def print_welcome():
    """Display personalized welcome message"""
    print("🚀" + "="*60 + "🚀")
    print("   PERSONALIZED TRADING BOT FOR ₹50,000 CAPITAL")
    print("🚀" + "="*60 + "🚀")
    print()
    print("💰 Your Capital: ₹50,000")
    print("🎯 Daily Target: ₹1,000 - ₹5,000 (2% - 10%)")
    print("🛡️ Max Daily Loss: ₹2,500 (5%)")
    print("📊 Max Position Size: ₹8,000 (16%)")
    print("🔢 Max Positions: 6")
    print("⏰ Risk Per Trade: ₹1,000 (2%)")
    print()

def validate_50k_setup():
    """Validate configuration for ₹50K account"""
    load_dotenv()
    
    issues = []
    warnings = []
    
    # Check capital amount
    capital = float(os.getenv('CAPITAL_AMOUNT', 0))
    if capital != 50000:
        issues.append(f"Capital amount is ₹{capital:,.0f}, should be ₹50,000")
    
    # Check daily loss limit
    max_loss = float(os.getenv('MAX_DAILY_LOSS', 0))
    if max_loss > 2500:
        warnings.append(f"Daily loss limit is ₹{max_loss:,.0f} (recommend ₹2,500 max)")
    
    # Check position size
    max_position = float(os.getenv('MAX_POSITION_SIZE', 0))
    if max_position > 8000:
        warnings.append(f"Position size is ₹{max_position:,.0f} (recommend ₹8,000 max)")
    
    # Check number of positions
    max_positions = int(os.getenv('MAX_POSITIONS', 0))
    if max_positions > 8:
        warnings.append(f"Max positions is {max_positions} (recommend 6-8 max)")
    
    # Check risk per trade
    risk_per_trade = float(os.getenv('RISK_PER_TRADE', 0))
    if risk_per_trade > 0.025:
        warnings.append(f"Risk per trade is {risk_per_trade*100:.1f}% (recommend 2% max)")
    
    # Check API credentials
    api_key = os.getenv('UPSTOX_API_KEY', '')
    access_token = os.getenv('UPSTOX_ACCESS_TOKEN', '')
    
    if not api_key:
        issues.append("UPSTOX_API_KEY not configured")
    
    if access_token == "your_upstox_access_token_here":
        issues.append("UPSTOX_ACCESS_TOKEN not configured (still template value)")
    
    return issues, warnings

def show_50k_strategy():
    """Display recommended strategy for ₹50K account"""
    print("📈 RECOMMENDED STRATEGY FOR ₹50,000 ACCOUNT:")
    print("-" * 50)
    print()
    print("🎯 POSITION SIZING:")
    print("   Small positions: ₹3,000 - ₹5,000 (6% - 10% of capital)")
    print("   Medium positions: ₹5,000 - ₹7,000 (10% - 14% of capital)")
    print("   Large positions: ₹7,000 - ₹8,000 (14% - 16% of capital)")
    print()
    print("🛡️ RISK MANAGEMENT:")
    print("   • Never risk more than ₹1,000 per trade")
    print("   • Stop trading after ₹2,500 daily loss")
    print("   • Take profits at ₹5,000 daily gain")
    print("   • Maximum 6 positions at once")
    print()
    print("📊 DAILY TARGETS:")
    print("   Conservative day: ₹500 - ₹1,000 (1-2%)")
    print("   Good day: ₹1,500 - ₹2,500 (3-5%)")
    print("   Excellent day: ₹3,000 - ₹5,000 (6-10%)")
    print()
    print("🎲 MONTHLY GOALS:")
    print("   Conservative: ₹15,000 profit (30% return)")
    print("   Ambitious: ₹25,000 profit (50% return)")
    print()

def main():
    """Main launcher function"""
    print_welcome()
    
    # Validate setup
    print("🔍 Validating your ₹50K setup...")
    issues, warnings = validate_50k_setup()
    
    if issues:
        print("❌ SETUP ISSUES FOUND:")
        for issue in issues:
            print(f"   • {issue}")
        print("\n⚠️ Please fix these issues before starting!")
        return
    
    if warnings:
        print("⚠️ RECOMMENDATIONS:")
        for warning in warnings:
            print(f"   • {warning}")
        print()
    
    print("✅ Configuration validated for ₹50,000 account!")
    print()
    
    # Show strategy
    show_50k_strategy()
    
    # Final safety check for live trading
    trading_mode = os.getenv('TRADING_MODE', 'paper')
    
    if trading_mode.lower() == 'live':
        print("🚨" + "="*50 + "🚨")
        print("   ⚠️  LIVE TRADING MODE DETECTED ⚠️")
        print("🚨" + "="*50 + "🚨")
        print()
        print("You are about to trade with REAL MONEY!")
        print("Capital at risk: ₹50,000")
        print("Maximum daily loss: ₹2,500")
        print()
        
        # Get explicit confirmation
        confirm1 = input("Type 'I UNDERSTAND THE RISKS' to continue: ")
        if confirm1 != "I UNDERSTAND THE RISKS":
            print("❌ Live trading cancelled for safety")
            return
        
        confirm2 = input("Type 'START LIVE TRADING' to begin: ")
        if confirm2 != "START LIVE TRADING":
            print("❌ Live trading cancelled for safety")
            return
        
        print("🚨 Starting LIVE trading with ₹50,000...")
    else:
        print(f"🧪 Starting {trading_mode.upper()} trading mode...")
    
    print()
    print("🤖 Launching your personalized trading bot...")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Launch the main trading bot
    try:
        # Import and run the main bot with proper error handling
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, parent_dir)
        
        from nse500_live_trading_production import LiveTradingBot, LiveTradingConfig
        
        # Create the trading configuration for ₹50K account
        config = LiveTradingConfig.from_env()
        
        # Initialize and start the bot
        bot = LiveTradingBot(config)
        bot.start()  # Changed from bot.run() to bot.start()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure nse500_live_trading_production.py is in the parent directory")
        print("   Current search paths:")
        for path in sys.path:
            print(f"     {path}")
    except Exception as e:
        print(f"❌ Error launching trading bot: {e}")

if __name__ == "__main__":
    main()
