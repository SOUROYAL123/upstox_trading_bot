"""
Comprehensive Test Suite for Trading Bot
Tests all components in isolation and integration
"""

import unittest
import sys
import os
from datetime import datetime, timedelta
import json

# Import the trading bot modules
from trading_bot import (
    TradingConfig, DatabaseManager, RiskManager, 
    StrategyEngine, APIClient, InstrumentManager
)


class TestDatabaseManager(unittest.TestCase):
    """Test database operations"""
    
    def setUp(self):
        """Setup test database"""
        self.config = TradingConfig()
        self.config.db_path = "test_trading.db"
        self.db = DatabaseManager(self.config)
    
    def tearDown(self):
        """Clean up test database"""
        if os.path.exists(self.config.db_path):
            os.remove(self.config.db_path)
    
    def test_database_initialization(self):
        """Test database tables are created"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        expected_tables = ['trades', 'positions', 'daily_pnl', 'system_state', 'health_logs']
        for table in expected_tables:
            self.assertIn(table, tables, f"Table {table} not created")
        
        conn.close()
    
    def test_save_trade(self):
        """Test saving trades"""
        trade_data = {
            'symbol': 'RELIANCE',
            'action': 'BUY',
            'quantity': 10,
            'price': 2500.00,
            'order_id': 'TEST123',
            'strategy': 'EMA_CROSSOVER'
        }
        
        self.db.save_trade(**trade_data)
        
        # Verify trade was saved
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM trades WHERE order_id = ?", ('TEST123',))
        result = cursor.fetchone()
        conn.close()
        
        self.assertIsNotNone(result)
        self.assertEqual(result[1], 'RELIANCE')
    
    def test_save_and_retrieve_position(self):
        """Test saving and retrieving positions"""
        position_data = {
            'symbol': 'INFY',
            'quantity': 15,
            'entry_price': 1500.00,
            'current_price': 1550.00,
            'stop_loss': 1450.00,
            'take_profit': 1600.00,
            'strategy': 'EMA_CROSSOVER'
        }
        
        self.db.save_position(**position_data)
        
        # Retrieve positions
        positions = self.db.get_open_positions()
        
        self.assertEqual(len(positions), 1)
        self.assertEqual(positions[0]['symbol'], 'INFY')
        self.assertEqual(positions[0]['quantity'], 15)
    
    def test_close_position(self):
        """Test closing a position"""
        # First create a position
        self.db.save_position(
            symbol='TCS',
            quantity=20,
            entry_price=3500.00,
            current_price=3550.00,
            stop_loss=3450.00,
            take_profit=3600.00,
            strategy='EMA_CROSSOVER'
        )
        
        # Close the position
        self.db.close_position('TCS', exit_price=3560.00, pnl=1200.00)
        
        # Verify position is closed
        positions = self.db.get_open_positions()
        self.assertEqual(len(positions), 0)
    
    def test_daily_pnl_calculation(self):
        """Test daily P&L calculation"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        self.db.update_daily_pnl(realized_pnl=1500.00, unrealized_pnl=300.00)
        
        # Retrieve daily P&L
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM daily_pnl WHERE date = ?", (today,))
        result = cursor.fetchone()
        conn.close()
        
        self.assertIsNotNone(result)
        self.assertEqual(result[2], 1500.00)  # realized_pnl
        self.assertEqual(result[3], 300.00)   # unrealized_pnl
    
    def test_system_state(self):
        """Test system state storage"""
        test_state = {'mode': 'simulation', 'active': True}
        self.db.save_system_state('test_key', test_state)
        
        # Retrieve state
        retrieved_state = self.db.get_system_state('test_key')
        
        self.assertIsNotNone(retrieved_state)
        self.assertEqual(retrieved_state['mode'], 'simulation')
    
    def test_health_logging(self):
        """Test health log storage"""
        self.db.log_health(
            status='HEALTHY',
            message='System running normally',
            metrics={'cpu': 45.5, 'memory': 60.2}
        )
        
        # Verify log was saved
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM health_logs ORDER BY timestamp DESC LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        
        self.assertIsNotNone(result)
        self.assertEqual(result[1], 'HEALTHY')


