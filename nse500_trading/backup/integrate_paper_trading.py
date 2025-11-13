#!/usr/bin/env python3
"""
Paper Trading Integration for NSE500 Signal Generator
Author: SOUROYAL123
Date: 2025-08-26 06:11:04 UTC
"""

import re
import json
from datetime import datetime

def add_paper_trading_to_system():
    """Add complete paper trading functionality to existing system"""
    
    print("🎯 Integrating Paper Trading System...")
    print(f"User: SOUROYAL123")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # Read current system
    with open('nse500_signal_generator.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    backup_file = f"nse500_signal_generator_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
    with open(backup_file, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Backup created: {backup_file}")
    
    # Add Paper Trading Engine class
    paper_trading_class = '''
# ==============================================================================
# PAPER TRADING ENGINE
# ==============================================================================

class PaperTradingEngine:
    """Complete Paper Trading Engine for NSE500 Signals"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.current_cash = initial_capital
        self.positions = {}  # symbol -> {'quantity': int, 'avg_price': float, 'invested': float}
        self.trade_history = []
        self.daily_pnl = []
        
        # Risk Management Settings
        self.max_position_size = 0.10  # Max 10% of capital per position
        self.max_positions = 8  # Maximum 8 concurrent positions
        self.min_confidence = 0.70  # Minimum 70% confidence to trade
        self.transaction_cost = 0.0025  # 0.25% transaction cost (realistic for India)
        self.stop_loss_percent = 0.08  # 8% stop loss
        
        # Trading Statistics
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0.0
        
        logger.info(f"[PAPER TRADING] Initialized with Rs{initial_capital:,.0f} capital")
        logger.info(f"[PAPER TRADING] Risk Settings: Max Position: {self.max_position_size:.1%}, "
                   f"Stop Loss: {self.stop_loss_percent:.1%}, Min Confidence: {self.min_confidence:.0%}")
    
    def can_place_trade(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Check if trade can be placed based on risk management rules"""
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        confidence = signal['confidence']
        
        # Check confidence threshold
        if confidence < self.min_confidence:
            return {"allowed": False, "reason": f"Confidence {confidence:.1%} below minimum {self.min_confidence:.0%}"}
        
        # Check for BUY orders
        if action == "BUY":
            # Check maximum positions limit
            if len(self.positions) >= self.max_positions:
                return {"allowed": False, "reason": f"Maximum positions limit ({self.max_positions}) reached"}
            
            # Check if we already have position in this symbol
            if symbol in self.positions:
                return {"allowed": False, "reason": f"Already holding position in {symbol}"}
            
            # Calculate position size
            max_investment = self.current_cash * self.max_position_size
            confidence_factor = min(confidence / 0.85, 1.0)  # Scale down if confidence < 85%
            investment_amount = max_investment * confidence_factor
            
            # Check minimum investment (at least 1000 Rs)
            if investment_amount < 1000:
                return {"allowed": False, "reason": "Investment amount too small (< Rs 1000)"}
            
            # Check if we have enough cash
            total_cost = investment_amount * (1 + self.transaction_cost)
            if total_cost > self.current_cash:
                return {"allowed": False, "reason": "Insufficient cash"}
            
            quantity = int(investment_amount / price)
            if quantity == 0:
                return {"allowed": False, "reason": "Cannot afford even 1 share"}
            
            return {
                "allowed": True,
                "investment_amount": investment_amount,
                "quantity": quantity,
                "total_cost": total_cost
            }
        
        # Check for SELL orders
        elif action == "SELL":
            if symbol not in self.positions:
                return {"allowed": False, "reason": f"No position to sell in {symbol}"}
            
            return {"allowed": True, "position": self.positions[symbol]}
        
        return {"allowed": False, "reason": "Invalid action"}
    
    def execute_trade(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a paper trade based on signal"""
        trade_check = self.can_place_trade(signal)
        
        if not trade_check["allowed"]:
            return {
                "status": "REJECTED",
                "reason": trade_check["reason"],
                "symbol": signal['symbol'],
                "action": signal['action']
            }
        
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        timestamp = datetime.now()
        
        if action == "BUY":
            return self._execute_buy(symbol, price, signal, trade_check, timestamp)
        elif action == "SELL":
            return self._execute_sell(symbol, price, signal, trade_check, timestamp)
    
    def _execute_buy(self, symbol: str, price: float, signal: Dict, trade_check: Dict, timestamp: datetime) -> Dict:
        """Execute BUY order"""
        quantity = trade_check["quantity"]
        total_cost = trade_check["total_cost"]
        
        # Update cash
        self.current_cash -= total_cost
        
        # Create position
        investment = quantity * price
        self.positions[symbol] = {
            'quantity': quantity,
            'avg_price': price,
            'invested': investment,
            'buy_time': timestamp.isoformat(),
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'stop_loss_price': price * (1 - self.stop_loss_percent)
        }
        
        # Record trade
        trade_record = {
            'id': len(self.trade_history) + 1,
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'BUY',
            'quantity': quantity,
            'price': price,
            'total_cost': total_cost,
            'transaction_cost': total_cost - investment,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'cash_after': self.current_cash
        }
        self.trade_history.append(trade_record)
        self.total_trades += 1
        
        logger.info(f"[PAPER BUY] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{total_cost:,.0f} "
                   f"| Strategy: {signal.get('strategy')} | Cash: Rs{self.current_cash:,.0f}")
        
        return {
            "status": "EXECUTED",
            "action": "BUY",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "total_cost": total_cost,
            "remaining_cash": self.current_cash,
            "stop_loss": self.positions[symbol]['stop_loss_price']
        }
    
    def _execute_sell(self, symbol: str, price: float, signal: Dict, trade_check: Dict, timestamp: datetime) -> Dict:
        """Execute SELL order"""
        position = trade_check["position"]
        quantity = position['quantity']
        buy_price = position['avg_price']
        
        # Calculate proceeds
        gross_proceeds = quantity * price
        net_proceeds = gross_proceeds * (1 - self.transaction_cost)
        
        # Calculate P&L
        total_cost = position['invested'] * (1 + self.transaction_cost)  # Include buy transaction cost
        pnl = net_proceeds - total_cost
        pnl_percent = (pnl / total_cost) * 100
        
        # Update cash and remove position
        self.current_cash += net_proceeds
        hold_duration = (timestamp - datetime.fromisoformat(position['buy_time'])).total_seconds() / 3600  # hours
        del self.positions[symbol]
        
        # Update statistics
        self.total_pnl += pnl
        if pnl > 0:
            self.winning_trades += 1
        else:
            self.losing_trades += 1
        
        # Record trade
        trade_record = {
            'id': len(self.trade_history) + 1,
            'timestamp': timestamp.isoformat(),
            'symbol': symbol,
            'action': 'SELL',
            'quantity': quantity,
            'price': price,
            'buy_price': buy_price,
            'net_proceeds': net_proceeds,
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'hold_duration_hours': hold_duration,
            'strategy': signal.get('strategy', 'Unknown'),
            'confidence': signal.get('confidence', 0),
            'cash_after': self.current_cash
        }
        self.trade_history.append(trade_record)
        self.total_trades += 1
        
        pnl_icon = "[PROFIT]" if pnl > 0 else "[LOSS]"
        logger.info(f"[PAPER SELL] {symbol}: {quantity} shares @ Rs{price:.2f} = Rs{net_proceeds:,.0f} "
                   f"{pnl_icon} Rs{pnl:,.0f} ({pnl_percent:+.1f}%) | Hold: {hold_duration:.1f}h | Cash: Rs{self.current_cash:,.0f}")
        
        return {
            "status": "EXECUTED",
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "pnl": pnl,
            "pnl_percent": pnl_percent,
            "remaining_cash": self.current_cash
        }
    
    def check_stop_losses(self, current_prices: Dict[str, float]) -> List[Dict]:
        """Check and execute stop losses"""
        stop_loss_trades = []
        
        for symbol, position in list(self.positions.items()):
            current_price = current_prices.get(symbol)
            if current_price and current_price <= position['stop_loss_price']:
                # Create stop loss signal
                stop_loss_signal = {
                    'symbol': symbol,
                    'action': 'SELL',
                    'price': current_price,
                    'strategy': 'STOP_LOSS',
                    'confidence': 1.0
                }
                
                # Execute stop loss
                result = self.execute_trade(stop_loss_signal)
                if result['status'] == 'EXECUTED':
                    stop_loss_trades.append(result)
                    logger.warning(f"[STOP LOSS] {symbol} sold at Rs{current_price:.2f} "
                                 f"(Stop: Rs{position['stop_loss_price']:.2f})")
        
        return stop_loss_trades
    
    def get_portfolio_summary(self) -> Dict:
        """Get comprehensive portfolio summary"""
        # Calculate current portfolio value
        total_invested = sum(pos['invested'] for pos in self.positions.values())
        total_portfolio_value = self.current_cash + total_invested
        
        # Calculate returns
        total_return = total_portfolio_value - self.initial_capital
        return_percent = (total_return / self.initial_capital) * 100
        
        # Trading statistics
        win_rate = (self.winning_trades / max(self.total_trades, 1)) * 100
        avg_win = sum(t['pnl'] for t in self.trade_history if t.get('pnl', 0) > 0) / max(self.winning_trades, 1)
        avg_loss = sum(t['pnl'] for t in self.trade_history if t.get('pnl', 0) < 0) / max(self.losing_trades, 1)
        
        return {
            "initial_capital": self.initial_capital,
            "current_cash": self.current_cash,
            "invested_amount": total_invested,
            "total_portfolio_value": total_portfolio_value,
            "total_return": total_return,
            "return_percent": return_percent,
            "active_positions": len(self.positions),
            "total_trades": self.total_trades,
            "winning_trades": self.winning_trades,
            "losing_trades": self.losing_trades,
            "win_rate": win_rate,
            "avg_win": avg_win if self.winning_trades > 0 else 0,
            "avg_loss": avg_loss if self.losing_trades > 0 else 0,
            "profit_factor": abs(avg_win / avg_loss) if avg_loss != 0 else float('inf')
        }
    
    def save_trading_report(self):
        """Save comprehensive trading report"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "user": "SOUROYAL123",
            "summary": self.get_portfolio_summary(),
            "active_positions": self.positions,
            "trade_history": self.trade_history,
            "settings": {
                "initial_capital": self.initial_capital,
                "max_position_size": self.max_position_size,
                "max_positions": self.max_positions,
                "min_confidence": self.min_confidence,
                "transaction_cost": self.transaction_cost,
                "stop_loss_percent": self.stop_loss_percent
            }
        }
        
        filename = f"paper_trading_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        logger.info(f"[REPORT] Trading report saved: {filename}")
        return filename

'''
    
    # Insert paper trading class before the WorkingNSE500SignalGenerator class
    content = content.replace(
        '# ==============================================================================\n# MAIN APPLICATION\n# ==============================================================================',
        paper_trading_class + '\n# ==============================================================================\n# MAIN APPLICATION\n# =============================================================================='
    )
    
    # Modify the WorkingNSE500SignalGenerator __init__ method
    init_pattern = r'(def __init__\(self, api_client=None\):.*?logger\.info\(f"\[READY\] Signal Generator ready!"\))'
    
    enhanced_init = r'''\1
        
        # Initialize Paper Trading Engine
        self.enable_paper_trading = True  # Set to False to disable trading
        if self.enable_paper_trading:
            self.paper_trader = PaperTradingEngine(initial_capital=100000)  # Rs 1 Lakh
            logger.info(f"[PAPER TRADING] Enabled with Rs 1,00,000 starting capital")'''
    
    content = re.sub(init_pattern, enhanced_init, content, flags=re.DOTALL)
    
    # Add trading execution to execute_cycle method
    cycle_pattern = r'(# Strategy performance.*?for strategy_stat in stats\[\'strategies\'\]:.*?logger\.info\(f"  {strategy_stat\[\'name\'\]}: {strategy_stat\[\'signals\'\]} signals"\))'
    
    enhanced_cycle = r'''\1
            
            # Execute Paper Trades
            if self.enable_paper_trading and len(all_signals) > 0:
                self._execute_paper_trades(all_signals, symbols_data)'''
    
    content = re.sub(cycle_pattern, enhanced_cycle, content, flags=re.DOTALL)
    
    # Add the paper trading execution method
    method_to_add = '''
    def _execute_paper_trades(self, signals: List[Dict], symbols_data: List):
        """Execute paper trades and manage portfolio"""
        try:
            # Create current price mapping for stop loss checks
            current_prices = {}
            for symbol, data in symbols_data:
                if symbol in [s['symbol'] for s in signals]:
                    market_data = self.api_client.get_market_data(data.get('instrument_key', ''))
                    if market_data:
                        current_prices[symbol] = market_data['last_price']
            
            # Check stop losses first
            stop_losses = self.paper_trader.check_stop_losses(current_prices)
            if stop_losses:
                logger.info(f"[STOP LOSS] Executed {len(stop_losses)} stop loss orders")
            
            # Filter signals for trading (only high confidence)
            tradeable_signals = [s for s in signals if s['confidence'] >= self.paper_trader.min_confidence]
            
            if tradeable_signals:
                logger.info(f"[TRADING] Processing {len(tradeable_signals)} high-confidence signals")
                
                executed_trades = 0
                rejected_trades = 0
                
                for signal in tradeable_signals:
                    result = self.paper_trader.execute_trade(signal)
                    
                    if result['status'] == 'EXECUTED':
                        executed_trades += 1
                    else:
                        rejected_trades += 1
                        logger.debug(f"[REJECTED] {signal['symbol']} {signal['action']}: {result['reason']}")
                
                if executed_trades > 0:
                    logger.info(f"[TRADING SUMMARY] Executed: {executed_trades}, Rejected: {rejected_trades}")
            
            # Portfolio status every 3 cycles
            if self.cycle_count % 3 == 0:
                self._log_portfolio_status()
                
            # Save report every 20 cycles
            if self.cycle_count % 20 == 0:
                self.paper_trader.save_trading_report()
                
        except Exception as e:
            logger.error(f"[TRADING ERROR] Paper trading execution failed: {e}")
    
    def _log_portfolio_status(self):
        """Log current portfolio status"""
        try:
            summary = self.paper_trader.get_portfolio_summary()
            
            logger.info("[PORTFOLIO STATUS]")
            logger.info(f"  Cash: Rs{summary['current_cash']:,.0f} | "
                       f"Invested: Rs{summary['invested_amount']:,.0f} | "
                       f"Total Value: Rs{summary['total_portfolio_value']:,.0f}")
            logger.info(f"  Return: Rs{summary['total_return']:,.0f} ({summary['return_percent']:+.2f}%) | "
                       f"Positions: {summary['active_positions']} | "
                       f"Trades: {summary['total_trades']}")
            
            if summary['total_trades'] > 0:
                logger.info(f"  Win Rate: {summary['win_rate']:.1f}% | "
                           f"Avg Win: Rs{summary['avg_win']:,.0f} | "
                           f"Avg Loss: Rs{summary['avg_loss']:,.0f}")
            
            # Show active positions
            if self.paper_trader.positions:
                logger.info("  Active Positions:")
                for symbol, pos in self.paper_trader.positions.items():
                    hold_hours = (datetime.now() - datetime.fromisoformat(pos['buy_time'])).total_seconds() / 3600
                    logger.info(f"    {symbol}: {pos['quantity']} shares @ Rs{pos['avg_price']:.2f} "
                               f"(Hold: {hold_hours:.1f}h, Stop: Rs{pos['stop_loss_price']:.2f})")
                    
        except Exception as e:
            logger.error(f"[PORTFOLIO ERROR] Failed to log portfolio status: {e}")
'''
    
    # Add the new methods before the run method
    run_pattern = r'(    def run\(self\):)'
    content = re.sub(run_pattern, method_to_add + '\n\1', content)
    
    # Write the enhanced file
    with open('nse500_signal_generator.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Paper Trading Integration Complete!")
    print("\n📊 Features Added:")
    print("  ✅ Complete Paper Trading Engine")
    print("  ✅ Risk Management (10% max position, 8% stop loss)")
    print("  ✅ Portfolio tracking with P&L")
    print("  ✅ Automatic stop loss execution")
    print("  ✅ Trading statistics and win rate")
    print("  ✅ Detailed trading reports")
    print("  ✅ Rs 1,00,000 starting capital")
    print("\n🎯 Trading Rules:")
    print("  - Only trades signals with 70%+ confidence")
    print("  - Maximum 8 concurrent positions")
    print("  - Maximum 10% of capital per position")
    print("  - Automatic 8% stop loss on all positions")
    print("  - 0.25% transaction cost (realistic)")
    print("\nRun your bot now: python nse500_signal_generator.py --mock")

if __name__ == "__main__":
    add_paper_trading_to_system()