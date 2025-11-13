from typing import Dict, List
from datetime import datetime
import numpy as np
from .base_strategy import BaseStrategy
from ..data.market_data import MarketData
from ..api.base_client import BaseClient
from ..utils.logger import Logger

class TechnicalStrategy(BaseStrategy):
    def __init__(self, client: BaseClient, logger: Logger):
        super().__init__(client)
        self.logger = logger

    def calculate_indicators(self, market_data: Dict[str, MarketData]) -> Dict[str, Dict[str, float]]:
        indicators = {}
        for symbol, data in market_data.items():
            prices = data.price_history
            
            if len(prices) < 14:
                continue
            
            rsi = self.calculate_rsi(prices)
            sma_20 = self.calculate_sma(prices, 20)
            sma_50 = self.calculate_sma(prices, 50)
            
            indicators[symbol] = {
                'rsi': rsi,
                'sma_20': sma_20,
                'sma_50': sma_50,
                'last_price': data.last_price
            }
        
        return indicators

    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i - 1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(-change)
        
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_sma(self, prices: List[float], period: int) -> float:
        if len(prices) < period:
            return np.nan
        return np.mean(prices[-period:])

    def generate_signals(self, market_data: Dict[str, MarketData]) -> List[Dict]:
        signals = []
        indicators = self.calculate_indicators(market_data)

        for symbol, data in indicators.items():
            if data['rsi'] < 30 and data['last_price'] > data['sma_20']:
                signals.append({
                    'symbol': symbol,
                    'action': 'BUY',
                    'price': data['last_price']
                })
            elif data['rsi'] > 70 and data['last_price'] < data['sma_20']:
                signals.append({
                    'symbol': symbol,
                    'action': 'SELL',
                    'price': data['last_price']
                })

        return signals