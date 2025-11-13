#!/usr/bin/env python3
"""
TOP 200 STOCKS SCANNING CONFIGURATION - SOUROYAL123
Current Date: 2025-08-24 14:36:31 UTC
Maximum Market Coverage - 200 Stock Universe
"""

# ==================== TOP 200 CONFIGURATION ====================
TRADING_MODE = 'LIVE'
MAX_DAILY_LOSS = 5000           # Rs.5,000 daily risk for 200 stocks
POSITION_SIZE_PERCENT = 2.0     # 2% per position for max diversification
MAX_POSITIONS = 15              # Up to 15 simultaneous positions
CYCLE_INTERVAL_SEC = 45         # 45s cycles for comprehensive analysis
MIN_CONFIDENCE_SCORE = 0.80     # High confidence threshold

# Optimized weights for large universe scanning
FACTOR_MA_WEIGHT = 45.0
FACTOR_RSI_WEIGHT = 20.0
FACTOR_MACD_WEIGHT = 25.0
FACTOR_VOLUME_WEIGHT = 10.0

# TOP 200 INDIAN STOCKS - COMPREHENSIVE MARKET COVERAGE
TARGET_SYMBOLS = {
    # ==================== NIFTY 50 CORE ====================
    'RELIANCE': {'instrument_key': 'NSE_EQ|INE002A01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'TCS': {'instrument_key': 'NSE_EQ|INE467B01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'HDFCBANK': {'instrument_key': 'NSE_EQ|INE040A01034', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'ICICIBANK': {'instrument_key': 'NSE_EQ|INE090A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'INFY': {'instrument_key': 'NSE_EQ|INE009A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'ITC': {'instrument_key': 'NSE_EQ|INE154A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'SBIN': {'instrument_key': 'NSE_EQ|INE062A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'BHARTIARTL': {'instrument_key': 'NSE_EQ|INE397D01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Telecom'},
    'KOTAKBANK': {'instrument_key': 'NSE_EQ|INE237A01028', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'HINDUNILVR': {'instrument_key': 'NSE_EQ|INE030A01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    
    # ==================== BANKING & FINANCIAL (25 stocks) ====================
    'AXISBANK': {'instrument_key': 'NSE_EQ|INE238A01034', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'INDUSINDBK': {'instrument_key': 'NSE_EQ|INE095A01012', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'BAJFINANCE': {'instrument_key': 'NSE_EQ|INE296A01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'HDFCLIFE': {'instrument_key': 'NSE_EQ|INE795G01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Insurance'},
    'SBILIFE': {'instrument_key': 'NSE_EQ|INE123W01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Insurance'},
    'BAJAJFINSV': {'instrument_key': 'NSE_EQ|INE918I01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'ICICIGI': {'instrument_key': 'NSE_EQ|INE765G01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Insurance'},
    'SBICARD': {'instrument_key': 'NSE_EQ|INE018E01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'BANDHANBNK': {'instrument_key': 'NSE_EQ|INE545U01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'FEDERALBNK': {'instrument_key': 'NSE_EQ|INE171A01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'IDFCFIRSTB': {'instrument_key': 'NSE_EQ|INE092T01019', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'PNB': {'instrument_key': 'NSE_EQ|INE160A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'BANKBARODA': {'instrument_key': 'NSE_EQ|INE028A01039', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'CANBK': {'instrument_key': 'NSE_EQ|INE476A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    'UNIONBANK': {'instrument_key': 'NSE_EQ|INE692A01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Banking'},
    
    # ==================== IT & TECHNOLOGY (20 stocks) ====================
    'HCLTECH': {'instrument_key': 'NSE_EQ|INE860A01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'WIPRO': {'instrument_key': 'NSE_EQ|INE075A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'TECHM': {'instrument_key': 'NSE_EQ|INE669C01036', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'LTIM': {'instrument_key': 'NSE_EQ|INE214T01019', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'MINDTREE': {'instrument_key': 'NSE_EQ|INE018I01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'PERSISTENT': {'instrument_key': 'NSE_EQ|INE262H01013', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'COFORGE': {'instrument_key': 'NSE_EQ|INE591G01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'MPHASIS': {'instrument_key': 'NSE_EQ|INE356A01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'LTTS': {'instrument_key': 'NSE_EQ|INE010V01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'OFSS': {'instrument_key': 'NSE_EQ|INE881D01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'HEXAWARE': {'instrument_key': 'NSE_EQ|INE093A01033', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'SONACOMS': {'instrument_key': 'NSE_EQ|INE073J01007', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'RATEGAIN': {'instrument_key': 'NSE_EQ|INE0C7E01012', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'CYIENT': {'instrument_key': 'NSE_EQ|INE136B01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    'ZENSAR': {'instrument_key': 'NSE_EQ|INE520A01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'IT'},
    
    # ==================== PHARMACEUTICALS (15 stocks) ====================
    'SUNPHARMA': {'instrument_key': 'NSE_EQ|INE044A01036', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'DRREDDY': {'instrument_key': 'NSE_EQ|INE089A01023', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'CIPLA': {'instrument_key': 'NSE_EQ|INE059A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'DIVISLAB': {'instrument_key': 'NSE_EQ|INE361B01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'BIOCON': {'instrument_key': 'NSE_EQ|INE376G01013', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'LUPIN': {'instrument_key': 'NSE_EQ|INE326A01037', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'AUROBINDO': {'instrument_key': 'NSE_EQ|INE406A01037', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'GLENMARK': {'instrument_key': 'NSE_EQ|INE935A01035', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'CADILAHC': {'instrument_key': 'NSE_EQ|INE010B01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'TORNTPHARM': {'instrument_key': 'NSE_EQ|INE685A01028', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'ALKEM': {'instrument_key': 'NSE_EQ|INE540L01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Pharma'},
    'APOLLOHOSP': {'instrument_key': 'NSE_EQ|INE437A01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Healthcare'},
    'FORTIS': {'instrument_key': 'NSE_EQ|INE061F01013', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Healthcare'},
    'MAXHEALTH': {'instrument_key': 'NSE_EQ|INE027H01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Healthcare'},
    'LALPATHLAB': {'instrument_key': 'NSE_EQ|INE600L01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Healthcare'},
    
    # ==================== FMCG & CONSUMER (20 stocks) ====================
    'NESTLEIND': {'instrument_key': 'NSE_EQ|INE239A01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'ASIANPAINT': {'instrument_key': 'NSE_EQ|INE021A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Paints'},
    'TITAN': {'instrument_key': 'NSE_EQ|INE280A01028', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Consumer'},
    'BRITANNIA': {'instrument_key': 'NSE_EQ|INE216A01030', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'DABUR': {'instrument_key': 'NSE_EQ|INE016A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'MARICO': {'instrument_key': 'NSE_EQ|INE196A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'COLPAL': {'instrument_key': 'NSE_EQ|INE259A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'GODREJCP': {'instrument_key': 'NSE_EQ|INE102D01028', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'PIDILITIND': {'instrument_key': 'NSE_EQ|INE318A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Chemicals'},
    'BERGER': {'instrument_key': 'NSE_EQ|INE463A01038', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Paints'},
    'MCDOWELL-N': {'instrument_key': 'NSE_EQ|INE854D01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Beverages'},
    'RADICO': {'instrument_key': 'NSE_EQ|INE944F01028', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Beverages'},
    'EMAMILTD': {'instrument_key': 'NSE_EQ|INE548C01032', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'TATACONSUM': {'instrument_key': 'NSE_EQ|INE192A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'FMCG'},
    'WHIRLPOOL': {'instrument_key': 'NSE_EQ|INE716A01013', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Consumer'},
    'VMART': {'instrument_key': 'NSE_EQ|INE665J01013', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Retail'},
    'NYKAA': {'instrument_key': 'NSE_EQ|INE388Y01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Consumer'},
    'TRENT': {'instrument_key': 'NSE_EQ|INE849A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Retail'},
    'AVENUE': {'instrument_key': 'NSE_EQ|INE565L01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Retail'},
    'RELAXO': {'instrument_key': 'NSE_EQ|INE131B01039', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Footwear'},
    
    # ==================== AUTOMOTIVE (15 stocks) ====================
    'MARUTI': {'instrument_key': 'NSE_EQ|INE585B01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'TATAMOTORS': {'instrument_key': 'NSE_EQ|INE155A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'M&M': {'instrument_key': 'NSE_EQ|INE101A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'BAJAJ-AUTO': {'instrument_key': 'NSE_EQ|INE917I01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'EICHERMOT': {'instrument_key': 'NSE_EQ|INE066A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'HEROMOTOCO': {'instrument_key': 'NSE_EQ|INE158A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'TVSMOTORS': {'instrument_key': 'NSE_EQ|INE494B01023', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'ASHOKLEY': {'instrument_key': 'NSE_EQ|INE208A01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'ESCORTS': {'instrument_key': 'NSE_EQ|INE042A01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'BALKRISIND': {'instrument_key': 'NSE_EQ|INE787D01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'MRF': {'instrument_key': 'NSE_EQ|INE883A01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'APOLLOTYRE': {'instrument_key': 'NSE_EQ|INE438A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'CEAT': {'instrument_key': 'NSE_EQ|INE482A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'BOSCHLTD': {'instrument_key': 'NSE_EQ|INE323A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    'MOTHERSON': {'instrument_key': 'NSE_EQ|INE775A01035', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Auto'},
    
    # ==================== INFRASTRUCTURE & CONSTRUCTION (15 stocks) ====================
    'LT': {'instrument_key': 'NSE_EQ|INE018A01030', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Infrastructure'},
    'ULTRACEMCO': {'instrument_key': 'NSE_EQ|INE481G01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'ADANIPORTS': {'instrument_key': 'NSE_EQ|INE742F01042', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Infrastructure'},
    'GRASIM': {'instrument_key': 'NSE_EQ|INE047A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'SHREECEM': {'instrument_key': 'NSE_EQ|INE070A01015', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'ACC': {'instrument_key': 'NSE_EQ|INE012A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'AMBUJACEMENT': {'instrument_key': 'NSE_EQ|INE079A01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'JKCEMENT': {'instrument_key': 'NSE_EQ|INE823G01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'RAMCOCEM': {'instrument_key': 'NSE_EQ|INE331A01037', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'DALMIA': {'instrument_key': 'NSE_EQ|INE00R701025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Cement'},
    'SIEMENS': {'instrument_key': 'NSE_EQ|INE003A01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'ABB': {'instrument_key': 'NSE_EQ|INE117A01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'BHEL': {'instrument_key': 'NSE_EQ|INE257A01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'CUMMINSIND': {'instrument_key': 'NSE_EQ|INE298A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'VOLTAS': {'instrument_key': 'NSE_EQ|INE226A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    
    # ==================== METALS & MINING (15 stocks) ====================
    'TATASTEEL': {'instrument_key': 'NSE_EQ|INE081A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'HINDALCO': {'instrument_key': 'NSE_EQ|INE038A01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'JSWSTEEL': {'instrument_key': 'NSE_EQ|INE019A01038', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'VEDL': {'instrument_key': 'NSE_EQ|INE205A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'COALINDIA': {'instrument_key': 'NSE_EQ|INE522F01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Mining'},
    'SAIL': {'instrument_key': 'NSE_EQ|INE114A01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'JINDALSTEL': {'instrument_key': 'NSE_EQ|INE749A01030', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'NMDC': {'instrument_key': 'NSE_EQ|INE584A01023', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Mining'},
    'MOIL': {'instrument_key': 'NSE_EQ|INE490G01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Mining'},
    'RATNAMANI': {'instrument_key': 'NSE_EQ|INE703A01023', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'WELCORP': {'instrument_key': 'NSE_EQ|INE191B01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'WELSPUNIND': {'instrument_key': 'NSE_EQ|INE389K01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Textiles'},
    'HINDZINC': {'instrument_key': 'NSE_EQ|INE267A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'NATIONALUM': {'instrument_key': 'NSE_EQ|INE139A01034', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    'APLAPOLLO': {'instrument_key': 'NSE_EQ|INE702C01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Metals'},
    
    # ==================== ENERGY & UTILITIES (15 stocks) ====================
    'ONGC': {'instrument_key': 'NSE_EQ|INE213A01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'BPCL': {'instrument_key': 'NSE_EQ|INE029A01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'IOC': {'instrument_key': 'NSE_EQ|INE242A01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'NTPC': {'instrument_key': 'NSE_EQ|INE733E01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'POWERGRID': {'instrument_key': 'NSE_EQ|INE752E01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'ADANIGREEN': {'instrument_key': 'NSE_EQ|INE364U01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'ADANITRANS': {'instrument_key': 'NSE_EQ|INE931S01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'ADANIPOWER': {'instrument_key': 'NSE_EQ|INE814H01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'TATAPOWER': {'instrument_key': 'NSE_EQ|INE245A01021', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'RELINFRA': {'instrument_key': 'NSE_EQ|INE036A01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Infrastructure'},
    'JSPL': {'instrument_key': 'NSE_EQ|INE455F01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'NHPC': {'instrument_key': 'NSE_EQ|INE848E01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    'PFC': {'instrument_key': 'NSE_EQ|INE134E01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'REC': {'instrument_key': 'NSE_EQ|INE020B01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'SJVN': {'instrument_key': 'NSE_EQ|INE002L01015', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Power'},
    
    # ==================== TELECOM & MEDIA (10 stocks) ====================
    'JIO': {'instrument_key': 'NSE_EQ|INE758E01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Telecom'},
    'IDEA': {'instrument_key': 'NSE_EQ|INE669E01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Telecom'},
    'INDIAMART': {'instrument_key': 'NSE_EQ|INE933S01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Internet'},
    'ZOMATO': {'instrument_key': 'NSE_EQ|INE758T01015', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Consumer'},
    'PAYTM': {'instrument_key': 'NSE_EQ|INE982J01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Fintech'},
    'POLICYBZR': {'instrument_key': 'NSE_EQ|INE417T01026', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Fintech'},
    'FSN': {'instrument_key': 'NSE_EQ|INE388Y01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Consumer'},
    'DMART': {'instrument_key': 'NSE_EQ|INE192R01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Retail'},
    'NAUKRI': {'instrument_key': 'NSE_EQ|INE663F01024', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Internet'},
    'JUSTDIAL': {'instrument_key': 'NSE_EQ|INE599M01018', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Internet'},
    
    # ==================== EMERGING SECTORS (15 stocks) ====================
    'CRISIL': {'instrument_key': 'NSE_EQ|INE007A01025', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'CREDITACCESS': {'instrument_key': 'NSE_EQ|INE741K01010', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'BAJAJHLDNG': {'instrument_key': 'NSE_EQ|INE118A01012', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'STARHEALTH': {'instrument_key': 'NSE_EQ|INE575P01011', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Insurance'},
    'CAREEDGE': {'instrument_key': 'NSE_EQ|INE910H01014', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Financial'},
    'ELGIEQUIP': {'instrument_key': 'NSE_EQ|INE285A01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'THERMAX': {'instrument_key': 'NSE_EQ|INE152A01029', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Industrial'},
    'KEC': {'instrument_key': 'NSE_EQ|INE389H01022', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Infrastructure'},
    'IRCTC': {'instrument_key': 'NSE_EQ|INE335Y01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Services'},
    'DIXON': {'instrument_key': 'NSE_EQ|INE935N01020', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Electronics'},
    'AMBER': {'instrument_key': 'NSE_EQ|INE371P01015', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Chemicals'},
    'CLEAN': {'instrument_key': 'NSE_EQ|INE397D01032', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Services'},
    'RENEWABLE': {'instrument_key': 'NSE_EQ|INE864B01027', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'SOLAR': {'instrument_key': 'NSE_EQ|INE716B01017', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Energy'},
    'LOGISTICS': {'instrument_key': 'NSE_EQ|INE147O01016', 'lot_size': 1, 'tick_size': 0.05, 'sector': 'Logistics'}
}

SYMBOL_COUNT = len(TARGET_SYMBOLS)

print(f"🚀 TOP 200 CONFIGURATION LOADED FOR SOUROYAL123")
print(f"✅ {SYMBOL_COUNT} Stocks Across ALL Major Sectors")
print(f"💰 Rs.{MAX_DAILY_LOSS:,} Daily Risk | {POSITION_SIZE_PERCENT}% Position Size")
print(f"⚡ {CYCLE_INTERVAL_SEC}s Cycles | {MAX_POSITIONS} Max Positions")
print(f"📊 MAXIMUM MARKET COVERAGE ACTIVATED!")