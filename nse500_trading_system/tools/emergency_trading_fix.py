#!/usr/bin/env python3
"""
Emergency Trading Bot Fix - Prevent Cascade Losses
Author: SOUROYAL123
Date: 2025-08-26 07:00:25 UTC
"""

import re
from datetime import datetime

def apply_emergency_fixes():
    """Apply emergency fixes to prevent further losses"""
    
    print("🚨 EMERGENCY TRADING BOT FIXES")
    print(f"👤 User: SOUROYAL123") 
    print(f"🕐 UTC Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Read current bot
    with open('nse500_signal_generator.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create emergency backup
    emergency_backup = f"nse500_emergency_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
    with open(emergency_backup, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Emergency backup: {emergency_backup}")
    
    # EMERGENCY FIX 1: Increase confidence threshold dramatically
    content = content.replace(
        'self.min_confidence = 0.78  # Minimum 78% confidence to trade (optimized)',
        'self.min_confidence = 0.85  # Minimum 85% confidence (emergency fix)'
    )
    
    # EMERGENCY FIX 2: Reduce maximum positions further
    content = content.replace(
        'self.max_positions = 5  # Maximum 5 concurrent positions (optimized)',
        'self.max_positions = 3  # Maximum 3 positions (emergency risk control)'
    )
    
    # EMERGENCY FIX 3: Wider stop loss to prevent whipsaws
    content = content.replace(
        'self.stop_loss_percent = 0.06  # 6% stop loss (tighter risk control)',
        'self.stop_loss_percent = 0.10  # 10% stop loss (emergency - prevent whipsaws)'
    )
    
    # EMERGENCY FIX 4: Much higher signal thresholds
    content = content.replace(
        'if price_change <= -1.2:  # 1.2% drop (more conservative)',
        'if price_change <= -2.0:  # 2.0% drop (emergency threshold)'
    )
    
    content = content.replace(
        'elif price_change >= 1.2:  # 1.2% rise (more conservative)',
        'elif price_change >= 2.0:  # 2.0% rise (emergency threshold)'
    )
    
    # EMERGENCY FIX 5: Much more conservative confidence calculation
    content = content.replace(
        'confidence = min(0.92, 0.72 + abs(price_change) * 0.06)  # More conservative confidence',
        'confidence = min(0.88, 0.78 + abs(price_change) * 0.03)  # Emergency conservative confidence'
    )
    
    # EMERGENCY FIX 6: Reduce position size to preserve capital
    content = content.replace(
        'self.max_position_size = 0.18  # Max 18% of capital per position (optimized)',
        'self.max_position_size = 0.12  # Max 12% per position (emergency capital preservation)'
    )
    
    # EMERGENCY FIX 7: Longer cooldown periods
    content = content.replace(
        'self.cooldown_minutes = 5  # 5-minute cooldown between trades on same symbol',
        'self.cooldown_minutes = 15  # 15-minute cooldown (emergency - prevent rapid losses)'
    )
    
    # EMERGENCY FIX 8: Much longer cycle intervals
    content = content.replace(
        'self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "90"))  # 90 seconds (optimized)',
        'self.CYCLE_INTERVAL_SEC = int(os.getenv("CYCLE_INTERVAL_SEC", "180"))  # 3 minutes (emergency)'
    )
    
    # EMERGENCY FIX 9: Lower portfolio protection threshold
    content = content.replace(
        'if summary[\'return_percent\'] <= -25.0:',
        'if summary[\'return_percent\'] <= -15.0:  # Emergency stop at -15% instead of -25%'
    )
    
    # EMERGENCY FIX 10: Add Daily Loss Limit
    daily_loss_limit = '''
        
        # Emergency: Daily loss limit
        if summary['return_percent'] <= -12.0 and self.total_trades >= 10:
            logger.error(f"[EMERGENCY] Daily loss limit reached: {summary['return_percent']:.1f}%")
            return True
        '''
    
    content = content.replace(
        'return False',
        daily_loss_limit + '\n        return False'
    )
    
    # EMERGENCY FIX 11: Add Consecutive Loss Protection
    consecutive_loss_protection = '''
        
        # Emergency: Stop after 3 consecutive losses
        recent_trades = self.trade_history[-5:] if len(self.trade_history) >= 5 else self.trade_history
        consecutive_losses = 0
        
        for trade in reversed(recent_trades):
            if trade.get('pnl', 0) < 0:
                consecutive_losses += 1
            else:
                break
        
        if consecutive_losses >= 3:
            logger.error(f"[EMERGENCY] {consecutive_losses} consecutive losses - stopping trading")
            return True
        '''
    
    content = content.replace(
        'return False',
        consecutive_loss_protection + '\n        return False'
    )
    
    # EMERGENCY FIX 12: Disable RSI and MOMENTUM strategies temporarily
    content = content.replace(
        'if "RSI" in settings.ACTIVE_STRATEGIES:\n            strategies.append(WorkingRSIStrategy())\n        if "MOMENTUM" in settings.ACTIVE_STRATEGIES:\n            strategies.append(MomentumStrategy())',
        '# Temporarily disabled RSI and MOMENTUM due to losses\n        # if "RSI" in settings.ACTIVE_STRATEGIES:\n        #     strategies.append(WorkingRSIStrategy())\n        # if "MOMENTUM" in settings.ACTIVE_STRATEGIES:\n        #     strategies.append(MomentumStrategy())'
    )
    
    # Write emergency fixes
    with open('nse500_signal_generator.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("🚨 EMERGENCY FIXES APPLIED:")
    print("  🛡️  Confidence threshold: 78% → 85%")
    print("  🛡️  Max positions: 5 → 3")  
    print("  🛡️  Stop loss: 6% → 10% (prevent whipsaws)")
    print("  🛡️  Signal threshold: 1.2% → 2.0%")
    print("  🛡️  Position size: 18% → 12%")
    print("  🛡️  Cooldown: 5min → 15min")
    print("  🛡️  Cycle interval: 90s → 180s")
    print("  🛡️  Emergency stop: -25% → -15%")
    print("  🛡️  Daily loss limit at -12%")
    print("  🛡️  Stop after 3 consecutive losses")
    print("  🛡️  Disabled RSI/MOMENTUM (SIMPLE only)")
    
    print(f"\n🎯 EXPECTED RESULTS:")
    print("  • Much fewer trades (1-3 per session)")
    print("  • Only highest confidence signals (85%+)")
    print("  • Better risk management")
    print("  • Capital preservation focus")
    print("  • Protection against cascade losses")
    
    print(f"\n⚠️  RECOMMENDATION:")
    print("  • Let current positions hit stop losses if needed")
    print("  • Monitor for 2-3 cycles before making more changes")
    print("  • Focus on capital preservation over profits")

def create_position_monitor():
    """Create a script to monitor current positions"""
    
    monitor_script = '''#!/usr/bin/env python3
"""
Position Monitor - Track Current Positions Risk
Author: SOUROYAL123
"""

import json
import glob
from datetime import datetime

def monitor_positions():
    """Monitor current position risks"""
    
    # Find latest report
    reports = glob.glob("paper_trading_report_*.json")
    if not reports:
        print("No reports found")
        return
    
    latest = max(reports, key=lambda x: x.split('_')[-1])
    
    with open(latest, 'r') as f:
        report = json.load(f)
    
    positions = report['active_positions']
    summary = report['summary']
    
    print("🔍 CURRENT POSITION RISK ANALYSIS")
    print("=" * 60)
    
    total_at_risk = 0
    
    for symbol, pos in positions.items():
        current_value = pos['invested']
        stop_loss_price = pos['stop_loss_price']
        buy_price = pos['avg_price']
        quantity = pos['quantity']
        
        # Calculate potential loss at stop
        loss_at_stop = quantity * (buy_price - stop_loss_price)
        loss_percent = (loss_at_stop / current_value) * 100
        
        total_at_risk += loss_at_stop
        
        print(f"{symbol:12} | Rs{current_value:>8,.0f} invested | "
              f"Stop: Rs{stop_loss_price:>7.2f} | "
              f"Risk: Rs{loss_at_stop:>6,.0f} ({loss_percent:.1f}%)")
    
    print("-" * 60)
    print(f"{'TOTAL RISK':12} | Rs{total_at_risk:>8,.0f} | "
          f"Portfolio Risk: {(total_at_risk/summary['total_portfolio_value'])*100:.1f}%")
    
    if total_at_risk > 15000:
        print("⚠️  HIGH RISK: Consider reducing positions")
    elif total_at_risk > 8000:
        print("⚠️  MEDIUM RISK: Monitor closely") 
    else:
        print("✅ LOW RISK: Positions manageable")

if __name__ == "__main__":
    monitor_positions()
'''
    
    with open('position_monitor.py', 'w') as f:
        f.write(monitor_script)
    
    print("✅ Created position_monitor.py")

if __name__ == "__main__":
    apply_emergency_fixes()
    create_position_monitor()
    
    print(f"\n🚨 IMMEDIATE ACTIONS:")
    print("1. python nse500_signal_generator.py --mock  # Run with emergency fixes")
    print("2. python position_monitor.py                # Check position risks") 
    print("3. python portfolio_viewer.py                # Monitor recovery")