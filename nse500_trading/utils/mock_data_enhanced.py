#!/usr/bin/env python3
"""
Enhanced Mock Data Generator for NSE500 Signal Generator
Author: SOUROYAL123
Date: 2025-08-26
"""

import random
import hashlib
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List

class MarketSimulator:
    """Advanced market data simulator with trends and patterns"""
    
    def __init__(self):
        self.trends = {}  # Store trend data for each symbol
        self.session_data = {}  # Store session-specific data
    
    def get_enhanced_mock_data(self, symbol: str, price_history: Dict) -> Dict[str, Any]:
        """Generate enhanced mock market data with realistic patterns"""
        
        # Extract symbol name
        symbol_name = symbol.split('|')[-1] if '|' in symbol else symbol
        
        # Initialize or get existing trend
        if symbol_name not in self.trends:
            self.trends[symbol_name] = self._initialize_trend(symbol_name)
        
        trend_data = self.trends[symbol_name]
        
        # Get base price and volatility
        base_price = trend_data['base_price']
        volatility = trend_data['volatility']
        trend_direction = trend_data['trend_direction']
        
        # Time-based factors
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        # Market hours volatility adjustment
        market_multiplier = self._get_market_hours_multiplier(hour, minute)
        
        # Trend evolution (trends change slowly over time)
        trend_evolution = self._evolve_trend(symbol_name, trend_data)
        
        # Price calculation with multiple factors
        base_variation = random.gauss(0, volatility * market_multiplier)
        trend_factor = trend_direction * 0.001  # Small trend push
        momentum_factor = self._calculate_momentum_factor(symbol_name, price_history)
        
        total_variation = base_variation + trend_factor + momentum_factor + trend_evolution
        current_price = base_price * (1 + total_variation)
        
        # Ensure price doesn't go negative or too extreme
        current_price = max(current_price, base_price * 0.7)
        current_price = min(current_price, base_price * 1.3)
        
        # OHLC calculation with realistic relationships
        day_range = base_price * volatility * 2
        open_price = base_price + random.uniform(-day_range/3, day_range/3)
        
        # High/Low based on current price and some randomness
        high = max(current_price, open_price) * (1 + random.uniform(0, volatility))
        low = min(current_price, open_price) * (1 - random.uniform(0, volatility))
        
        # Volume patterns
        volume = self._generate_realistic_volume(symbol_name, volatility, abs(total_variation), hour)
        
        # Update base price gradually (price discovery)
        self.trends[symbol_name]['base_price'] = base_price * (1 + total_variation * 0.1)
        
        # Calculate percentage change
        ltp_percent_change = (current_price - base_price) / base_price * 100
        
        return {
            'instrument_key': symbol,
            'symbol': symbol_name,
            'last_price': round(current_price, 2),
            'volume': int(volume),
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(base_price, 2),
            'ltp_percent_change': round(ltp_percent_change, 2),
            'timestamp': now.isoformat(),
            'volatility': trend_data['volatility_category'],
            'sector': trend_data['sector'],
            'trend': 'bullish' if trend_direction > 0 else 'bearish' if trend_direction < 0 else 'sideways'
        }
    
    def _initialize_trend(self, symbol: str) -> Dict:
        """Initialize trend data for a symbol"""
        # Predefined data for known symbols
        known_symbols = {
            "RELIANCE": {"base": 2580, "vol": "medium", "sector": "Energy"},
            "TCS": {"base": 3480, "vol": "low", "sector": "IT"},
            "HDFCBANK": {"base": 1690, "vol": "medium", "sector": "Banking"},
            "INFY": {"base": 1440, "vol": "low", "sector": "IT"},
            "ICICIBANK": {"base": 990, "vol": "high", "sector": "Banking"},
            "BHARTIARTL": {"base": 905, "vol": "high", "sector": "Telecom"},
            "ITC": {"base": 450, "vol": "low", "sector": "FMCG"},
            "SBIN": {"base": 655, "vol": "high", "sector": "Banking"},
            "ADANIPORTS": {"base": 780, "vol": "high", "sector": "Infrastructure"},
            "ASIANPAINT": {"base": 3200, "vol": "medium", "sector": "Paints"}
        }
        
        if symbol in known_symbols:
            data = known_symbols[symbol]
            base_price = data["base"] + random.uniform(-50, 50)  # Small random offset
            vol_category = data["vol"]
            sector = data["sector"]
        else:
            # Generate for unknown symbols
            hash_val = int(hashlib.md5(symbol.encode()).hexdigest(), 16) % 10000
            base_price = 500 + (hash_val % 2000)
            vol_category = random.choice(["low", "medium", "high"])
            sector = random.choice(["IT", "Banking", "Energy", "FMCG", "Auto", "Pharma"])
        
        # Volatility mapping
        vol_map = {"low": 0.008, "medium": 0.015, "high": 0.025}
        volatility = vol_map[vol_category]
        
        # Random initial trend
        trend_direction = random.choice([-1, 0, 1])  # bearish, sideways, bullish
        
        return {
            'base_price': base_price,
            'volatility': volatility,
            'volatility_category': vol_category,
            'trend_direction': trend_direction,
            'trend_strength': random.uniform(0.1, 0.8),
            'trend_duration': random.randint(5, 20),  # How many cycles this trend lasts
            'trend_age': 0,
            'sector': sector
        }
    
    def _get_market_hours_multiplier(self, hour: int, minute: int) -> float:
        """Get volatility multiplier based on time of day"""
        time_decimal = hour + minute / 60
        
        # Indian market hours: 9:15 AM to 3:30 PM
        if 9.25 <= time_decimal <= 15.5:
            # Higher volatility at market open and close
            if time_decimal <= 10.0 or time_decimal >= 15.0:
                return 1.5  # High volatility at open/close
            elif 12.0 <= time_decimal <= 13.0:
                return 0.7  # Lower volatility during lunch
            else:
                return 1.0  # Normal volatility during regular trading
        else:
            return 0.3  # Very low volatility outside market hours
    
    def _evolve_trend(self, symbol: str, trend_data: Dict) -> float:
        """Evolve trend over time"""
        trend_data['trend_age'] += 1
        
        # Check if trend should reverse
        if trend_data['trend_age'] >= trend_data['trend_duration']:
            # Trend reversal
            trend_data['trend_direction'] *= -1
            trend_data['trend_age'] = 0
            trend_data['trend_duration'] = random.randint(5, 20)
            trend_data['trend_strength'] = random.uniform(0.1, 0.8)
            
            return random.uniform(-0.01, 0.01)  # Reversal spike
        
        # Gradual trend evolution
        evolution = trend_data['trend_direction'] * trend_data['trend_strength'] * 0.0005
        return evolution
    
    def _calculate_momentum_factor(self, symbol: str, price_history: Dict) -> float:
        """Calculate momentum based on price history"""
        history = price_history.get(symbol, [])
        if len(history) < 3:
            return 0
        
        # Get recent price changes
        recent_prices = [h.get('last_price', 0) for h in history[:5] if h.get('last_price', 0) > 0]
        if len(recent_prices) < 2:
            return 0
        
        # Calculate momentum
        changes = [(recent_prices[i] - recent_prices[i+1]) / recent_prices[i+1] 
                  for i in range(len(recent_prices)-1)]
        avg_change = np.mean(changes)
        
        # Momentum continuation with some randomness
        momentum = avg_change * 0.3 * random.uniform(0.5, 1.5)
        return momentum
    
    def _generate_realistic_volume(self, symbol: str, volatility: float, price_movement: float, hour: int) -> float:
        """Generate realistic volume based on various factors"""
        # Base volume by symbol type
        base_volumes = {
            "RELIANCE": 2000000, "TCS": 1500000, "HDFCBANK": 3000000,
            "INFY": 2500000, "ICICIBANK": 4000000, "BHARTIARTL": 3500000,
            "ITC": 1800000, "SBIN": 5000000, "ADANIPORTS": 2200000,
            "ASIANPAINT": 800000
        }
        
        base_volume = base_volumes.get(symbol, random.randint(500000, 2000000))
        
        # Time-based volume adjustments
        if 9 <= hour <= 10:
            time_multiplier = 2.5  # High volume at market open
        elif 14 <= hour <= 15:
            time_multiplier = 1.8  # Higher volume at market close
        elif 12 <= hour <= 13:
            time_multiplier = 0.6  # Lower volume during lunch
        else:
            time_multiplier = 1.0
        
        # Volatility-based volume (higher price movements = higher volume)
        volatility_multiplier = 1 + (price_movement * 10)  # Scale up volatility impact
        
        # Random factor
        random_factor = random.uniform(0.7, 1.4)
        
        # Final volume calculation
        final_volume = base_volume * time_multiplier * volatility_multiplier * random_factor
        
        return max(final_volume, 50000)  # Minimum volume