class TestRiskManager(unittest.TestCase):
    """Test risk management functionality"""
    
    def setUp(self):
        """Setup risk manager"""
        self.config = TradingConfig()
        self.config.db_path = "test_trading.db"
        self.db = DatabaseManager(self.config)
        self.risk_manager = RiskManager(self.config, self.db)
    
    def tearDown(self):
        """Clean up"""
        if os.path.exists(self.config.db_path):
            os.remove(self.config.db_path)
    
    def test_position_size_calculation(self):
        """Test position size calculation"""
        price = 2500.00
        quantity = self.risk_manager.calculate_position_size(price)
        position_value = quantity * price
        
        # Verify position size respects limits
        self.assertGreater(quantity, 0)
        self.assertLessEqual(position_value, self.config.max_position_size)
        
        # Verify risk-based calculation
        risk_amount = self.config.capital * self.config.risk_per_trade
        stop_loss_percent = self.config.stop_loss_percent / 100
        max_quantity_by_risk = int(risk_amount / (price * stop_loss_percent))
        max_quantity_by_size = int(self.config.max_position_size / price)
        expected_quantity = min(max_quantity_by_risk, max_quantity_by_size)
        
        self.assertEqual(quantity, max(1, expected_quantity))
    
    def test_stop_loss_calculation(self):
        """Test stop loss and take profit calculation"""
        entry_price = 1000.00
        action = 'BUY'
        
        stop_loss, take_profit = self.risk_manager.calculate_stop_loss_take_profit(
            entry_price, action
        )
        
        # For BUY: stop_loss < entry_price < take_profit
        self.assertLess(stop_loss, entry_price)
        self.assertGreater(take_profit, entry_price)
        
        # Verify percentages
        expected_sl = entry_price * (1 - self.config.stop_loss_percent / 100)
        expected_tp = entry_price * (1 + self.config.take_profit_percent / 100)
        
        self.assertAlmostEqual(stop_loss, expected_sl, places=2)
        self.assertAlmostEqual(take_profit, expected_tp, places=2)
    
    def test_max_positions_limit(self):
        """Test maximum positions enforcement"""
        # Create maximum allowed positions
        for i in range(self.config.max_positions):
            self.db.save_position(
                symbol=f'STOCK{i}',
                quantity=10,
                entry_price=1000.00,
                current_price=1010.00,
                stop_loss=950.00,
                take_profit=1100.00,
                strategy='TEST'
            )
        
        # Try to add one more position
        can_trade = self.risk_manager.can_open_position('NEWSTOCK', 1000.00, 10)
        self.assertFalse(can_trade, "Should not allow position beyond max limit")
    
    def test_daily_loss_limit(self):
        """Test daily loss limit enforcement"""
        # Simulate daily loss exceeding limit
        self.db.update_daily_pnl(realized_pnl=-3500.00, unrealized_pnl=-500.00)
        
        can_trade = self.risk_manager.can_open_position('TEST', 1000.00, 10)
        self.assertFalse(can_trade, "Should not allow trading after exceeding daily loss limit")
    
    def test_daily_profit_limit(self):
        """Test daily profit limit enforcement"""
        # Simulate daily profit exceeding limit
        self.db.update_daily_pnl(realized_pnl=6000.00, unrealized_pnl=0)
        
        can_trade = self.risk_manager.can_open_position('TEST', 1000.00, 10)
        self.assertFalse(can_trade, "Should not allow trading after hitting daily profit target")


class TestStrategyEngine(unittest.TestCase):
    """Test trading strategy logic"""
    
    def setUp(self):
        """Setup strategy engine"""
        self.config = TradingConfig()
        self.strategy = StrategyEngine(self.config)
    
    def test_signal_generation_uptrend(self):
        """Test BUY signal generation in uptrend"""
        # Create uptrend data: EMA9 crosses above EMA21
        historical_data = [
            {'close': 100 + i, 'high': 102 + i, 'low': 98 + i, 'volume': 10000}
            for i in range(50)
        ]
        
        signal = self.strategy.generate_signal('TEST', historical_data)
        
        # In strong uptrend, should generate BUY signal
        self.assertIn(signal, ['BUY', 'HOLD'])
    
    def test_signal_generation_downtrend(self):
        """Test SELL signal generation in downtrend"""
        # Create downtrend data: EMA9 crosses below EMA21
        historical_data = [
            {'close': 200 - i, 'high': 202 - i, 'low': 198 - i, 'volume': 10000}
            for i in range(50)
        ]
        
        signal = self.strategy.generate_signal('TEST', historical_data)
        
        # In strong downtrend, should generate SELL signal
        self.assertIn(signal, ['SELL', 'HOLD'])
    
    def test_signal_generation_no_data(self):
        """Test signal generation with insufficient data"""
        historical_data = [
            {'close': 100, 'high': 102, 'low': 98, 'volume': 10000}
            for _ in range(5)  # Not enough data points
        ]
        
        signal = self.strategy.generate_signal('TEST', historical_data)
        
        # Should return HOLD with insufficient data
        self.assertEqual(signal, 'HOLD')
    
    def test_multiple_symbols(self):
        """Test signal generation for multiple symbols"""
        historical_data = [
            {'close': 100 + i * 2, 'high': 102 + i * 2, 'low': 98 + i * 2, 'volume': 10000}
            for i in range(50)
        ]
        
        symbols = ['RELIANCE', 'TCS', 'INFY']
        signals = {}
        
        for symbol in symbols:
            signals[symbol] = self.strategy.generate_signal(symbol, historical_data)
        
        # All signals should be valid
        for signal in signals.values():
            self.assertIn(signal, ['BUY', 'SELL', 'HOLD'])


