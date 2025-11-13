#!/usr/bin/env python3
"""
📊 ADVANCED TECHNICAL INDICATORS
Comprehensive collection of technical analysis indicators:
RSI, MACD, Bollinger Bands, EMA, SMA, Stochastic, ATR, etc.
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class OHLCV:
    """OHLCV candlestick data"""
    timestamp: float
    open: float
    high: float
    low: float
    close: float
    volume: int

@dataclass
class IndicatorValue:
    """Single indicator value"""
    name: str
    value: float
    signal: Optional[str] = None  # BUY, SELL, HOLD
    strength: float = 0.5  # 0-1, confidence level

# ============================================================================
# TECHNICAL INDICATORS
# ============================================================================

class TechnicalIndicators:
    """Comprehensive technical analysis indicators"""

    @staticmethod
    def sma(data: List[float], period: int) -> List[float]:
        """Simple Moving Average"""
        if len(data) < period:
            return data
        return np.convolve(data, np.ones(period) / period, mode='valid').tolist()

    @staticmethod
    def ema(data: List[float], period: int) -> List[float]:
        """Exponential Moving Average"""
        if len(data) < period:
            return data

        ema_values = [np.mean(data[:period])]  # First EMA is SMA
        multiplier = 2 / (period + 1)

        for price in data[period:]:
            ema = price * multiplier + ema_values[-1] * (1 - multiplier)
            ema_values.append(ema)

        return ema_values

    @staticmethod
    def rsi(data: List[float], period: int = 14) -> IndicatorValue:
        """
        Relative Strength Index
        Momentum indicator measuring speed and magnitude of price changes
        """
        if len(data) < period + 1:
            return IndicatorValue("RSI", 50.0)

        deltas = np.diff(data)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gains[:period])
        avg_loss = np.mean(losses[:period])

        if avg_loss == 0:
            rsi = 100.0 if avg_gain > 0 else 50.0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        # Determine signal
        if rsi < 30:
            signal = "BUY"
            strength = (30 - rsi) / 30  # Stronger signal when more oversold
        elif rsi > 70:
            signal = "SELL"
            strength = (rsi - 70) / 30  # Stronger signal when more overbought
        else:
            signal = "HOLD"
            strength = 0.3

        return IndicatorValue("RSI", rsi, signal, strength)

    @staticmethod
    def macd(data: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, IndicatorValue]:
        """
        MACD (Moving Average Convergence Divergence)
        Momentum indicator showing relationship between two EMAs
        """
        if len(data) < slow:
            return {
                "macd": IndicatorValue("MACD", 0),
                "signal": IndicatorValue("SIGNAL", 0),
                "histogram": IndicatorValue("HISTOGRAM", 0)
            }

        ema_fast = TechnicalIndicators.ema(data, fast)
        ema_slow = TechnicalIndicators.ema(data, slow)

        # Align to same length
        min_len = min(len(ema_fast), len(ema_slow))
        ema_fast = ema_fast[-min_len:]
        ema_slow = ema_slow[-min_len:]

        macd_line = np.array(ema_fast) - np.array(ema_slow)
        signal_line = TechnicalIndicators.ema(macd_line.tolist(), signal)

        # Get latest values
        current_macd = float(macd_line[-1]) if len(macd_line) > 0 else 0
        current_signal = float(signal_line[-1]) if len(signal_line) > 0 else 0
        histogram = current_macd - current_signal

        # Determine signal
        if histogram > 0 and current_macd > current_signal:
            macd_signal = "BUY"
            strength = min(1.0, abs(histogram) / (abs(current_macd) + 0.001))
        elif histogram < 0 and current_macd < current_signal:
            macd_signal = "SELL"
            strength = min(1.0, abs(histogram) / (abs(current_macd) + 0.001))
        else:
            macd_signal = "HOLD"
            strength = 0.3

        return {
            "macd": IndicatorValue("MACD", current_macd, macd_signal, strength),
            "signal": IndicatorValue("SIGNAL", current_signal),
            "histogram": IndicatorValue("HISTOGRAM", histogram)
        }

    @staticmethod
    def bollinger_bands(data: List[float], period: int = 20, std_dev: float = 2.0) -> Dict[str, IndicatorValue]:
        """
        Bollinger Bands
        Volatility indicator with upper, middle, lower bands
        """
        if len(data) < period:
            return {
                "upper": IndicatorValue("BB_UPPER", 0),
                "middle": IndicatorValue("BB_MIDDLE", 0),
                "lower": IndicatorValue("BB_LOWER", 0)
            }

        sma_value = np.mean(data[-period:])
        std = np.std(data[-period:])

        upper_band = sma_value + (std * std_dev)
        lower_band = sma_value - (std * std_dev)
        current_price = data[-1]

        # Determine signal
        if current_price < lower_band:
            signal = "BUY"
            strength = (lower_band - current_price) / (upper_band - lower_band + 0.001)
        elif current_price > upper_band:
            signal = "SELL"
            strength = (current_price - upper_band) / (upper_band - lower_band + 0.001)
        else:
            signal = "HOLD"
            # Calculate position within bands
            strength = (current_price - lower_band) / (upper_band - lower_band)

        return {
            "upper": IndicatorValue("BB_UPPER", upper_band),
            "middle": IndicatorValue("BB_MIDDLE", sma_value),
            "lower": IndicatorValue("BB_LOWER", lower_band, signal, strength)
        }

    @staticmethod
    def stochastic(data: List[float], period: int = 14, k_period: int = 3, d_period: int = 3) -> Dict[str, IndicatorValue]:
        """
        Stochastic Oscillator
        Momentum indicator comparing closing price to price range
        """
        if len(data) < period:
            return {
                "k": IndicatorValue("STOCH_K", 50.0),
                "d": IndicatorValue("STOCH_D", 50.0)
            }

        low_min = min(data[-period:])
        high_max = max(data[-period:])
        current_price = data[-1]

        # Calculate %K
        if high_max == low_min:
            k_percent = 50.0
        else:
            k_percent = 100 * (current_price - low_min) / (high_max - low_min)

        # Calculate %D (moving average of %K)
        d_percent = k_percent  # Simplified for single value

        # Determine signal
        if k_percent < 20:
            signal = "BUY"
            strength = (20 - k_percent) / 20
        elif k_percent > 80:
            signal = "SELL"
            strength = (k_percent - 80) / 20
        else:
            signal = "HOLD"
            strength = 0.3

        return {
            "k": IndicatorValue("STOCH_K", k_percent, signal, strength),
            "d": IndicatorValue("STOCH_D", d_percent)
        }

    @staticmethod
    def atr(ohlcv_data: List[OHLCV], period: int = 14) -> IndicatorValue:
        """
        Average True Range
        Volatility indicator measuring average price range
        """
        if len(ohlcv_data) < period:
            return IndicatorValue("ATR", 0)

        true_ranges = []
        for i in range(1, len(ohlcv_data)):
            high = ohlcv_data[i].high
            low = ohlcv_data[i].low
            prev_close = ohlcv_data[i - 1].close

            tr = max(
                high - low,
                abs(high - prev_close),
                abs(low - prev_close)
            )
            true_ranges.append(tr)

        atr = np.mean(true_ranges[-period:])

        return IndicatorValue("ATR", atr)

    @staticmethod
    def momentum(data: List[float], period: int = 10) -> IndicatorValue:
        """
        Momentum Indicator
        Measures rate of change of price
        """
        if len(data) < period + 1:
            return IndicatorValue("MOMENTUM", 0)

        momentum = data[-1] - data[-(period + 1)]
        momentum_pct = (momentum / data[-(period + 1)]) * 100 if data[-(period + 1)] != 0 else 0

        # Determine signal
        if momentum_pct > 0.5:
            signal = "BUY"
            strength = min(1.0, momentum_pct / 5)
        elif momentum_pct < -0.5:
            signal = "SELL"
            strength = min(1.0, abs(momentum_pct) / 5)
        else:
            signal = "HOLD"
            strength = 0.3

        return IndicatorValue("MOMENTUM", momentum_pct, signal, strength)

    @staticmethod
    def volume_sma(volumes: List[int], period: int = 20) -> float:
        """Volume Simple Moving Average"""
        if len(volumes) < period:
            return np.mean(volumes)
        return float(np.mean(volumes[-period:]))

    @staticmethod
    def volume_signal(current_volume: int, volume_sma_val: float) -> str:
        """Determine volume signal"""
        if current_volume > volume_sma_val * 1.5:
            return "HIGH_VOLUME"
        elif current_volume < volume_sma_val * 0.5:
            return "LOW_VOLUME"
        else:
            return "NORMAL_VOLUME"


# ============================================================================
# ENSEMBLE SIGNAL GENERATOR
# ============================================================================

class EnsembleSignalGenerator:
    """Combine multiple indicators for robust signals"""

    def __init__(self, confidence_threshold: float = 0.6):
        """
        Initialize ensemble generator

        Args:
            confidence_threshold: Minimum confidence to trigger signal
        """
        self.confidence_threshold = confidence_threshold

    def generate_signal(self, data: List[float], ohlcv: Optional[List[OHLCV]] = None) -> Tuple[str, float]:
        """
        Generate signal by combining multiple indicators

        Args:
            data: List of closing prices
            ohlcv: Optional OHLCV data

        Returns:
            Tuple of (signal: str, confidence: float)
        """
        if len(data) < 30:
            return "HOLD", 0.5

        signals = {}
        weights = {}

        # RSI (20% weight)
        rsi_indicator = TechnicalIndicators.rsi(data, 14)
        signals["rsi"] = 1 if rsi_indicator.signal == "BUY" else (-1 if rsi_indicator.signal == "SELL" else 0)
        weights["rsi"] = 0.2

        # MACD (25% weight)
        macd_dict = TechnicalIndicators.macd(data)
        macd_val = macd_dict["macd"]
        signals["macd"] = 1 if macd_val.signal == "BUY" else (-1 if macd_val.signal == "SELL" else 0)
        weights["macd"] = 0.25

        # Bollinger Bands (20% weight)
        bb_dict = TechnicalIndicators.bollinger_bands(data, 20)
        bb_val = bb_dict["lower"]
        signals["bb"] = 1 if bb_val.signal == "BUY" else (-1 if bb_val.signal == "SELL" else 0)
        weights["bb"] = 0.2

        # Stochastic (15% weight)
        stoch_dict = TechnicalIndicators.stochastic(data)
        stoch_val = stoch_dict["k"]
        signals["stoch"] = 1 if stoch_val.signal == "BUY" else (-1 if stoch_val.signal == "SELL" else 0)
        weights["stoch"] = 0.15

        # Momentum (10% weight)
        momentum_val = TechnicalIndicators.momentum(data, 10)
        signals["momentum"] = 1 if momentum_val.signal == "BUY" else (-1 if momentum_val.signal == "SELL" else 0)
        weights["momentum"] = 0.1

        # Calculate weighted signal
        weighted_sum = sum(signals[k] * weights[k] for k in signals)
        total_weight = sum(weights.values())
        ensemble_signal = weighted_sum / total_weight if total_weight > 0 else 0

        # Determine confidence
        max_confidence = max(abs(ensemble_signal), 0.1)
        confidence = abs(ensemble_signal)

        # Determine final signal
        if ensemble_signal > self.confidence_threshold:
            final_signal = "BUY"
        elif ensemble_signal < -self.confidence_threshold:
            final_signal = "SELL"
        else:
            final_signal = "HOLD"

        logger.debug(
            f"Ensemble Signal - BUY signals: {sum(1 for s in signals.values() if s > 0)}, "
            f"SELL signals: {sum(1 for s in signals.values() if s < 0)}, "
            f"Final: {final_signal} (confidence: {confidence:.2f})"
        )

        return final_signal, confidence


if __name__ == "__main__":
    """Test technical indicators"""
    print("\n📊 TECHNICAL INDICATORS TEST")
    print("=" * 80)

    # Create sample data
    np.random.seed(42)
    prices = np.cumsum(np.random.randn(100)) + 100  # Random walk
    prices = prices.tolist()

    # Test each indicator
    print("\n1️⃣  RSI:")
    rsi = TechnicalIndicators.rsi(prices)
    print(f"   Value: {rsi.value:.2f}, Signal: {rsi.signal}")

    print("\n2️⃣  MACD:")
    macd = TechnicalIndicators.macd(prices)
    print(f"   MACD: {macd['macd'].value:.4f}, Signal: {macd['signal'].value:.4f}")
    print(f"   Histogram: {macd['histogram'].value:.4f}, Recommendation: {macd['macd'].signal}")

    print("\n3️⃣  Bollinger Bands:")
    bb = TechnicalIndicators.bollinger_bands(prices)
    print(f"   Upper: {bb['upper'].value:.2f}")
    print(f"   Middle: {bb['middle'].value:.2f}")
    print(f"   Lower: {bb['lower'].value:.2f}")
    print(f"   Signal: {bb['lower'].signal}")

    print("\n4️⃣  Stochastic:")
    stoch = TechnicalIndicators.stochastic(prices)
    print(f"   %K: {stoch['k'].value:.2f}, Signal: {stoch['k'].signal}")
    print(f"   %D: {stoch['d'].value:.2f}")

    print("\n5️⃣  Momentum:")
    momentum = TechnicalIndicators.momentum(prices)
    print(f"   Value: {momentum.value:.4f}%, Signal: {momentum.signal}")

    print("\n6️⃣  Ensemble Signal:")
    ensemble = EnsembleSignalGenerator(confidence_threshold=0.5)
    signal, confidence = ensemble.generate_signal(prices)
    print(f"   Signal: {signal}, Confidence: {confidence:.2f}")

    print("\n" + "=" * 80)
