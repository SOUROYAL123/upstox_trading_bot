import pytest
from src.strategies.technical_strategy import SimpleTechnicalStrategy
from src.config.settings import Config
from src.data.market_data import MarketData
from src.data.models import Signal, SignalAction

@pytest.fixture
def config():
    return Config()

@pytest.fixture
def strategy(config):
    return SimpleTechnicalStrategy(config)

@pytest.fixture
def market_data():
    return {
        'RELIANCE': MarketData(
            symbol='RELIANCE',
            last_price=2400.0,
            change_percent=-1.5,
            volume=1000000,
            high=2420.0,
            low=2380.0,
            open=2410.0,
            prev_close=2430.0,
            timestamp=None
        ),
        'TCS': MarketData(
            symbol='TCS',
            last_price=3500.0,
            change_percent=2.0,
            volume=500000,
            high=3520.0,
            low=3480.0,
            open=3490.0,
            prev_close=3480.0,
            timestamp=None
        )
    }

def test_generate_signals(strategy, market_data):
    signals = strategy.generate_signals(market_data)
    assert len(signals) <= 3  # Ensure no more than 3 signals are generated
    for signal in signals:
        assert isinstance(signal, Signal)
        assert signal.action in [SignalAction.BUY, SignalAction.SELL]
        assert signal.symbol in market_data.keys()

def test_calculate_indicators(strategy, market_data):
    for symbol, data in market_data.items():
        indicators = strategy.calculate_indicators(symbol)
        assert indicators.symbol == symbol
        assert indicators.rsi >= 0 and indicators.rsi <= 100  # RSI should be between 0 and 100
        assert indicators.sma_20 >= 0  # SMA should be non-negative
        assert indicators.sma_50 >= 0  # SMA should be non-negative

def test_update_price_history(strategy, market_data):
    strategy.update_price_history(market_data)
    assert len(strategy.price_history['RELIANCE']) == 1  # Check if price history is updated
    assert len(strategy.price_history['TCS']) == 1  # Check if price history is updated

    # Add more data to check if it retains the last 50 entries
    for _ in range(55):
        strategy.update_price_history({
            'RELIANCE': MarketData(
                symbol='RELIANCE',
                last_price=2400.0,
                change_percent=-1.5,
                volume=1000000,
                high=2420.0,
                low=2380.0,
                open=2410.0,
                prev_close=2430.0,
                timestamp=None
            )
        })
    
    assert len(strategy.price_history['RELIANCE']) == 50  # Should retain only the last 50 entries