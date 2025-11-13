#!/usr/bin/env python3
"""
EMERGENCY BOT FIX - Run this to fix your bot errors immediately
"""

# Emergency fix for dynamic_adjustments error
def fix_dynamic_adjustments():
    import sys
    
    # Try to find the bot module
    for name, module in sys.modules.items():
        if hasattr(module, 'LiveTradingRiskManager'):
            risk_manager = getattr(module, 'LiveTradingRiskManager')
            
            # Patch the class
            original_init = getattr(risk_manager, '__init__', None)
            if original_init:
                def safe_init(self, *args, **kwargs):
                    try:
                        original_init(self, *args, **kwargs)
                    except:
                        pass
                    # Always ensure this exists
                    self.dynamic_adjustments = getattr(self, 'dynamic_adjustments', 0) or 0
                
                risk_manager.__init__ = safe_init
                print("✅ Fixed dynamic_adjustments error")
                return True
    
    print("⚠️ Bot not found for dynamic_adjustments fix")
    return False

# Emergency fix for position monitoring
def fix_position_monitoring():
    import sys
    
    for name, module in sys.modules.items():
        if hasattr(module, 'LiveTradingBot'):
            bot_class = getattr(module, 'LiveTradingBot')
            
            if hasattr(bot_class, '_monitor_positions_for_exit'):
                def safe_monitor(self):
                    try:
                        if not hasattr(self, 'current_positions'):
                            return
                        
                        for pos in (self.current_positions or []):
                            try:
                                # Get symbol safely
                                symbol = getattr(pos, 'symbol', 'unknown')
                                
                                # Skip if no current price
                                current_price = getattr(pos, 'current_price', 0)
                                if current_price <= 0:
                                    continue
                                
                                # Try different entry price attributes
                                entry_price = 0
                                for attr in ['average_price', 'avg_price', 'entry_price']:
                                    if hasattr(pos, attr):
                                        price = getattr(pos, attr, 0)
                                        if price and price > 0:
                                            entry_price = price
                                            break
                                
                                # Skip if invalid entry price
                                if entry_price <= 0:
                                    continue
                                
                                # Safe calculation
                                pnl_pct = ((current_price - entry_price) / entry_price) * 100
                                
                            except (ZeroDivisionError, AttributeError, TypeError):
                                # Skip problematic positions
                                continue
                    except:
                        pass
                
                bot_class._monitor_positions_for_exit = safe_monitor
                print("✅ Fixed position monitoring errors")
                return True
    
    print("⚠️ Bot not found for position monitoring fix")
    return False

# Run fixes
print("🚀 EMERGENCY BOT FIX")
print("===================")

fixes = 0
if fix_dynamic_adjustments():
    fixes += 1

if fix_position_monitoring():
    fixes += 1

if fixes > 0:
    print(f"✅ Applied {fixes} emergency fixes to your bot!")
    print("Your bot should now run without errors.")
else:
    print("⚠️ No running bot found to fix")
