#!/usr/bin/env python3
"""
UPSTOX ULTIMATE TRADING BOT LAUNCHER
For: SOUROYAL123
Date: 2025-08-24 15:50:29 UTC
"""
import os
import sys
import subprocess

def run_bot():
    # Path to the trading bot script
    bot_script = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "upstox_ultimate enterprise_hybrid_trading_bot.py"
    )
    
    # Get command line arguments
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # Run the bot
    print("\n" + "="*60)
    print("LAUNCHING UPSTOX ULTIMATE TRADING BOT")
    print("="*60)
    print("Time: 2025-08-24 15:50:29 UTC")
    print("User: SOUROYAL123")
    print("Command: " + (" ".join(args) if args else "Default Mode"))
    print("="*60 + "\n")
    
    cmd = [sys.executable, bot_script] + args
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(run_bot())
