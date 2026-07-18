import unittest

from enterprise_bot.indicators import atr, bollinger, ema, roc, rsi, sma, vwap


class TestIndicators(unittest.TestCase):
    def test_sma(self):
        out = sma([1, 2, 3, 4, 5], 3)
        self.assertIsNone(out[1])
        self.assertAlmostEqual(out[2], 2.0)
        self.assertAlmostEqual(out[4], 4.0)

    def test_ema_seeds_with_sma(self):
        out = ema([1, 2, 3, 4, 5], 3)
        self.assertIsNone(out[1])
        self.assertAlmostEqual(out[2], 2.0)
        self.assertAlmostEqual(out[3], 3.0)  # 4*0.5 + 2*0.5

    def test_rsi_bounds_and_direction(self):
        rising = list(range(1, 40))
        out = rsi([float(v) for v in rising], 14)
        self.assertEqual(out[13], None)
        self.assertAlmostEqual(out[-1], 100.0)
        falling = [float(v) for v in range(40, 1, -1)]
        self.assertLess(rsi(falling, 14)[-1], 5.0)

    def test_atr_positive(self):
        highs = [10 + i * 0.1 for i in range(30)]
        lows = [9 + i * 0.1 for i in range(30)]
        closes = [9.5 + i * 0.1 for i in range(30)]
        out = atr(highs, lows, closes, 14)
        self.assertIsNone(out[13])
        self.assertGreater(out[-1], 0)

    def test_bollinger_ordering(self):
        values = [100 + (i % 7) for i in range(40)]
        lower, mid, upper = bollinger(values, 20, 2.0)
        self.assertLess(lower[-1], mid[-1])
        self.assertGreater(upper[-1], mid[-1])

    def test_vwap_between_low_and_high(self):
        highs = [102.0, 103.0]
        lows = [100.0, 101.0]
        closes = [101.0, 102.0]
        vols = [1000.0, 2000.0]
        out = vwap(highs, lows, closes, vols)
        self.assertTrue(lows[0] <= out[-1] <= highs[-1])

    def test_roc(self):
        out = roc([100.0] * 10 + [110.0], 10)
        self.assertAlmostEqual(out[-1], 10.0)


if __name__ == "__main__":
    unittest.main()
