#!/usr/bin/env python3
"""
Add Paper Trading to your existing NSE500 Signal Generator
"""

def integrate_with_existing_system():
    print("Adding paper trading integration to your existing system...")
    
    # Read your current file
    with open('nse500_signal_generator.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add the paper trading import at the top
    paper_trading_import = """
# Paper Trading Module
class PaperTradingEngine:
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}
        self.trade_history = []
        logger.info(f"[PAPER TRADING] Initialized with Rs{initial_capital:,.2f}")
    
    def execute_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        symbol = signal['symbol']
        action = signal['action']
        price = signal['price']
        confidence = signal['confidence']
        
        if action == "BUY" and confidence >= 0.75:
            investment = min(5000, self.current_capital * 0.05)  # Max 5k or 5% of capital
            if investment >= 1000:  # Minimum investment
                quantity = int(investment / price)
                cost = quantity * price * 1.001  # Including 0.1% transaction cost
                
                if cost <= self.current_capital:
                    self.current_capital -= cost
                    if symbol in self.positions:
                        self.positions[symbol]['quantity'] += quantity
                    else:
                        self.positions[symbol] = {'quantity': quantity, 'buy_price': price}
                    
                    logger.info(f"[PAPER BUY] {symbol}: {quantity} shares @ Rs{price:.2f} (Remaining: Rs{self.current_capital:,.2f})")
                    return {"status": "executed", "action": "BUY", "quantity": quantity}
        
        elif action == "SELL" and symbol in self.positions and confidence >= 0.75:
            pos = self.positions[symbol]
            quantity = pos['quantity']
            proceeds = quantity * price * 0.999  # After transaction cost
            pnl = proceeds - (quantity * pos['buy_price'])
            
            self.current_capital += proceeds
            del self.positions[symbol]
            
            logger.info(f"[PAPER SELL] {symbol}: {quantity} shares @ Rs{price:.2f} | P&L: Rs{pnl:,.2f} (Total: Rs{self.current_capital:,.2f})")
            return {"status": "executed", "action": "SELL", "pnl": pnl}
        
        return {"status": "rejected"}

"""
    
    # Add paper trading to the WorkingNSE500SignalGenerator class
    # Find the __init__ method and add paper trading initialization
    init_pattern = r'(def __init__\(self, api_client=None\):.*?logger\.info\(f"\[READY\] Signal Generator ready!"\))'
    
    enhanced_init = r'''\1
        
        # Initialize Paper Trading
        self.paper_trader = PaperTradingEngine(initial_capital=100000)  # 1 Lakh starting capital'''
    
    content = re.sub(init_pattern, enhanced_init, content, flags=re.DOTALL)
    
    # Add trading execution to the execute_cycle method
    cycle_pattern = r'(logger\.info\(f"\[PERFORMANCE\] Strategy Stats:"\).*?for strategy_stat in stats\[\'strategies\'\]:.*?logger\.info\(f"  {strategy_stat\[\'name\'\]}: {strategy_stat\[\'signals\'\]} signals"\))'
    
    enhanced_cycle = r'''\1
            
            # Execute Paper Trades for high-confidence signals
            high_confidence_signals = [s for s in all_signals if s['confidence'] >= 0.75]
            if high_confidence_signals:
                logger.info(f"[TRADING] Executing {len(high_confidence_signals)} high-confidence signals")
                for signal in high_confidence_signals:
                    result = self.paper_trader.execute_signal(signal)
                    if result['status'] == 'executed':
                        logger.info(f"[TRADE] {result}")
                
                # Portfolio summary every 5 cycles
                if self.cycle_count % 5 == 0:
                    capital = self.paper_trader.current_capital
                    positions = len(self.paper_trader.positions)
                    logger.info(f"[PORTFOLIO] Cash: Rs{capital:,.2f} | Active Positions: {positions}")'''
    
    content = re.sub(cycle_pattern, enhanced_cycle, content, flags=re.DOTALL)
    
    # Add the paper trading class before the main WorkingNSE500SignalGenerator class
    content = content.replace('class WorkingNSE500SignalGenerator:', paper_trading_import + '\n\nclass WorkingNSE500SignalGenerator:')
    
    # Write the enhanced file
    with open('nse500_signal_generator.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Paper trading integrated!")
    print("Now your system will:")
    print("  - Execute paper trades for signals with 75%+ confidence")
    print("  - Track P&L and portfolio performance")
    print("  - Show trading results in real-time")
    print("  - Start with Rs 1,00,000 virtual capital")

if __name__ == "__main__":
    integrate_with_existing_system()