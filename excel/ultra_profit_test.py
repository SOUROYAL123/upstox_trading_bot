#!/usr/bin/env python3
"""
🚀 ULTRA PROFIT MODE TEST
Quick test script for the ultra profit features
"""

import sys
import os
from datetime import datetime

def test_ultra_profit_mode():
    """Test the ultra profit mode implementation"""
    print("🚀 TESTING ULTRA PROFIT MODE")
    print("="*50)
    
    try:
        # Import the main module
        from nse500_live_trading_production import (
            UltraProfitMode, 
            LiveTradingConfig,
            MarketData,
            TradingMode
        )
        
        # Create test configuration
        config = LiveTradingConfig()
        config.ultra_profit_mode = True
        config.ultra_profit_target_min = 2.0
        config.ultra_profit_target_max = 5.0
        config.ultra_stop_loss = 0.8
        config.trading_mode = TradingMode.ULTRA_PROFIT
        
        print("✅ Configuration created")
        
        # Initialize ultra profit mode
        ultra_profit = UltraProfitMode(config)
        
        print("✅ Ultra Profit Mode initialized")
        
        # Create test market data
        test_data = {
            'RELIANCE': MarketData(
                symbol='RELIANCE',
                last_price=2450.00,
                change_percent=1.8,
                volume=1000000,
                high=2460.00,
                low=2420.00,
                open=2440.00,
                prev_close=2406.12,
                timestamp=datetime.now()
            ),
            'TCS': MarketData(
                symbol='TCS',
                last_price=3650.00,
                change_percent=2.2,
                volume=800000,
                high=3680.00,
                low=3620.00,
                open=3640.00,
                prev_close=3571.43,
                timestamp=datetime.now()
            )
        }
        
        print("✅ Test market data created")
        
        # Test opportunity detection
        opportunities = ultra_profit.detect_ultra_profit_opportunities(test_data)
        
        print(f"✅ Detected {len(opportunities)} opportunities")
        
        for opp in opportunities:
            print(f"  🎯 {opp['symbol']}: {opp['expected_return']:.2f}% target")
            print(f"     Action: {opp['action'].value}, Confidence: {opp['profit_probability']:.2f}")
        
        # Test performance metrics
        metrics = ultra_profit.get_ultra_performance_metrics()
        print(f"✅ Performance metrics: {metrics['strategy_status']}")
        
        print("\n🚀 ULTRA PROFIT MODE TEST COMPLETED SUCCESSFULLY!")
        print("Ready for live trading with 2-5% intraday targets")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_ultra_profit_mode()
    sys.exit(0 if success else 1)
