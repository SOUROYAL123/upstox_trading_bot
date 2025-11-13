#!/usr/bin/env python3
"""
Enable mock data mode for testing
"""

import sys
import os
from pathlib import Path

# Add this line to your .env file or config
mock_config = 'MOCK_MODE=True'

# Find config file
config_file = Path.home() / '.upstox' / 'config.env'
if not config_file.parent.exists():
    config_file.parent.mkdir(parents=True)

# Add mock mode setting
with open(config_file, 'a+') as f:
    f.seek(0)
    content = f.read()
    if 'MOCK_MODE' not in content:
        f.write(f'\n{mock_config}\n')

print(f"Mock mode enabled in {config_file}")
print("Restart your application to use mock data")