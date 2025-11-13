#!/usr/bin/env python3
"""
Simple Position Monitor (Windows-safe)
Author: SOUROYAL123
Date: 2025-08-26 07:05:56 UTC
"""

import json
import glob
from datetime import datetime

def monitor_positions():
    """Monitor current position risks"""
    
    # Find latest report
    reports = glob.glob("paper_trading_report_*.json")
    if not reports:
        print("No reports found")
        return
    
    latest = max(reports, key=lambda x: x.split('_')[-1])
    
    with open(latest, 'r') as f:
        report = json.load(f)
    
    positions = report['active_positions']
    summary = report['summary']
    
    print("CURRENT POSITION RISK ANALYSIS")
    print("=" * 60)
    print(f"User: SOUROYAL123")
    print(f"UTC Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    total_at_risk = 0
    
    for symbol, pos in positions.items():
        current_value = pos['invested']
        stop_loss_price = pos['stop_loss_price']
        buy_price = pos['avg_price']
        quantity = pos['quantity']
        
        # Calculate potential loss at stop
        loss_at_stop = quantity * (buy_price - stop_loss_price)
        loss_percent = (loss_at_stop / current_value) * 100
        
        total_at_risk += loss_at_stop
        
        print(f"{symbol:12} | Rs{current_value:>8,.0f} invested | "
              f"Stop: Rs{stop_loss_price:>7.2f} | "
              f"Risk: Rs{loss_at_stop:>6,.0f} ({loss_percent:.1f}%)")
    
    print("-" * 60)
    print(f"{'TOTAL RISK':12} | Rs{total_at_risk:>8,.0f} | "
          f"Portfolio Risk: {(total_at_risk/summary['total_portfolio_value'])*100:.1f}%")
    
    print("\nRisk Assessment:")
    if total_at_risk > 15000:
        print("[HIGH RISK] Consider reducing positions")
    elif total_at_risk > 8000:
        print("[MEDIUM RISK] Monitor closely") 
    else:
        print("[LOW RISK] Positions manageable")
    
    print(f"\nCurrent Status:")
    print(f"Portfolio Value: Rs{summary['total_portfolio_value']:,.0f}")
    print(f"Total Return: Rs{summary['total_return']:,.0f} ({summary['return_percent']:+.2f}%)")
    print(f"Active Positions: {len(positions)}")

if __name__ == "__main__":
    monitor_positions()