class TestAPIClient(unittest.TestCase):
    """Test API client functionality"""
    
    def setUp(self):
        """Setup API client in simulation mode"""
        self.config = TradingConfig()
        self.config.simulation_mode = True
        self.api_client = APIClient(self.config)
    
    def test_simulation_mode(self):
        """Test simulation mode activation"""
        self.assertTrue(self.api_client.simulation_mode)
    
    def test_get_live_price_simulation(self):
        """Test price fetching in simulation mode"""
        price = self.api_client.get_live_price('RELIANCE')
        
        self.assertIsNotNone(price)
        self.assertGreater(price, 0)
    
    def test_place_order_simulation(self):
        """Test order placement in simulation mode"""
        order = self.api_client.place_order(
            symbol='RELIANCE',
            action='BUY',
            quantity=10,
            price=2500.00
        )
        
        self.assertIsNotNone(order)
        self.assertIn('order_id', order)
        self.assertIn('status', order)
        self.assertEqual(order['status'], 'COMPLETED')
    
    def test_verify_order_simulation(self):
        """Test order verification in simulation mode"""
        # Place an order first
        order = self.api_client.place_order('TCS', 'BUY', 5, 3500.00)
        order_id = order['order_id']
        
        # Verify the order
        order_status = self.api_client.verify_order(order_id)
        
        self.assertIsNotNone(order_status)
        self.assertEqual(order_status['status'], 'COMPLETED')
    
    def test_get_balance_simulation(self):
        """Test balance retrieval in simulation mode"""
        balance = self.api_client.get_balance()
        
        self.assertIsNotNone(balance)
        self.assertEqual(balance, self.config.capital)


class TestInstrumentManager(unittest.TestCase):
    """Test instrument management"""
    
    def setUp(self):
        """Setup instrument manager"""
        self.config = TradingConfig()
        self.config.simulation_mode = True
        self.instrument_manager = InstrumentManager(self.config)
    
    def test_load_instruments(self):
        """Test instrument loading"""
        # In simulation mode, instruments are mocked
        self.assertIsNotNone(self.instrument_manager.instruments)
        self.assertGreater(len(self.instrument_manager.instruments), 0)
    
    def test_get_token(self):
        """Test token retrieval"""
        # Test with a symbol from watchlist
        if self.config.watchlist:
            symbol = self.config.watchlist[0]
            token = self.instrument_manager.get_token(symbol)
            
            self.assertIsNotNone(token)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflows"""
    
    def setUp(self):
        """Setup all components"""
        self.config = TradingConfig()
        self.config.db_path = "test_trading.db"
        self.config.simulation_mode = True
        
        self.db = DatabaseManager(self.config)
        self.risk_manager = RiskManager(self.config, self.db)
        self.strategy = StrategyEngine(self.config)
        self.api_client = APIClient(self.config)
    
    def tearDown(self):
        """Clean up"""
        if os.path.exists(self.config.db_path):
            os.remove(self.config.db_path)
    
    def test_complete_trade_workflow(self):
        """Test complete trade execution workflow"""
        symbol = 'RELIANCE'
        
        # 1. Generate signal
        historical_data = [
            {'close': 2000 + i * 2, 'high': 2002 + i * 2, 'low': 1998 + i * 2, 'volume': 100000}
            for i in range(50)
        ]
        signal = self.strategy.generate_signal(symbol, historical_data)
        
        # 2. Get live price
        price = self.api_client.get_live_price(symbol)
        self.assertIsNotNone(price)
        
        # 3. Calculate position size
        quantity = self.risk_manager.calculate_position_size(price)
        self.assertGreater(quantity, 0)
        
        # 4. Check if can open position
        can_trade = self.risk_manager.can_open_position(symbol, price, quantity)
        self.assertTrue(can_trade)
        
        # 5. Place order if signal is BUY
        if signal == 'BUY' and can_trade:
            order = self.api_client.place_order(symbol, 'BUY', quantity, price)
            self.assertIsNotNone(order)
            
            # 6. Save trade
            self.db.save_trade(
                symbol=symbol,
                action='BUY',
                quantity=quantity,
                price=price,
                order_id=order['order_id'],
                strategy='EMA_CROSSOVER'
            )
            
            # 7. Calculate stop loss and take profit
            stop_loss, take_profit = self.risk_manager.calculate_stop_loss_take_profit(price, 'BUY')
            
            # 8. Save position
            self.db.save_position(
                symbol=symbol,
                quantity=quantity,
                entry_price=price,
                current_price=price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                strategy='EMA_CROSSOVER'
            )
            
            # 9. Verify position was saved
            positions = self.db.get_open_positions()
            self.assertEqual(len(positions), 1)
            self.assertEqual(positions[0]['symbol'], symbol)


def run_tests():
    """Run all tests and display results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseManager))
    suite.addTests(loader.loadTestsFromTestCase(TestRiskManager))
    suite.addTests(loader.loadTestsFromTestCase(TestStrategyEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestAPIClient))
    suite.addTests(loader.loadTestsFromTestCase(TestInstrumentManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    print("=" * 70)
    print("🧪 RUNNING COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Display summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    print(f"Tests Run: {result.testsRun}")
    print(f"✅ Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ Failed: {len(result.failures)}")
    print(f"⚠️ Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ ALL TESTS PASSED - Bot is ready for deployment!")
        return 0
    else:
        print("\n⚠️ SOME TESTS FAILED - Fix issues before deployment!")
        return 1


if __name__ == '__main__':
    sys.exit(run_tests())