# Global simulator instance
_market_simulator = MarketSimulator()

def get_enhanced_mock_data(instrument_key: str, price_history: Dict) -> Dict[str, Any]:
    """Main function to get enhanced mock data"""
    return _market_simulator.get_enhanced_mock_data(instrument_key, price_history)

# Test function
if __name__ == "__main__":
    print("Enhanced Mock Data Generator Test")
    print("=" * 60)
    
    test_symbols = [
        "NSE_EQ|INE002A01018",  # RELIANCE
        "NSE_EQ|INE467B01029",  # TCS
        "NSE_EQ|INE040A01034",  # HDFCBANK
        "NSE_EQ|INE090A01021",  # ICICIBANK
    ]
    
    # Simulate some price history
    mock_history = {}
    
    for cycle in range(3):
        print(f"\nCycle {cycle + 1}:")
        print("-" * 40)
        
        for symbol in test_symbols:
            data = get_enhanced_mock_data(symbol, mock_history)
            symbol_name = data['symbol']
            price = data['last_price']
            change = data['ltp_percent_change']
            volume = data['volume']
            trend = data['trend']
            
            # Store in history for next cycle
            if symbol_name not in mock_history:
                mock_history[symbol_name] = []
            mock_history[symbol_name].append(data)
            
            change_icon = "📈" if change > 0 else "📉" if change < 0 else "➡️"
            trend_icon = "🟢" if trend == "bullish" else "🔴" if trend == "bearish" else "🟡"
            
            print(f"{symbol_name:12} | ₹{price:8.2f} | {change_icon} {change:+6.2f}% | {trend_icon} {trend:8} | Vol: {volume:,}")
        
        if cycle < 2:  # Don't sleep on last cycle
            import time
            time.sleep(2)  # Wait 2 seconds between cycles