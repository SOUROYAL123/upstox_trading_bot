#!/usr/bin/env python3

import sys
import os
import time
from datetime import datetime
from config.settings import Config
from api.upstox_client import UpstoxClient
from api.zerodha_client import ZerodhaClient
from strategies.technical_strategy import TechnicalStrategy
from execution.order_manager import OrderManager
from execution.trade_executor import TradeExecutor
from utils.logger import setup_logger

def main():
    setup_logger()
    print("🚀 Starting Live Trading Bot...")

    # Load configuration
    config = Config()
    print("✅ Configuration loaded.")

    # Initialize API clients
    upstox_client = UpstoxClient(config)
    zerodha_client = ZerodhaClient(config)
    print("✅ API clients initialized.")

    # Initialize trading strategy
    strategy = TechnicalStrategy(config)
    print("✅ Trading strategy initialized.")

    # Initialize order manager and trade executor
    order_manager = OrderManager()
    trade_executor = TradeExecutor(upstox_client, zerodha_client, order_manager)
    print("✅ Execution components initialized.")

    try:
        while True:
            print(f"\n🔄 Starting trading cycle at {datetime.now().strftime('%H:%M:%S')}")

            # Fetch market data and generate signals
            market_data = upstox_client.get_market_data()
            signals = strategy.generate_signals(market_data)

            # Execute trades based on signals
            for signal in signals:
                trade_executor.execute_trade(signal)

            print("✅ Trading cycle completed.")
            time.sleep(config.cycle_interval_sec)

    except KeyboardInterrupt:
        print("\n🛑 Stopping Live Trading Bot...")
        sys.exit(0)

if __name__ == "__main__":
    main()