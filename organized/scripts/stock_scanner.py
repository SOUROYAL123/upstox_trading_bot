import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta

def get_stock_data(tickers, period="1y"):
    """
    Fetch historical data for a list of stock tickers
    """
    data = {}
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            if not hist.empty:
                data[ticker] = hist
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
    return data

def calculate_metrics(stock_data):
    """
    Calculate relevant metrics for stock evaluation
    """
    results = []
    
    for ticker, data in stock_data.items():
        if len(data) < 30:  # Need sufficient data
            continue
            
        # Calculate basic metrics
        try:
            current_price = data['Close'].iloc[-1]
            price_change = (current_price / data['Close'].iloc[0]) - 1
            volatility = data['Close'].pct_change().std() * np.sqrt(252)  # Annualized
            
            # 50-day and 200-day moving averages
            ma_50 = data['Close'].rolling(window=50).mean().iloc[-1]
            ma_200 = data['Close'].rolling(window=200).mean().iloc[-1]
            
            # Technical indicators
            rsi = calculate_rsi(data['Close'])
            
            # Get fundamental data if available
            stock = yf.Ticker(ticker)
            info = stock.info
            
            pe_ratio = info.get('forwardPE', None)
            market_cap = info.get('marketCap', None)
            dividend_yield = info.get('dividendYield', 0)
            
            results.append({
                'Ticker': ticker,
                'Current Price': current_price,
                'Price Change (%)': price_change * 100,
                'Volatility': volatility,
                'MA50': ma_50,
                'MA200': ma_200,
                'Above MA50': current_price > ma_50,
                'Above MA200': current_price > ma_200,
                'RSI': rsi,
                'P/E Ratio': pe_ratio,
                'Market Cap': market_cap,
                'Dividend Yield (%)': dividend_yield * 100 if dividend_yield else 0
            })
        except Exception as e:
            print(f"Error calculating metrics for {ticker}: {e}")
    
    return pd.DataFrame(results)

def calculate_rsi(prices, period=14):
    """Calculate Relative Strength Index"""
    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(window=period).mean()
    loss = -delta.clip(upper=0).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.iloc[-1]

def rank_stocks(metrics_df, criteria):
    """
    Rank stocks based on multiple criteria
    criteria: dict of {column_name: weight}
    """
    # Normalize data for comparison
    normalized_df = metrics_df.copy()
    
    for column in criteria.keys():
        if column in normalized_df.columns:
            min_val = normalized_df[column].min()
            max_val = normalized_df[column].max()
            
            if max_val > min_val:
                normalized_df[column] = (normalized_df[column] - min_val) / (max_val - min_val)
    
    # Calculate weighted scores
    normalized_df['Score'] = 0
    for column, weight in criteria.items():
        if column in normalized_df.columns:
            normalized_df['Score'] += normalized_df[column] * weight
    
    # Return sorted results
    return normalized_df.sort_values('Score', ascending=False)

def main():
    # Load list of tickers (e.g., S&P 500 components)
    # For example, you could read from a CSV file
    tickers = pd.read_csv('sp500_tickers.csv')['Ticker'].tolist()[:500]
    
    # Get historical data
    print("Fetching stock data...")
    stock_data = get_stock_data(tickers, period="1y")
    
    # Calculate metrics
    print("Calculating metrics...")
    metrics_df = calculate_metrics(stock_data)
    
    # Define your ranking criteria and weights
    criteria = {
        'Price Change (%)': 0.3,        # 30% weight on price performance
        'Dividend Yield (%)': 0.2,      # 20% weight on dividend yield
        'Volatility': -0.1,             # Negative weight (prefer lower volatility)
        'RSI': -0.1,                    # Negative weight (prefer lower RSI - less overbought)
        'Above MA200': 0.2,             # Positive for trend-following
        'Above MA50': 0.1,              # Positive for short-term trend
    }
    
    # Rank stocks
    print("Ranking stocks...")
    ranked_stocks = rank_stocks(metrics_df, criteria)
    
    # Display top 20 results
    print("\nTop 20 Stocks Based on Your Criteria:")
    print(ranked_stocks.head(20))
    
    # Save complete results
    ranked_stocks.to_csv(f'stock_ranking_{datetime.now().strftime("%Y%m%d")}.csv', index=False)
    print(f"\nComplete results saved to CSV file.")

if __name__ == "__main__":
    main()