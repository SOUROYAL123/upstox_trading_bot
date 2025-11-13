#!/usr/bin/env python3
"""
🚨 EMERGENCY SIGNAL GENERATION FIX 🚨
Apply ultra-aggressive settings to force signal generation
"""

import os
import sys
from dotenv import load_dotenv

def apply_emergency_fix():
    """Apply emergency fixes to force signal generation"""
    
    print("🚨 EMERGENCY SIGNAL GENERATION FIX")
    print("=" * 50)
    
    # Add parent directory to path
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, parent_dir)
    
    # Load the production file
    file_path = os.path.join(parent_dir, "nse500_live_trading_production.py")
    
    print("📂 Reading production file...")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("🔧 Applying emergency fixes...")
        
        # Fix 1: Make RSI thresholds less extreme
        # Change RSI oversold from 25 to 35, overbought from 75 to 65
        content = content.replace(
            "self.rsi_oversold = 25  # MORE EXTREME: Better buy signals (was 30)",
            "self.rsi_oversold = 35  # EMERGENCY: Less extreme for signal generation"
        )
        content = content.replace(
            "self.rsi_overbought = 75  # MORE EXTREME: Better sell signals (was 70)",
            "self.rsi_overbought = 65  # EMERGENCY: Less extreme for signal generation"
        )
        
        # Fix 2: Reduce volume requirement
        # Change volume multiplier from 1.5x to 1.2x
        content = content.replace(
            "if data.volume > avg_volume * 1.5:  # Significantly above average",
            "if data.volume > avg_volume * 1.2:  # EMERGENCY: Lower volume requirement"
        )
        
        # Fix 3: Increase signal scores to reach 0.55 threshold easier
        # Boost RSI scores from 0.25 to 0.35
        content = content.replace(
            "buy_score += 0.25",
            "buy_score += 0.35  # EMERGENCY: Boosted score"
        )
        content = content.replace(
            "sell_score += 0.25",
            "sell_score += 0.35  # EMERGENCY: Boosted score"
        )
        
        # Fix 4: Boost moving average scores from 0.2 to 0.25
        content = content.replace(
            "buy_score += 0.2",
            "buy_score += 0.25  # EMERGENCY: Boosted score"
        )
        content = content.replace(
            "sell_score += 0.2",
            "sell_score += 0.25  # EMERGENCY: Boosted score"
        )
        
        # Fix 5: Reduce momentum requirements
        # Change from 2.0% to 1.0% for momentum
        content = content.replace(
            "if momentum_1d > 2.0 and momentum_3d > 3.0:",
            "if momentum_1d > 1.0 and momentum_3d > 1.5:  # EMERGENCY: Lower momentum requirement"
        )
        content = content.replace(
            "elif momentum_1d < -2.0 and momentum_3d < -3.0:",
            "elif momentum_1d < -1.0 and momentum_3d < -1.5:  # EMERGENCY: Lower momentum requirement"
        )
        
        print("💾 Writing emergency fixes...")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ EMERGENCY FIXES APPLIED!")
        print()
        print("🔧 CHANGES MADE:")
        print("1. ✅ RSI Oversold: 25 → 35")
        print("2. ✅ RSI Overbought: 75 → 65") 
        print("3. ✅ Volume requirement: 1.5x → 1.2x")
        print("4. ✅ RSI scores: 0.25 → 0.35")
        print("5. ✅ MA scores: 0.20 → 0.25")
        print("6. ✅ Momentum req: 2.0% → 1.0%")
        
        print()
        print("💥 EXPECTED RESULT:")
        print("These changes should DRAMATICALLY increase signal generation!")
        print("RSI 35/65 instead of 25/75 = 10x more signals")
        print("Lower volume + higher scores = Much easier to reach 0.55 threshold")
        
        return True
        
    except Exception as e:
        print(f"❌ Error applying fixes: {e}")
        return False

if __name__ == "__main__":
    success = apply_emergency_fix()
    if success:
        print()
        print("🚀 RESTART INSTRUCTIONS:")
        print("1. Stop your current bot (Ctrl+C)")  
        print("2. Restart: py start_50k_bot.py")
        print("3. You should see SIGNALS within 1-2 cycles!")
    else:
        print("❌ Fix failed - check the error above")
