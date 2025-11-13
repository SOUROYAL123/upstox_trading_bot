#!/usr/bin/env python3
"""
Live Market Scanner for NSE 500 stocks
Provides real-time market scanning with technical indicators and alerts
"""

import logging
import threading
import time
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)

class MarketScanner:
    """Real-time market scanner for technical analysis and live data monitoring"""
    
    def __init__(self, api_client, db, settings):
        self.api_client = api_client
        self.db = db
        self.settings = settings
        self.lock = threading.RLock()
        self.symbols_data = {}  # Latest data for all symbols
        self.scan_results = {}  # Latest scan results
        self.watchlist = set()  # User-defined watchlist
        self.alerts = {}  # Price alerts
        self.last_scan_time = None
        self.movers = {
            "gainers": [],
            "losers": []
        }
    
    def add_to_watchlist(self, symbol: str):
        """Add a symbol to watchlist"""
        with self.lock:
            self.watchlist.add(symbol)
    
    def remove_from_watchlist(self, symbol: str):
        """Remove a symbol from watchlist"""
        with self.lock:
            if symbol in self.watchlist:
                self.watchlist.remove(symbol)
    
    def set_price_alert(self, symbol: str, price: float, condition: str, message: str = None):
        """Set a price alert for a symbol"""
        with self.lock:
            if symbol not in self.alerts:
                self.alerts[symbol] = []
            
            self.alerts[symbol].append({
                "price": price,
                "condition": condition,  # "above" or "below"
                "message": message or f"Price alert for {symbol}: {condition} {price}",
                "triggered": False,
                "created_at": datetime.now().isoformat()
            })
    
    def scan_market_data(self) -> Dict[str, Any]:
        """Scan all market data for patterns and signals"""
        start_time = time.time()
        all_symbols = list(self.settings.NSE500_SYMBOLS.items())
        total_symbols = len(all_symbols)
        processed = 0
        
        # Reset scan results
        self.scan_results = {
            "high_rsi": [],
            "low_rsi": [],
            "volume_surge": [],
            "price_breakout": [],
            "support_levels": {},
            "resistance_levels": {},
            "moving_average_signals": []
        }
        
        # Process in batches
        with ThreadPoolExecutor(max_workers=self.settings.MAX_THREADS) as executor:
            # Split into smaller batches for parallel processing
            batch_size = min(50, total_symbols)
            futures = []
            
            for i in range(0, total_symbols, batch_size):
                batch = all_symbols[i:i+batch_size]
                futures.append(executor.submit(self._process_batch, batch))
            
            # Process completed batches
            for future in as_completed(futures):
                batch_results = future.result()
                processed += batch_results["processed"]
                
                # Merge batch results into overall scan results
                self._merge_batch_results(batch_results)
        
        # Sort results
        self._sort_scan_results()
        
        # Calculate market movers
        self._calculate_market_movers()
        
        # Check price alerts
        self._check_alerts()
        
        # Update scan time
        self.last_scan_time = datetime.now()
        scan_time = time.time() - start_time
        
        return {
            "scan_time": scan_time,
            "symbols_processed": processed,
            "scan_results": self.scan_results,
            "timestamp": self.last_scan_time.isoformat()
        }
    
    def _process_batch(self, batch: List) -> Dict[str, Any]:
        """Process a batch of symbols"""
        batch_results = {
            "high_rsi": [],
            "low_rsi": [],
            "volume_surge": [],
            "price_breakout": [],
            "support_levels": {},
            "resistance_levels": {},
            "moving_average_signals": [],
            "processed": 0
        }
        
        instrument_keys = [data["instrument_key"] for symbol, data in batch]
        
        # Get market data for batch
        market_data = self.api_client.get_market_data_batch(instrument_keys)
        
        # Process each symbol
        for symbol, data in batch:
            try:
                instrument_key = data["instrument_key"]
                quote_data = market_data.get(instrument_key)
                
                if not quote_data:
                    continue
                
                # Update symbols data
                with self.lock:
                    self.symbols_data[symbol] = quote_data
                
                # Get historical data
                price_history = self.db.get_price_history(symbol, 100)
                
                # If no history, continue to next symbol
                if not price_history:
                    batch_results["processed"] += 1
                    continue
                
                # Convert to DataFrame
                df = self._convert_to_dataframe(price_history)
                
                # Calculate indicators
                self._calculate_indicators(df, symbol, quote_data, batch_results)
                
                batch_results["processed"] += 1
                
            except Exception as e:
                logger.error(f"Error processing {symbol} in scanner: {e}")
        
        return batch_results
    
    def _convert_to_dataframe(self, price_history: List[Dict[str, Any]]) -> pd.DataFrame:
        """Convert price history to DataFrame"""
        df = pd.DataFrame(price_history)
        
        # Convert timestamp to datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
        
        return df
    
    def _calculate_indicators(self, df: pd.DataFrame, symbol: str, 
                             quote_data: Dict[str, Any], batch_results: Dict[str, Any]):
        """Calculate technical indicators for a symbol"""
        # Add current price to dataframe
        current_price = quote_data.get('last_price', 0)
        
        # Calculate RSI
        try:
            delta = df['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=14).mean()
            loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
            
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # Check RSI conditions
            if len(df) > 0 and 'rsi' in df.columns:
                last_rsi = df['rsi'].iloc[-1]
                
                if not np.isnan(last_rsi):
                    if last_rsi > 70:
                        batch_results["high_rsi"].append({
                            "symbol": symbol,
                            "rsi": float(last_rsi),
                            "price": current_price
                        })
                    elif last_rsi < 30:
                        batch_results["low_rsi"].append({
                            "symbol": symbol,
                            "rsi": float(last_rsi),
                            "price": current_price
                        })
        except Exception as e:
            logger.debug(f"Error calculating RSI for {symbol}: {e}")
        
        # Calculate Moving Averages
        try:
            df['ma20'] = df['close'].rolling(window=20).mean()
            df['ma50'] = df['close'].rolling(window=50).mean()
            df['ma200'] = df['close'].rolling(window=200).mean()
            
            if len(df) > 1 and 'ma20' in df.columns and 'ma50' in df.columns:
                ma20 = df['ma20'].iloc[-1]
                ma50 = df['ma50'].iloc[-1]
                prev_ma20 = df['ma20'].iloc[-2]
                prev_ma50 = df['ma50'].iloc[-2]
                
                # Check for MA crossovers
                if prev_ma20 <= prev_ma50 and ma20 > ma50:
                    batch_results["moving_average_signals"].append({
                        "symbol": symbol,
                        "signal": "BULLISH",
                        "type": "MA_CROSSOVER",
                        "price": current_price,
                        "details": f"20-day MA crossed above 50-day MA"
                    })
                elif prev_ma20 >= prev_ma50 and ma20 < ma50:
                    batch_results["moving_average_signals"].append({
                        "symbol": symbol,
                        "signal": "BEARISH",
                        "type": "MA_CROSSOVER",
                        "price": current_price,
                        "details": f"20-day MA crossed below 50-day MA"
                    })
        except Exception as e:
            logger.debug(f"Error calculating MAs for {symbol}: {e}")
        
        # Check for volume surge
        try:
            if 'volume' in df.columns and len(df) > 5:
                avg_volume = df['volume'].iloc[-6:-1].mean()
                current_volume = df['volume'].iloc[-1]
                
                if current_volume > avg_volume * 2:  # 2x average volume
                    batch_results["volume_surge"].append({
                        "symbol": symbol,
                        "volume": int(current_volume),
                        "avg_volume": int(avg_volume),
                        "increase": float(current_volume / avg_volume),
                        "price": current_price
                    })
        except Exception as e:
            logger.debug(f"Error calculating volume surge for {symbol}: {e}")
        
        # Check for price breakouts
        try:
            if len(df) > 20:
                high_20d = df['high'].iloc[-21:-1].max()
                low_20d = df['low'].iloc[-21:-1].min()
                
                if current_price > high_20d * 1.02:  # 2% above 20-day high
                    batch_results["price_breakout"].append({
                        "symbol": symbol,
                        "direction": "UP",
                        "price": current_price,
                        "breakout_level": float(high_20d),
                        "percent_above": float((current_price / high_20d - 1) * 100)
                    })
                elif current_price < low_20d * 0.98:  # 2% below 20-day low
                    batch_results["price_breakout"].append({
                        "symbol": symbol,
                        "direction": "DOWN",
                        "price": current_price,
                        "breakout_level": float(low_20d),
                        "percent_below": float((1 - current_price / low_20d) * 100)
                    })
        except Exception as e:
            logger.debug(f"Error calculating breakouts for {symbol}: {e}")
    
    def _merge_batch_results(self, batch_results: Dict[str, Any]):
        """Merge batch results into overall scan results"""
        with self.lock:
            for key in ["high_rsi", "low_rsi", "volume_surge", "price_breakout", "moving_average_signals"]:
                self.scan_results[key].extend(batch_results[key])
            
            # Merge support/resistance levels
            for symbol, levels in batch_results["support_levels"].items():
                self.scan_results["support_levels"][symbol] = levels
                
            for symbol, levels in batch_results["resistance_levels"].items():
                self.scan_results["resistance_levels"][symbol] = levels
    
    def _sort_scan_results(self):
        """Sort scan results for better presentation"""
        with self.lock:
            # Sort by RSI value
            self.scan_results["high_rsi"] = sorted(
                self.scan_results["high_rsi"], 
                key=lambda x: x["rsi"], 
                reverse=True
            )
            
            self.scan_results["low_rsi"] = sorted(
                self.scan_results["low_rsi"], 
                key=lambda x: x["rsi"]
            )
            
            # Sort by volume increase
            self.scan_results["volume_surge"] = sorted(
                self.scan_results["volume_surge"], 
                key=lambda x: x["increase"], 
                reverse=True
            )
            
            # Sort breakouts by percentage
            self.scan_results["price_breakout"] = sorted(
                self.scan_results["price_breakout"], 
                key=lambda x: x.get("percent_above", x.get("percent_below", 0)), 
                reverse=True
            )
    
    def _calculate_market_movers(self):
        """Calculate top gainers and losers"""
        with self.lock:
            # Filter symbols with price data
            symbols_with_data = [
                (symbol, data) 
                for symbol, data in self.symbols_data.items() 
                if data.get('ltp_percent_change') is not None
            ]
            
            # Sort by percentage change
            sorted_symbols = sorted(
                symbols_with_data,
                key=lambda x: x[1].get('ltp_percent_change', 0),
                reverse=True
            )
            
            # Get top 10 gainers and losers
            top_count = min(10, len(sorted_symbols))
            
            self.movers["gainers"] = [
                {
                    "symbol": symbol,
                    "price": data.get('last_price', 0),
                    "change_percent": data.get('ltp_percent_change', 0)
                }
                for symbol, data in sorted_symbols[:top_count]
                if data.get('ltp_percent_change', 0) > 0
            ]
            
            self.movers["losers"] = [
                {
                    "symbol": symbol,
                    "price": data.get('last_price', 0),
                    "change_percent": data.get('ltp_percent_change', 0)
                }
                for symbol, data in sorted_symbols[-top_count:]
                if data.get('ltp_percent_change', 0) < 0
            ]
    
    def _check_alerts(self):
        """Check for price alerts"""
        with self.lock:
            triggered_alerts = []
            
            for symbol, alerts in self.alerts.items():
                if symbol not in self.symbols_data:
                    continue
                
                current_price = self.symbols_data[symbol].get('last_price', 0)
                
                for alert in alerts:
                    if alert["triggered"]:
                        continue
                    
                    alert_price = alert["price"]
                    condition = alert["condition"]
                    
                    if (condition == "above" and current_price >= alert_price) or \
                       (condition == "below" and current_price <= alert_price):
                        alert["triggered"] = True
                        alert["triggered_at"] = datetime.now().isoformat()
                        alert["trigger_price"] = current_price
                        
                        triggered_alerts.append({
                            "symbol": symbol,
                            "message": alert["message"],
                            "condition": condition,
                            "alert_price": alert_price,
                            "current_price": current_price
                        })
            
            # Return triggered alerts for notification
            return triggered_alerts
    
    def get_market_summary(self) -> Dict[str, Any]:
        """Get a summary of market data for display"""
        with self.lock:
            return {
                "timestamp": self.last_scan_time.isoformat() if self.last_scan_time else None,
                "top_gainers": self.movers["gainers"][:5],
                "top_losers": self.movers["losers"][:5],
                "overbought_stocks": self.scan_results["high_rsi"][:5],
                "oversold_stocks": self.scan_results["low_rsi"][:5],
                "volume_surges": self.scan_results["volume_surge"][:5],
                "recent_breakouts": self.scan_results["price_breakout"][:5],
                "watchlist_data": self._get_watchlist_data(),
                "symbols_scanned": len(self.symbols_data)
            }
    
    def _get_watchlist_data(self) -> List[Dict[str, Any]]:
        """Get current data for watchlist symbols"""
        watchlist_data = []
        
        for symbol in self.watchlist:
            if symbol in self.symbols_data:
                data = self.symbols_data[symbol]
                watchlist_data.append({
                    "symbol": symbol,
                    "price": data.get('last_price', 0),
                    "change_percent": data.get('ltp_percent_change', 0),
                    "volume": data.get('volume', 0),
                    "high": data.get('high', 0),
                    "low": data.get('low', 0)
                })
        
        return watchlist_data
    
    def get_symbol_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get detailed data for a specific symbol"""
        with self.lock:
            if symbol not in self.symbols_data:
                return None
            
            data = self.symbols_data[symbol]
            
            # Get additional technical data
            price_history = self.db.get_price_history(symbol, 100)
            
            technical_data = {}
            if price_history:
                df = self._convert_to_dataframe(price_history)
                
                # Calculate technical indicators
                try:
                    # RSI
                    delta = df['close'].diff()
                    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
                    loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
                    rs = gain / loss
                    df['rsi'] = 100 - (100 / (1 + rs))
                    
                    # Moving Averages
                    df['ma20'] = df['close'].rolling(window=20).mean()
                    df['ma50'] = df['close'].rolling(window=50).mean()
                    df['ma200'] = df['close'].rolling(window=200).mean()
                    
                    # MACD
                    df['ema12'] = df['close'].ewm(span=12).mean()
                    df['ema26'] = df['close'].ewm(span=26).mean()
                    df['macd'] = df['ema12'] - df['ema26']
                    df['signal'] = df['macd'].ewm(span=9).mean()
                    
                    # Extract latest values
                    latest = df.iloc[-1]
                    technical_data = {
                        "rsi": float(latest['rsi']) if 'rsi' in latest and not np.isnan(latest['rsi']) else None,
                        "ma20": float(latest['ma20']) if 'ma20' in latest and not np.isnan(latest['ma20']) else None,
                        "ma50": float(latest['ma50']) if 'ma50' in latest and not np.isnan(latest['ma50']) else None,
                        "ma200": float(latest['ma200']) if 'ma200' in latest and not np.isnan(latest['ma200']) else None,
                        "macd": float(latest['macd']) if 'macd' in latest and not np.isnan(latest['macd']) else None,
                        "macd_signal": float(latest['signal']) if 'signal' in latest and not np.isnan(latest['signal']) else None,
                    }
                except Exception as e:
                    logger.error(f"Error calculating technical data for {symbol}: {e}")
            
            return {
                "symbol": symbol,
                "price": data.get('last_price', 0),
                "change_percent": data.get('ltp_percent_change', 0),
                "volume": data.get('volume', 0),
                "open": data.get('open', 0),
                "high": data.get('high', 0),
                "low": data.get('low', 0),
                "close": data.get('close', 0),
                "technical": technical_data,
                "in_watchlist": symbol in self.watchlist
            }