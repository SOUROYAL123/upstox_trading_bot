#!/usr/bin/env python3
"""
Paper Trading Module for NSE500 Signal Generator
Simulates real trading without actual money
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class PaperTradingEngine:
    """Paper trading engine to simulate buy/sell orders"""
    
    def __init__(self, initial_capital: float = 100000.0):  # 1 Lakh starting capital
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}  # symbol -> {'quantity': int, 'avg_price': float, 'value': float}
        self.trade_history = []
        self.pnl_history = []
        
        # Trading settings
        self.max_position_size = 0.05  # Max 5% of capital per position
        self.transaction_cost = 0.001   # 0.1% transaction cost
        
        logger.info(f"[PAPER] Paper Trading initialized with Rs{initial_capital:,.2f}")
    
    def execute_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a trading signal in paper trading mode"""
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        confidence = signal['confidence']
        timestamp = datetime.now()
        
        # Calculate position size based on confidence and available capital
        max_investment = self.current_capital * self.max_position_size
        confidence_multiplier = min(confidence, 0.95)  # Cap at 95%
        investment_amount = max_investment * confidence_multiplier
        
        if action == "BUY":
            return self._execute_buy(symbol, price, investment_amount, signal, timestamp)
        elif action == "SELL":
            return self._execute_sell(symbol, price, signal, timestamp)
        
        return {"status": "error", "message": "Invalid action"}
    
    def _execute_buy(self, symbol: str, price: float, investment_amount: float, signal: Dict, timestamp: datetime) -> Dict:
        """Execute buy order"""
        if investment_amount < 1000:  # Minimum 1000 Rs investment
            return {"status": "rejected", "reason": "Investment amount too small"}
        
        # Calculate quantity (considering transaction costs)
        effective_amount = investment_amount * (1 - self.transaction_cost)
        quantity = int(effective_amount // price)
        
        if quantity == 0:
            return {"status": "rejected", "reason": "Insufficient funds for even 1 share"}
        
        total_cost = quantity * price * (1 + self.transaction_cost)
        
        if total_cost > self.current_capital:
            return {"status": "rejected", "reason": "Insufficient capital"}
        
        # Check if we already have position in this symbol
        if symbol in self.positions:
            # Add to existing position
            current_pos = self.positions[symbol]
            new_total_quantity = current_pos['quantity'] + quantity
            new_total_value = current_pos['value'] + (quantity * price)
            new_avg_price = new_total_value / new_total_quantity
            
            self.positions[symbol] = {
                'quantity': new_total_quantity,
                'avg_price': new_avg_price,
                'value': new_total_value
            }
        else:
            # New position
            self.positions[symbol] = {
                'quantity': quantity,
                'avg_price': price,
                'value': quantity * price
            }
        
        # Update capital
        self.current_capital -= total_cost
        
        # Record trade
        trade = {
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'BUY',
            'quantity': quantity,
            'price': price,
            'total_amount': total_cost,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'remaining_capital': self.current_capital
        }
        self.trade_history.append(trade)
        
        logger.info(f"[PAPER BUY] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{total_cost:,.2f} (Capital: Rs{self.current_capital:,.2f})")
        
        return {
            "status": "executed",
            "action": "BUY",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "total_cost": total_cost,
            "remaining_capital": self.current_capital
        }
    
    def _execute_sell(self, symbol: str, price: float, signal: Dict, timestamp: datetime) -> Dict:
        """Execute sell order"""
        if symbol not in self.positions or self.positions[symbol]['quantity'] == 0:
            return {"status": "rejected", "reason": f"No position in {symbol}"}
        
        position = self.positions[symbol]
        quantity = position['quantity']
        avg_buy_price = position['avg_price']
        
        # Calculate sell proceeds
        gross_proceeds = quantity * price
        net_proceeds = gross_proceeds * (1 - self.transaction_cost)
        
        # Calculate P&L
        total_buy_cost = quantity * avg_buy_price
        pnl = net_proceeds - total_buy_cost
        pnl_percent = (pnl / total_buy_cost) * 100
        
        # Update capital
        self.current_capital += net_proceeds
        
        # Remove position
        del self.positions[symbol]
        
        # Record trade
        trade = {
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'SELL',
            'quantity': quantity,
            'price': price,
            'total_amount': net_proceeds,
            'buy_price': avg_buy_price,
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'remaining_capital': self.current_capital
        }
        self.trade_history.append(trade)
        
        pnl_icon = "[PROFIT]" if pnl > 0 else "[LOSS]"
        logger.info(f"[PAPER SELL] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{net_proceeds:,.2f} {pnl_icon} Rs{pnl:,.2f} ({pnl_percent:+.2f}%) (Capital: Rs{self.current_capital:,.2f})")
        
        return {
            "status": "executed",
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "proceeds": net_proceeds,
            "pnl": pnl,
            "pnl_percent": pnl_percent,
            "remaining_capital": self.current_capital
        }
    
    def get_portfolio_summary(self) -> Dict:
        """Get current portfolio summary"""
        total_invested = sum(pos['value'] for pos in self.positions.values())
        total_portfolio_value = self.current_capital + total_invested
        
        return {
            "initial_capital": self.initial_capital,
            "current_cash": self.current_capital,
            "invested_amount": total_invested,
            "total_portfolio_value": total_portfolio_value,
            "total_return": total_portfolio_value - self.initial_capital,
            "return_percent": ((total_portfolio_value - self.initial_capital) / self.initial_capital) * 100,
            "active_positions": len(self.positions),
            "total_trades": len(self.trade_history)
        }
    
    def save_trading_data(self, filename: str = None):
        """Save trading history to file"""
        if not filename:
            filename = f"paper_trading_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        data = {
            "summary": self.get_portfolio_summary(),
            "positions": self.positions,
            "trade_history": self.trade_history,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        
        logger.info(f"[PAPER] Trading data saved to {filename}")

# Integration with your existing signal generator
def integrate_paper_trading():
    """Show how to integrate with your existing system"""
    return """
# Add this to your WorkingNSE500SignalGenerator class:

def __init__(self, api_client=None, enable_trading=False):
    # ... existing code ...
    
    # Add paper trading
    self.enable_trading = enable_trading
    if enable_trading:
        self.paper_trader = PaperTradingEngine(initial_capital=100000)
        logger.info("[TRADING] Paper trading enabled!")

def execute_cycle(self):
    # ... existing signal generation code ...
    
    # After generating signals, execute trades
    if self.enable_trading and all_signals:
        self._execute_trades(all_signals)
    
    return all_signals

def _execute_trades(self, signals: List[Dict]):
    '''Execute paper trades for generated signals'''
    for signal in signals:
        if signal['confidence'] >= 0.75:  # Only trade high-confidence signals
            try:
                result = self.paper_trader.execute_signal(signal)
                if result['status'] == 'executed':
                    logger.info(f"[TRADE EXECUTED] {result}")
                else:
                    logger.warning(f"[TRADE REJECTED] {result}")
            except Exception as e:
                logger.error(f"[TRADE ERROR] {e}")
    
    # Print portfolio summary every 5 cycles
    if self.cycle_count % 5 == 0:
        summary = self.paper_trader.get_portfolio_summary()
        logger.info(f"[PORTFOLIO] Capital: Rs{summary['current_cash']:,.2f} | "
                   f"Invested: Rs{summary['invested_amount']:,.2f} | "
                   f"Total Return: Rs{summary['total_return']:,.2f} ({summary['return_percent']:+.2f}%)")
"""

if __name__ == "__main__":
    # Test the paper trading engine
    paper_trader = PaperTradingEngine()
    
    # Simulate some signals
    test_signals = [
        {
            'symbol': 'RELIANCE',
            'action': 'BUY',
            'price': 2580.0,
            'confidence': 0.85,
            'strategy': 'RSI'
        },
        {
            'symbol': 'TCS',
            'action': 'BUY',
            'price': 3480.0,
            'confidence': 0.75,
            'strategy': 'MOMENTUM'
        }
    ]
    
    print("[PAPER TRADING TEST]")
    print("=" * 50)
    
    for signal in test_signals:
        result = paper_trader.execute_signal(signal)
        print(f"Signal: {signal}")
        print(f"Result: {result}")
        print("-" * 50)
    
    # Show portfolio
    summary = paper_trader.get_portfolio_summary()
    print(f"Portfolio Summary: {summary}")