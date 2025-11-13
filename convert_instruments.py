import gzip
import json
import csv

# Path to the downloaded .gz file
gz_file = "NSE.json.gz"
output_csv = "instruments.csv"

print("🔄 Decompressing and converting instruments file...")

# Step 1: Decompress and load JSON
with gzip.open(gz_file, 'rt', encoding='utf-8') as f:
    instruments = json.load(f)

print(f"✅ Loaded {len(instruments)} instruments")

# Step 2: Filter only NSE Equities (EQ type)
nse_equities = [
    inst for inst in instruments 
    if inst.get('segment') == 'NSE_EQ' 
    and inst.get('instrument_type') == 'EQ'
]

print(f"📊 Found {len(nse_equities)} NSE equity instruments")

# Step 3: Write to CSV with trading_symbol and instrument_key
with open(output_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    
    # Write header
    writer.writerow(['trading_symbol', 'instrument_key'])
    
    # Write data
    for inst in nse_equities:
        writer.writerow([
            inst.get('trading_symbol', ''),
            inst.get('instrument_key', '')
        ])

print(f"✅ CSV created: {output_csv}")
print(f"📝 Sample entries:")

# Display first 10 entries
with open(output_csv, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader):
        if i < 10:
            print(f"   {row['trading_symbol']:<20} → {row['instrument_key']}")
        else:
            break

print("\n🎯 Ready to use with your trading bot!")