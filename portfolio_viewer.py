#!/usr/bin/env python3
"""
Portfolio Viewer for NSE500 Trading Bot
Author: SOUROYAL123
Date: 2025-08-26 06:24:36 UTC
"""

import json
import glob
from datetime import datetime

def view_portfolio():
    """View latest trading portfolio"""
    
    # Find latest report
    report_files = glob.glob("paper_trading_report_*.json")
    if not report_files:
        print("❌ No trading reports found.")
        print("💡 Run your trading bot first: python nse500_signal_generator.py --mock")
        return
    
    latest_report = max(report_files, key=lambda x: x.split('_')[-1])
    
    with open(latest_report, 'r') as f:
        report = json.load(f)
    
    summary = report['summary']
    positions = report['active_positions']
    trades = report['trade_history']
    
    print("=" * 90)
    print(f"📊 NSE500 PAPER TRADING PORTFOLIO")
    print(f"👤 User: SOUROYAL123")
    print(f"📅 Report Time: {report['generated_at']}")
    print("=" * 90)
    
    # Portfolio Summary
    print(f"\n💰 PORTFOLIO SUMMARY:")
    print(f"Initial Capital:     Rs{summary['initial_capital']:>12,.0f}")
    print(f"Current Cash:        Rs{summary['current_cash']:>12,.0f}")
    print(f"Invested Amount:     Rs{summary['invested_amount']:>12,.0f}")
    print(f"Total Portfolio:     Rs{summary['total_portfolio_value']:>12,.0f}")
    
    return_color = "🟢" if summary['total_return'] >= 0 else "🔴"
    print(f"Total Return:        {return_color} Rs{summary['total_return']:>11,.0f} ({summary['return_percent']:+.2f}%)")
    
    # Trading Stats
    print(f"\n📈 TRADING PERFORMANCE:")
    print(f"Total Trades:        {summary['total_trades']:>12}")
    print(f"Winning Trades:      {summary['winning_trades']:>12}")
    print(f"Losing Trades:       {summary['losing_trades']:>12}")
    print(f"Win Rate:            {summary['win_rate']:>11.1f}%")
    print(f"Active Positions:    {summary['active_positions']:>12}")
    
    # Current Positions
    if positions:
        print(f"\n🎯 CURRENT POSITIONS ({len(positions)}):")
        print(f"{'Symbol':<12} {'Qty':<5} {'Buy Price':<10} {'Invested':<12} {'Stop Loss':<10} {'Duration'}")
        print("-" * 75)
        
        for symbol, pos in positions.items():
            buy_time = datetime.fromisoformat(pos['buy_time'])
            duration = datetime.now() - buy_time
            hours = duration.total_seconds() / 3600
            
            print(f"{symbol:<12} {pos['quantity']:<5} Rs{pos['avg_price']:<9.2f} "
                  f"Rs{pos['invested']:<11,.0f} Rs{pos['stop_loss_price']:<9.2f} {hours:.1f}h")
    else:
        print(f"\n🎯 CURRENT POSITIONS: None (All cash)")
    
    # Recent Trades
    if trades:
        print(f"\n📋 RECENT TRADES (Last 15):")
        print(f"{'Time':<8} {'Symbol':<10} {'Action':<4} {'Qty':<4} {'Price':<9} {'P&L':<12} {'Strategy'}")
        print("-" * 75)
        
        for trade in trades[-15:]:
            time_str = datetime.fromisoformat(trade['timestamp']).strftime('%H:%M')
            pnl_str = f"Rs{trade.get('pnl', 0):,.0f}" if 'pnl' in trade else "-"
            strategy = trade.get('strategy', 'N/A')[:10]
            
            print(f"{time_str:<8} {trade['symbol']:<10} {trade['action']:<4} "
                  f"{trade['quantity']:<4} Rs{trade['price']:<8.2f} {pnl_str:<12} {strategy}")
    
    # Performance by Strategy
    if len(trades) > 3:
        print(f"\n🔍 STRATEGY PERFORMANCE:")
        strategy_stats = {}
        
        for trade in trades:
            if 'pnl' in trade:
                strategy = trade.get('strategy', 'Unknown')
                if strategy not in strategy_stats:
                    strategy_stats[strategy] = {'count': 0, 'pnl': 0, 'wins': 0}
                
                strategy_stats[strategy]['count'] += 1
                strategy_stats[strategy]['pnl'] += trade['pnl']
                if trade['pnl'] > 0:
                    strategy_stats[strategy]['wins'] += 1
        
        for strategy, stats in strategy_stats.items():
            win_rate = (stats['wins'] / stats['count']) * 100 if stats['count'] > 0 else 0
            avg_pnl = stats['pnl'] / stats['count'] if stats['count'] > 0 else 0
            
            print(f"{strategy:<15}: {stats['count']:>2} trades | {win_rate:>5.1f}% wins | Rs{avg_pnl:>7,.0f} avg P&L")
    
    print("\n" + "=" * 90)
    print("💡 Commands:")
    print("   python nse500_signal_generator.py --mock    # Run trading bot")
    print("   python portfolio_viewer.py                  # View this portfolio")

if __name__ == "__main__":
    view_portfolio()