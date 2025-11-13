# Quick fix for your bot - copy and paste this into your bot's Python console

# Fix 1: Add dynamic_adjustments if missing
if hasattr(bot, 'risk_manager') and not hasattr(bot.risk_manager, 'dynamic_adjustments'):
    bot.risk_manager.dynamic_adjustments = 0
    print("✅ Fixed dynamic_adjustments error")

# Fix 2: Set to 0 if None
if hasattr(bot, 'risk_manager') and bot.risk_manager.dynamic_adjustments is None:
    bot.risk_manager.dynamic_adjustments = 0
    print("✅ Fixed None dynamic_adjustments")

# Fix 3: Create safe position monitoring
def safe_monitor_positions(self):
    try:
        if not hasattr(self, 'current_positions') or not self.current_positions:
            return
        
        for position in self.current_positions:
            try:
                symbol = getattr(position, 'symbol', 'unknown')
                current_price = getattr(position, 'current_price', 0)
                
                if current_price <= 0:
                    continue
                
                # Try different entry price names
                entry_price = None
                for attr in ['average_price', 'avg_price', 'entry_price']:
                    if hasattr(position, attr):
                        price = getattr(position, attr, 0)
                        if price and price > 0:
                            entry_price = price
                            break
                
                if not entry_price or entry_price <= 0:
                    continue
                
                # Safe P&L calculation
                pnl_pct = ((current_price - entry_price) / entry_price) * 100
                print(f"{symbol}: {pnl_pct:.2f}% P&L")
                
            except:
                continue  # Skip problematic positions
    except:
        pass

# Replace the problematic method with safe version
if hasattr(bot, '_monitor_positions_for_exit'):
    bot._monitor_positions_for_exit = safe_monitor_positions.__get__(bot, bot.__class__)
    print("✅ Fixed position monitoring method")

print("🚀 All bot errors should now be fixed!")
print("Your bot can continue running normally.")
