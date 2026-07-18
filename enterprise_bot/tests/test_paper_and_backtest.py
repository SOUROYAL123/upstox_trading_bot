import unittest

from enterprise_bot.backtest import Backtester, synthetic_day
from enterprise_bot.broker.paper import PaperBroker
from enterprise_bot.config import Settings
from enterprise_bot.models import Order, Side
from enterprise_bot.strategies import default_strategies


class TestPaperBroker(unittest.TestCase):
    def setUp(self):
        self.broker = PaperBroker(
            price_source=lambda keys: {k: 100.0 for k in keys},
            capital=100_000.0,
        )

    def test_buy_fill_includes_slippage(self):
        order = Order(symbol="X", side=Side.BUY, quantity=10)
        filled = self.broker.place_market_order(order, "NSE_EQ|X")
        self.assertEqual(filled.status, "FILLED")
        self.assertGreater(filled.filled_price, 100.0)
        self.assertLess(self.broker.cash, 100_000.0)

    def test_sell_fill_below_ltp(self):
        order = Order(symbol="X", side=Side.SELL, quantity=10)
        filled = self.broker.place_market_order(order, "NSE_EQ|X")
        self.assertLess(filled.filled_price, 100.0)

    def test_no_price_rejects(self):
        broker = PaperBroker(price_source=lambda keys: {}, capital=1000.0)
        order = Order(symbol="X", side=Side.BUY, quantity=1)
        self.assertEqual(broker.place_market_order(order, "K").status, "REJECTED")


class TestBacktester(unittest.TestCase):
    def test_synthetic_day_shape(self):
        candles = synthetic_day("TEST", 500.0, "2026-07-01")
        self.assertEqual(len(candles), 375)
        for c in candles[:10]:
            self.assertLessEqual(c.low, min(c.open, c.close))
            self.assertGreaterEqual(c.high, max(c.open, c.close))

    def test_backtest_runs_and_respects_daily_limits(self):
        s = Settings()
        s.capital = 100_000.0
        s.daily_profit_target = 0.01
        s.daily_max_loss = 0.01
        bt = Backtester(s, default_strategies())
        data = {
            "2026-07-01": {sym: synthetic_day(sym, 800.0, "2026-07-01", seed=i)
                           for i, sym in enumerate(["AAA", "BBB", "CCC"])},
            "2026-07-02": {sym: synthetic_day(sym, 800.0, "2026-07-02", seed=i + 10)
                           for i, sym in enumerate(["AAA", "BBB", "CCC"])},
        }
        result = bt.run(data)
        self.assertEqual(set(result.daily_net), {"2026-07-01", "2026-07-02"})
        for net in result.daily_net.values():
            # net of one day can never exceed the loss cap by more than slippage margin
            self.assertGreater(net, -s.capital * s.daily_max_loss * 2)
        for t in result.trades:
            self.assertAlmostEqual(t.net_pnl, t.gross_pnl - t.costs, places=2)


if __name__ == "__main__":
    unittest.main()
