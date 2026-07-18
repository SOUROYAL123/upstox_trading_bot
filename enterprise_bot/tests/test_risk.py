import unittest

from enterprise_bot.config import Settings
from enterprise_bot.models import Side, Signal
from enterprise_bot.risk import RiskManager


def make_settings(**overrides) -> Settings:
    s = Settings()
    s.capital = 100_000.0
    s.risk_per_trade = 0.005
    s.daily_profit_target = 0.01
    s.daily_max_loss = 0.01
    s.max_open_positions = 5
    s.max_trades_per_day = 20
    s.max_symbol_exposure = 0.20
    s.max_consecutive_losses = 3
    for k, v in overrides.items():
        setattr(s, k, v)
    return s


def make_signal(entry=100.0, stop=99.0, target=102.5) -> Signal:
    return Signal(symbol="TEST", side=Side.BUY, entry=entry, stop=stop,
                  target=target, strategy="t", reason="test")


class TestRiskManager(unittest.TestCase):
    def test_fixed_fractional_sizing(self):
        rm = RiskManager(make_settings())
        # risk budget 500, risk/share 1 -> 500 shares, capped by 20% exposure (200)
        qty = rm.size_position(make_signal(), 0, available_margin=1_000_000)
        self.assertEqual(qty, 200)

    def test_margin_caps_quantity(self):
        rm = RiskManager(make_settings())
        qty = rm.size_position(make_signal(), 0, available_margin=5_000)
        self.assertEqual(qty, 50)

    def test_reward_risk_filter(self):
        rm = RiskManager(make_settings())
        qty = rm.size_position(make_signal(target=100.5), 0, 1_000_000)
        self.assertEqual(qty, 0)

    def test_max_positions(self):
        rm = RiskManager(make_settings())
        qty = rm.size_position(make_signal(), open_positions=5, available_margin=1e6)
        self.assertEqual(qty, 0)

    def test_profit_target_halts_day(self):
        rm = RiskManager(make_settings())
        rm.on_trade_closed("A", 1_000.0)  # +1% of capital
        ok, reason = rm.check_day()
        self.assertFalse(ok)
        self.assertIn("profit target", reason)

    def test_max_loss_halts_day(self):
        rm = RiskManager(make_settings())
        rm.on_trade_closed("A", -1_000.0)
        ok, reason = rm.check_day()
        self.assertFalse(ok)
        self.assertIn("max loss", reason)

    def test_unrealized_counts_toward_halt(self):
        rm = RiskManager(make_settings())
        ok, _ = rm.check_day(unrealized_pnl=1_500.0)
        self.assertFalse(ok)

    def test_consecutive_loss_kill_switch(self):
        rm = RiskManager(make_settings())
        for _ in range(3):
            rm.on_trade_closed("A", -10.0)
        ok, reason = rm.check_day()
        self.assertFalse(ok)
        self.assertIn("consecutive losses", reason)

    def test_win_resets_loss_streak(self):
        rm = RiskManager(make_settings())
        rm.on_trade_closed("A", -10.0)
        rm.on_trade_closed("A", -10.0)
        rm.on_trade_closed("A", 5.0)
        self.assertEqual(rm.day.consecutive_losses, 0)

    def test_halt_is_latched(self):
        rm = RiskManager(make_settings())
        rm.on_trade_closed("A", 1_000.0)
        rm.check_day()
        rm.on_trade_closed("A", -900.0)  # pnl back under target
        ok, _ = rm.check_day()
        self.assertFalse(ok)  # still halted for the day


if __name__ == "__main__":
    unittest.main()
