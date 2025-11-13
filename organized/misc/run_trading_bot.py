#!/usr/bin/env python3
"""
UPSTOX ULTIMATE TRADING BOT LAUNCHER
For: SOUROYAL123
Date: 2025-08-24 15:42:10 UTC
"""

import os
import sys
import subprocess

# Add the current directory to Python path
root_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root_dir)

def run_bot():
    # Main bot script
    bot_script = os.path.join(root_dir, "upstox_ultimate enterprise_hybrid_trading_bot.py")
    
    # Get command line arguments
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # Run the bot with proper Python path
    cmd = [sys.executable, bot_script] + args
    
    print("="*60)
    print("LAUNCHING UPSTOX ULTIMATE TRADING BOT")
    print("="*60)
    print(f"Script: {bot_script}")
    print(f"Args: {' '.join(args) if args else 'None'}")
    print(f"Python Path: Configured for organized directories")
    print("="*60)
    
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(run_bot())
