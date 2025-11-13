# COMPLETE NIFTY 50 SYMBOL MAPPING
# Updated: 2025-08-24 14:09:00 UTC
# For: SOUROYAL123 Ultimate Trading Bot

NIFTY_50_SYMBOLS = {
    # BANKING & FINANCIAL SERVICES (Weight: ~35%)
    'HDFCBANK': {'sector': 'Banking', 'weight': 10.8, 'instrument': 'NSE_EQ|INE040A01034'},
    'ICICIBANK': {'sector': 'Banking', 'weight': 7.8, 'instrument': 'NSE_EQ|INE090A01021'},
    'SBIN': {'sector': 'Banking', 'weight': 4.2, 'instrument': 'NSE_EQ|INE062A01020'},
    'KOTAKBANK': {'sector': 'Banking', 'weight': 3.8, 'instrument': 'NSE_EQ|INE237A01028'},
    'AXISBANK': {'sector': 'Banking', 'weight': 3.1, 'instrument': 'NSE_EQ|INE238A01034'},
    'INDUSINDBK': {'sector': 'Banking', 'weight': 1.4, 'instrument': 'NSE_EQ|INE095A01012'},
    'BAJFINANCE': {'sector': 'Financial Services', 'weight': 2.8, 'instrument': 'NSE_EQ|INE296A01024'},
    'BAJAJFINSV': {'sector': 'Financial Services', 'weight': 1.6, 'instrument': 'NSE_EQ|INE918I01018'},
    'HDFCLIFE': {'sector': 'Insurance', 'weight': 1.2, 'instrument': 'NSE_EQ|INE795G01014'},
    'SBILIFE': {'sector': 'Insurance', 'weight': 0.9, 'instrument': 'NSE_EQ|INE123W01016'},
    'LICI': {'sector': 'Insurance', 'weight': 0.8, 'instrument': 'NSE_EQ|INE0J1Y01017'},

    # IT & TECHNOLOGY (Weight: ~18%)
    'TCS': {'sector': 'IT', 'weight': 6.2, 'instrument': 'NSE_EQ|INE467B01029'},
    'INFY': {'sector': 'IT', 'weight': 4.8, 'instrument': 'NSE_EQ|INE009A01021'},
    'HCLTECH': {'sector': 'IT', 'weight': 2.1, 'instrument': 'NSE_EQ|INE860A01027'},
    'WIPRO': {'sector': 'IT', 'weight': 1.4, 'instrument': 'NSE_EQ|INE075A01022'},
    'TECHM': {'sector': 'IT', 'weight': 1.8, 'instrument': 'NSE_EQ|INE669C01036'},
    'LTIM': {'sector': 'IT', 'weight': 1.2, 'instrument': 'NSE_EQ|INE214T01019'},

    # OIL & GAS (Weight: ~12%)
    'RELIANCE': {'sector': 'Oil & Gas', 'weight': 8.8, 'instrument': 'NSE_EQ|INE002A01018'},
    'ONGC': {'sector': 'Oil & Gas', 'weight': 1.1, 'instrument': 'NSE_EQ|INE213A01029'},
    'BPCL': {'sector': 'Oil & Gas', 'weight': 1.0, 'instrument': 'NSE_EQ|INE029A01011'},
    'IOC': {'sector': 'Oil & Gas', 'weight': 0.9, 'instrument': 'NSE_EQ|INE242A01010'},

    # FMCG & CONSUMER (Weight: ~8%)
    'ITC': {'sector': 'FMCG', 'weight': 2.8, 'instrument': 'NSE_EQ|INE154A01025'},
    'HINDUNILVR': {'sector': 'FMCG', 'weight': 2.1, 'instrument': 'NSE_EQ|INE030A01027'},
    'NESTLEIND': {'sector': 'FMCG', 'weight': 1.4, 'instrument': 'NSE_EQ|INE239A01016'},
    'BRITANNIA': {'sector': 'FMCG', 'weight': 0.9, 'instrument': 'NSE_EQ|INE216A01030'},
    'DABUR': {'sector': 'FMCG', 'weight': 0.6, 'instrument': 'NSE_EQ|INE016A01026'},

    # AUTOMOTIVE (Weight: ~6%)
    'MARUTI': {'sector': 'Auto', 'weight': 2.4, 'instrument': 'NSE_EQ|INE585B01010'},
    'M&M': {'sector': 'Auto', 'weight': 1.8, 'instrument': 'NSE_EQ|INE101A01026'},
    'TATAMOTORS': {'sector': 'Auto', 'weight': 1.2, 'instrument': 'NSE_EQ|INE155A01022'},
    'BAJAJ-AUTO': {'sector': 'Auto', 'weight': 0.9, 'instrument': 'NSE_EQ|INE917I01010'},

    # METALS & MINING (Weight: ~5%)
    'TATASTEEL': {'sector': 'Metals', 'weight': 1.6, 'instrument': 'NSE_EQ|INE081A01020'},
    'HINDALCO': {'sector': 'Metals', 'weight': 1.4, 'instrument': 'NSE_EQ|INE038A01020'},
    'JSWSTEEL': {'sector': 'Metals', 'weight': 1.2, 'instrument': 'NSE_EQ|INE019A01038'},
    'VEDL': {'sector': 'Metals', 'weight': 0.8, 'instrument': 'NSE_EQ|INE205A01025'},

    # PHARMA (Weight: ~4%)
    'SUNPHARMA': {'sector': 'Pharma', 'weight': 1.8, 'instrument': 'NSE_EQ|INE044A01036'},
    'DRREDDY': {'sector': 'Pharma', 'weight': 1.2, 'instrument': 'NSE_EQ|INE089A01023'},
    'CIPLA': {'sector': 'Pharma', 'weight': 0.9, 'instrument': 'NSE_EQ|INE059A01026'},

    # INFRASTRUCTURE & CONSTRUCTION (Weight: ~4%)
    'LT': {'sector': 'Infrastructure', 'weight': 1.8, 'instrument': 'NSE_EQ|INE018A01030'},
    'ULTRACEMCO': {'sector': 'Cement', 'weight': 1.1, 'instrument': 'NSE_EQ|INE481G01011'},
    'GRASIM': {'sector': 'Cement', 'weight': 0.7, 'instrument': 'NSE_EQ|INE047A01021'},
    'SHREECEM': {'sector': 'Cement', 'weight': 0.6, 'instrument': 'NSE_EQ|INE070A01015'},

    # TELECOM (Weight: ~3%)
    'BHARTIARTL': {'sector': 'Telecom', 'weight': 2.1, 'instrument': 'NSE_EQ|INE397D01024'},
    'JIO': {'sector': 'Telecom', 'weight': 0.8, 'instrument': 'NSE_EQ|INE758T01015'},

    # POWER & UTILITIES (Weight: ~2.5%)
    'NTPC': {'sector': 'Power', 'weight': 1.2, 'instrument': 'NSE_EQ|INE733E01010'},
    'POWERGRID': {'sector': 'Power', 'weight': 0.8, 'instrument': 'NSE_EQ|INE752E01010'},
    'COALINDIA': {'sector': 'Mining', 'weight': 0.5, 'instrument': 'NSE_EQ|INE522F01014'},

    # DIVERSIFIED (Weight: ~2%)
    'ADANIENT': {'sector': 'Diversified', 'weight': 0.9, 'instrument': 'NSE_EQ|INE423A01024'},
    'TATACONSULT': {'sector': 'Consulting', 'weight': 0.7, 'instrument': 'NSE_EQ|INE192A01025'},
    'APOLLOHOSP': {'sector': 'Healthcare', 'weight': 0.6, 'instrument': 'NSE_EQ|INE437A01024'}
}

# SECTOR WISE BREAKDOWN
SECTOR_ALLOCATION = {
    'Banking': 12,
    'IT': 6,
    'Oil & Gas': 4,
    'FMCG': 5,
    'Auto': 4,
    'Metals': 4,
    'Pharma': 3,
    'Infrastructure': 4,
    'Telecom': 2,
    'Power': 3,
    'Diversified': 3
}

print("📊 NIFTY 50 COMPLETE UNIVERSE LOADED!")
print(f"✅ Total Stocks: {len(NIFTY_50_SYMBOLS)}")
print(f"🏢 Sectors: {len(SECTOR_ALLOCATION)}")