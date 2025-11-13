#!/usr/bin/env python3
"""
Bot Restart Script with Optimized Settings
Applies new confidence and risk settings for more active trading
"""

import os
import subprocess
import time
import psutil
from datetime import datetime

def check_and_stop_existing_bot():
    """Check for running bot processes and stop them"""
    print("🔍 Checking for running bot processes...")
    
    stopped_any = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if any(bot_file in cmdline for bot_file in ['start_50k_bot.py', 'launch_live_bot.py']):
                print(f"🛑 Stopping existing bot: PID {proc.info['pid']}")
                proc.terminate()
                stopped_any = True
                
                # Wait for graceful shutdown
                try:
                    proc.wait(timeout=10)
                    print(f"✅ Bot stopped gracefully")
                except psutil.TimeoutExpired:
                    print(f"⚠️  Force killing bot...")
                    proc.kill()
                    
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if not stopped_any:
        print("✅ No running bot processes found")
    
    return stopped_any

def verify_new_settings():
    """Verify the new configuration settings"""
    print("\n📊 VERIFYING NEW SETTINGS:")
    print("-" * 40)
    
    from dotenv import load_dotenv
    load_dotenv()
    
    settings = {
        'MIN_CONFIDENCE': os.getenv('MIN_CONFIDENCE', 'not found'),
        'RISK_PER_TRADE': os.getenv('RISK_PER_TRADE', 'not found'),
        'TRADING_MODE': os.getenv('TRADING_MODE', 'not found'),
        'CAPITAL_AMOUNT': os.getenv('CAPITAL_AMOUNT', 'not found')
    }
    
    for key, value in settings.items():
        print(f"✅ {key}: {value}")
    
    # Check if settings are optimal
    min_conf = float(settings['MIN_CONFIDENCE'])
    risk_per_trade = float(settings['RISK_PER_TRADE'])
    
    print()
    if min_conf <= 0.65:
        print("🎯 MIN_CONFIDENCE: Optimal for active trading")
    else:
        print("⚠️  MIN_CONFIDENCE: Still conservative, but better")
        
    if risk_per_trade >= 0.025:
        print("🎯 RISK_PER_TRADE: Good balance of risk and opportunity")
    else:
        print("ℹ️  RISK_PER_TRADE: Conservative approach")

def restart_bot():
    """Restart the trading bot with new settings"""
    print("\n🚀 STARTING BOT WITH NEW SETTINGS:")
    print("-" * 40)
    
    # First, stop any existing bots
    stopped = check_and_stop_existing_bot()
    
    if stopped:
        print("⏳ Waiting 3 seconds for cleanup...")
        time.sleep(3)
    
    # Verify settings
    verify_new_settings()
    
    print("\n🔄 RESTART OPTIONS:")
    print("-" * 40)
    print("1. 🚀 Auto-restart bot now")
    print("2. 📋 Show restart command only")
    print("3. 🔍 Run diagnostic first")
    
    choice = input("\nChoose option (1-3): ").strip()
    
    if choice == "1":
        print("\n🚀 Starting bot...")
        print("Command: py start_50k_bot.py")
        print("\n" + "="*50)
        print("🔥 BOT WILL START IN NEW TERMINAL")
        print("🔥 Watch for trading signals with lower confidence!")
        print("="*50)
        
        # Start in a new process
        subprocess.Popen(['py', 'start_50k_bot.py'], 
                        cwd=os.getcwd(),
                        creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
        
        print("✅ Bot started in new terminal window!")
        
    elif choice == "2":
        print("\n📋 MANUAL RESTART COMMAND:")
        print("py start_50k_bot.py")
        
    elif choice == "3":
        print("\n🔍 Running diagnostic...")
        os.system("py signal_diagnostic.py")
        
    else:
        print("❌ Invalid option")

def main():
    print("🔧" + "="*60 + "🔧")
    print("   BOT RESTART SCRIPT - OPTIMIZED FOR TRADING")
    print("🔧" + "="*60 + "🔧")
    print()
    print(f"🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("📈 CHANGES APPLIED:")
    print("   • MIN_CONFIDENCE: 0.72 → 0.65 (more opportunities)")
    print("   • RISK_PER_TRADE: 0.02 → 0.025 (balanced risk)")
    print()
    
    restart_bot()

if __name__ == "__main__":
    main()
