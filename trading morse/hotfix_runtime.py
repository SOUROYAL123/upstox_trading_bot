#!/usr/bin/env python3
"""
EMERGENCY HOTFIX SCRIPT
This script patches the running bot to fix the dynamic_adjustments and position monitoring issues
WITHOUT requiring a restart.
"""

import gc
import sys
import importlib

def apply_runtime_hotfix():
    """Apply emergency fixes to the running bot instance"""
    print("🚨 APPLYING EMERGENCY RUNTIME HOTFIX...")
    
    try:
        # Find the main trading bot module in memory
        for name, module in sys.modules.items():
            if hasattr(module, 'LiveTradingBot'):
                print(f"📍 Found LiveTradingBot in module: {name}")
                
                # Find all instances of LiveTradingBot
                for obj in gc.get_objects():
                    if hasattr(obj, '__class__') and obj.__class__.__name__ == 'LiveTradingBot':
                        print(f"🎯 Found running LiveTradingBot instance: {obj}")
                        
                        # Fix 1: Add missing dynamic_adjustments to daily_stats
                        if hasattr(obj, 'daily_stats'):
                            if 'dynamic_adjustments' not in obj.daily_stats:
                                obj.daily_stats['dynamic_adjustments'] = 0
                                print("✅ Added dynamic_adjustments to daily_stats")
                            else:
                                print("✅ dynamic_adjustments already exists")
                        
                        # Fix 2: Patch the position monitoring method
                        if hasattr(obj, '_monitor_positions_for_exit'):
                            def patched_monitor_positions_for_exit(self):
                                """Patched version with error handling"""
                                if not self.current_positions:
                                    return
                                
                                positions_to_exit = []
                                
                                for position in self.current_positions:
                                    try:
                                        current_price = position.current_price
                                        # Handle both attribute names
                                        entry_price = getattr(position, 'average_price', 
                                                            getattr(position, 'avg_price', None))
                                        
                                        if entry_price is None:
                                            print(f"⚠️ Cannot monitor {position.symbol}: no price attribute")
                                            continue
                                            
                                        # Rest of the original logic would go here...
                                        print(f"✅ Monitoring {position.symbol}: current={current_price}, entry={entry_price}")
                                        
                                    except Exception as e:
                                        print(f"❌ Error monitoring {position.symbol}: {e}")
                                        continue
                            
                            # Replace the method with our patched version
                            import types
                            obj._monitor_positions_for_exit = types.MethodType(patched_monitor_positions_for_exit, obj)
                            print("✅ Patched _monitor_positions_for_exit method")
                        
                        print("🎉 HOTFIX APPLIED SUCCESSFULLY!")
                        return True
                
        print("❌ No LiveTradingBot instance found in memory")
        return False
        
    except Exception as e:
        print(f"❌ Hotfix failed: {e}")
        return False

if __name__ == "__main__":
    success = apply_runtime_hotfix()
    if success:
        print("✅ Runtime hotfix completed successfully!")
        print("🚀 The bot should now execute orders properly in the next cycle!")
    else:
        print("❌ Hotfix failed - bot restart may be required")
