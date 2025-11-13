import json
from pathlib import Path

# Sample of updated instrument keys (get the full list from Upstox documentation)
updated_symbols = {
    "RELIANCE": {"instrument_key": "NSE_EQ|INE002A01018", "sector": "Energy", "full_name": "Reliance Industries Ltd"},
    "TCS": {"instrument_key": "NSE_EQ|INE467B01029", "sector": "IT", "full_name": "Tata Consultancy Services Ltd"},
    # Add more symbols as needed
}

# Save to file
symbols_file = Path("data/symbols/nse500_symbols.json")
symbols_file.parent.mkdir(exist_ok=True, parents=True)

with open(symbols_file, "w") as f:
    json.dump(updated_symbols, f, indent=4)

print(f"Updated {len(updated_symbols)} symbols")