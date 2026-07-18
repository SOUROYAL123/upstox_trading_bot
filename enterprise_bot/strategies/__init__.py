from .base import Strategy
from .mean_reversion import MeanReversionStrategy
from .orb_momentum import OrbMomentumStrategy
from .vwap_trend import VwapTrendStrategy


def default_strategies() -> list[Strategy]:
    return [OrbMomentumStrategy(), VwapTrendStrategy(), MeanReversionStrategy()]


__all__ = [
    "Strategy",
    "OrbMomentumStrategy",
    "VwapTrendStrategy",
    "MeanReversionStrategy",
    "default_strategies",
]
