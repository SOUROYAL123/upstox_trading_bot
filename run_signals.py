#!/usr/bin/env python3
"""
Simple launcher for NSE500 Signal Generator
"""
from nse500_signal_generator import NSE500SignalGenerator

print("=" * 80)
print("NSE500 SIGNAL GENERATOR")
print("=" * 80)

# Start the application
app = NSE500SignalGenerator()
app.run()