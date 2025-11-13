#!/usr/bin/env python3
"""
🚨 LIVE TRADING LAUNCHER FOR ₹50,000 CAPITAL 🚨
REAL MONEY MODE - EXTREME CAUTION REQUIRED
"""

import os
import sys
import importlib.util
from datetime import datetime
from dotenv import load_dotenv

def show_live_trading_warnings():
    """Display critical warnings for live trading"""
    print("🚨" + "="*70 + "🚨")
    print("   ⚠️  LIVE TRADING MODE - REAL MONEY AT RISK  ⚠️")
    print("🚨" + "="*70 + "🚨")
    print()
    print("🔥 CRITICAL WARNINGS:")
    print("   • This will trade with your REAL ₹50,000 capital")
    print("   • You can LOSE real money - up to ₹2,500 per day")
    print("   • Market conditions can cause unexpected losses")
    print("   • No guarantee of profits - trading involves risk")
    print("   • Ensure stable internet connection")
    print("   • Monitor the bot closely during live trading")
    print()
    print("🛡️ SAFETY MEASURES IN PLACE:")
    print("   • Daily loss limit: ₹2,500 (5% of capital)")
    print("   • Position size limit: ₹8,000 per trade")
    print("   • Stop trading at 3:15 PM automatically")
    print("   • 72% minimum confidence for trades")
    print("   • Maximum 3 consecutive losses before pause")
    print()

def get_user_confirmations():
    """Get multiple confirmations from user"""
    print("📋 LIVE TRADING CHECKLIST:")
    print()
    
    # Check 1: Account balance
    print("1️⃣ Do you have sufficient balance in your Upstox account (₹50,000+)?")
    confirm1 = input("   Type 'YES' to confirm: ").strip()
    if confirm1 != 'YES':
        print("❌ Live trading cancelled - insufficient balance confirmation")
        return False
    
    # Check 2: Market hours
    print("2️⃣ Are you aware this should only be run during market hours (9:15 AM - 3:30 PM)?")
    confirm2 = input("   Type 'YES' to confirm: ").strip()
    if confirm2 != 'YES':
        print("❌ Live trading cancelled - market hours not confirmed")
        return False
    
    # Check 3: Monitoring commitment
    print("3️⃣ Will you actively monitor the bot during the first hour of live trading?")
    confirm3 = input("   Type 'YES' to confirm: ").strip()
    if confirm3 != 'YES':
        print("❌ Live trading cancelled - monitoring commitment required")
        return False
    
    # Check 4: Risk understanding
    print("4️⃣ Do you understand you may lose up to ₹2,500 today (5% of capital)?")
    confirm4 = input("   Type 'YES' to confirm: ").strip()
    if confirm4 != 'YES':
        print("❌ Live trading cancelled - risk not acknowledged")
        return False
    
    # Final confirmation
    print()
    print("🚨 FINAL CONFIRMATION:")
    print("   You are about to start LIVE trading with REAL money.")
    print("   Type exactly: 'START LIVE TRADING WITH ₹50000'")
    final_confirm = input("   Enter here: ").strip()
    if final_confirm != 'START LIVE TRADING WITH ₹50000':
        print("❌ Live trading cancelled - final confirmation failed")
        return False
    
    return True

def switch_to_live_mode():
    """Switch the configuration to live trading mode"""
    try:
        # Read current .env file
        with open('.env', 'r') as f:
            lines = f.readlines()
        
        # Update TRADING_MODE to live
        updated_lines = []
        for line in lines:
            if line.startswith('TRADING_MODE='):
                updated_lines.append('TRADING_MODE=live\n')
                print("✅ Updated TRADING_MODE to 'live'")
            else:
                updated_lines.append(line)
        
        # Write back to .env file
        with open('.env', 'w') as f:
            f.writelines(updated_lines)
            
        return True
    except Exception as e:
        print(f"❌ Error updating configuration: {e}")
        return False

def load_main_bot():
    """Load the main trading bot module"""
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bot_path = os.path.join(parent_dir, 'nse500_live_trading_production.py')
    
    if not os.path.exists(bot_path):
        raise FileNotFoundError(f"Trading bot file not found at: {bot_path}")
    
    spec = importlib.util.spec_from_file_location("trading_bot", bot_path)
    trading_bot = importlib.util.module_from_spec(spec)
    sys.modules["trading_bot"] = trading_bot
    spec.loader.exec_module(trading_bot)
    
    return trading_bot

def main():
    print("🚀" + "="*70 + "🚀")
    print("   LIVE TRADING LAUNCHER FOR ₹50,000 CAPITAL")
    print("🚀" + "="*70 + "🚀")
    print()
    
    # Show warnings
    show_live_trading_warnings()
    
    # Get confirmations
    if not get_user_confirmations():
        print()
        print("💡 SUGGESTION: Practice with paper trading first!")
        print("   Run: py launch_bot.py (for paper trading)")
        return
    
    print()
    print("🔧 Switching to LIVE trading mode...")
    
    # Update configuration
    if not switch_to_live_mode():
        print("❌ Failed to switch to live mode")
        return
    
    print("⚡ Loading LIVE trading bot...")
    print(f"🕒 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Load and execute the main trading bot
        trading_bot = load_main_bot()
        
        if hasattr(trading_bot, 'main'):
            print("✅ Launching LIVE trading bot...")
            print("🚨 REAL MONEY MODE ACTIVE - Monitor closely!")
            print()
            trading_bot.main()
        else:
            print("❌ Could not find main() function in trading bot")
            
    except KeyboardInterrupt:
        print("\n🛑 Live trading stopped by user (Ctrl+C)")
        print("💾 Saving final state and cleaning up...")
    except Exception as e:
        print(f"❌ Error in live trading: {e}")
        print("💾 Emergency shutdown initiated")
    finally:
        # Switch back to paper mode for safety
        print("🔄 Switching back to paper mode for safety...")
        try:
            with open('.env', 'r') as f:
                lines = f.readlines()
            
            updated_lines = []
            for line in lines:
                if line.startswith('TRADING_MODE='):
                    updated_lines.append('TRADING_MODE=paper\n')
                else:
                    updated_lines.append(line)
            
            with open('.env', 'w') as f:
                f.writelines(updated_lines)
            print("✅ Safely switched back to paper mode")
        except:
            print("⚠️ Please manually change TRADING_MODE back to 'paper' in .env file")

if __name__ == "__main__":
    main()
