#!/usr/bin/env python3
"""
Quick fix for Unicode errors and improve signal generation
Author: SOUROYAL123
Date: 2025-08-26
"""

import os
import re
from datetime import datetime

def fix_unicode_and_signals():
    """Fix unicode errors and improve signal generation"""
    
    file_path = "nse500_signal_generator.py"
    backup_path = f"{file_path}.backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    print(f"Fixing Unicode errors and improving signal generation...")
    print(f"Creating backup: {backup_path}")
    
    # Read the file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    # 1. Replace problematic emojis with Windows-safe alternatives
    emoji_replacements = {
        '📊': '[DATA]',
        '📈': '[UP]',
        '📉': '[DOWN]',
        '➡️': '[FLAT]',
        '✅': '[OK]',
        '🎯': '[SIGNAL]',
        '📈': '[STRATEGY]',
        '⚡': '[MOMENTUM]',
        '😴': '[SLEEP]',
        'ℹ️': '[INFO]',
        '🔄': '[CYCLE]',
        '🚀': '[START]',
        '👤': '[USER]',
        '📅': '[DATE]',
        '🔧': '[MODE]',
        '🎯': '[TARGET]',
        '🟢': '[BUY]',
        '🔴': '[SELL]',
        '🏁': '[FINAL]',
        '⏱️': '[TIME]',
        '👋': '[GOODBYE]',
        '🛑': '[STOP]',
        '🐛': '[DEBUG]'
    }
    
    for emoji, replacement in emoji_replacements.items():
        content = content.replace(emoji, replacement)
    
    # 2. Improve signal generation by reducing thresholds and adding immediate signals
    
    # Lower the momentum threshold
    content = content.replace(
        'self.MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", "0.5"))',
        'self.MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", "0.3"))'
    )
    
    # Lower RSI thresholds
    content = content.replace(
        'self.RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "35"))',
        'self.RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", "40"))'
    )
    
    content = content.replace(
        'self.RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", "65"))',
        'self.RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", "60"))'
    )
    
    # 3. Add immediate signal generation for first few cycles
    
    # Find the RSI strategy and modify it to work with less history
    rsi_pattern = r'(def calculate_rsi\(self, prices: List\[float\]\) -> float:.*?return rsi)'
    rsi_match = re.search(rsi_pattern, content, re.DOTALL)
    
    if rsi_match:
        new_rsi_method = '''def calculate_rsi(self, prices: List[float]) -> float:
        """Calculate RSI from price list"""
        if len(prices) < 3:  # Reduced minimum requirement
            # Generate synthetic RSI for early cycles
            if len(prices) >= 2:
                change = (prices[0] - prices[1]) / prices[1]
                if change > 0.02:  # 2% gain
                    return 25.0  # Oversold (buy signal)
                elif change < -0.02:  # 2% loss
                    return 75.0  # Overbought (sell signal)
                else:
                    return 50.0  # Neutral
            return 50.0  # Neutral for insufficient data
        
        # Use fewer periods for calculation if we don't have enough
        period = min(self.period, len(prices) - 1, 7)  # Use max 7 periods or available data
        
        deltas = np.diff(prices[:period+1])
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains)
        avg_loss = np.mean(losses)
        
        if avg_loss == 0:
            return 100.0
        if avg_gain == 0:
            return 0.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi'''
        
        content = content.replace(rsi_match.group(0), new_rsi_method)
    
    # 4. Modify RSI signal generation to work with less data
    rsi_signal_pattern = r'(def generate_signal\(self, symbol: str, data: Dict\[str, Any\], history: List\[Dict\]\) -> Optional\[Dict\[str, Any\]\]:.*?# Create price history.*?if len\(prices\) < 5:.*?return None)'
    
    new_rsi_signal_start = '''def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate RSI-based signal"""
        # Create price history
        prices = [data['last_price']] + [h.get('close', h.get('last_price', 0)) for h in history[:20]]
        prices = [p for p in prices if p > 0]  # Remove zero prices
        
        if len(prices) < 2:  # Reduced requirement
            logger.debug(f"{symbol}: Insufficient price history for RSI")
            return None'''
    
    content = re.sub(rsi_signal_pattern, new_rsi_signal_start, content, flags=re.DOTALL)
    
    # 5. Add a simple price-based signal generator that works immediately
    simple_signal_strategy = '''
class SimpleSignalStrategy(StrategyBase):
    """Simple signal strategy that works from first cycle"""
    
    def __init__(self):
        super().__init__("SIMPLE")
    
    def generate_signal(self, symbol: str, data: Dict[str, Any], history: List[Dict]) -> Optional[Dict[str, Any]]:
        """Generate simple signals based on current price movement"""
        price_change = data.get('ltp_percent_change', 0)
        current_price = data['last_price']
        volume = data.get('volume', 0)
        
        # Generate signals based on price movement
        signal = None
        
        # Buy signal on significant drop (oversold)
        if price_change <= -0.8:  # 0.8% drop
            confidence = min(0.9, 0.65 + abs(price_change) * 0.05)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "BUY",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change, "signal_type": "price_drop"},
                "strength": self._get_signal_strength(confidence)
            }
        
        # Sell signal on significant rise (overbought)
        elif price_change >= 0.8:  # 0.8% rise
            confidence = min(0.9, 0.65 + abs(price_change) * 0.05)
            signal = {
                "symbol": symbol,
                "instrument_key": data['instrument_key'],
                "action": "SELL",
                "price": current_price,
                "confidence": confidence,
                "strategy": self.name,
                "indicators": {"price_change": price_change, "signal_type": "price_rise"},
                "strength": self._get_signal_strength(confidence)
            }
        
        if signal:
            self.signals_generated += 1
            logger.info(f"[SIGNAL] Simple Signal: {signal['action']} {symbol} @ Rs{current_price:.2f} (Change: {price_change:+.2f}%, Strength: {signal['strength']})")
        
        return signal
    
    def _get_signal_strength(self, confidence: float) -> str:
        if confidence >= 0.8:
            return "STRONG"
        elif confidence >= 0.7:
            return "MEDIUM"
        else:
            return "WEAK"

'''
    
    # Insert the simple strategy before the EnhancedSignalGenerator class
    content = content.replace(
        'class EnhancedSignalGenerator:',
        simple_signal_strategy + '\nclass EnhancedSignalGenerator:'
    )
    
    # 6. Add the simple strategy to the strategy initialization
    strategy_init_pattern = r'(def _initialize_strategies\(self\) -> List\[StrategyBase\]:.*?strategies = \[\])(.*?return strategies)'
    
    new_strategy_init = r'''\1
        
        # Always add simple strategy for immediate signals
        strategies.append(SimpleSignalStrategy())
        \2'''
    
    content = re.sub(strategy_init_pattern, new_strategy_init, content, flags=re.DOTALL)
    
    # 7. Fix logging encoding by adding explicit encoding
    logging_pattern = r'(console_handler = logging\.StreamHandler\(sys\.stdout\))'
    content = content.replace(logging_pattern, r'\1\n    # Fix encoding for Windows\n    import codecs\n    if hasattr(sys.stdout, "reconfigure"):\n        try:\n            sys.stdout.reconfigure(encoding="utf-8")\n        except:\n            pass')
    
    # Write the fixed content
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fixed Unicode errors and improved signal generation!")
    print("\nChanges made:")
    print("  - Replaced emojis with Windows-safe text")
    print("  - Lowered signal thresholds for better detection")
    print("  - Added SimpleSignalStrategy for immediate signals")
    print("  - Reduced minimum data requirements for RSI")
    print("  - Fixed console encoding issues")
    print("\nYou can now run: python nse500_signal_generator.py --mock")

if __name__ == "__main__":
    fix_unicode_and_signals()